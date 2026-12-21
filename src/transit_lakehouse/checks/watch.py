"""Live watch: alert when a feed goes silent or empty, or the disk is low.

Usage (cron, every 5 minutes)::

    python -m transit_lakehouse.checks watch --ntfy-topic <topic>

The daily capture check only reports the day before, so TfNSW's
36-minute outage on 2026-11-20 was found the next morning (I-06, O-01
in docs/10_incidents.md). This check runs often and alerts while a
problem is happening.

A feed is **silent** when its last successful poll is older than
``SILENT_AFTER_INTERVALS`` poll intervals (at least ``SILENT_MIN_S``).
That covers an upstream outage, a bad key and a dead collector alike,
since all of them stop successful polls.

A trip-update or vehicle-position feed is **empty** when it still
answers but every snapshot for ``EMPTY_AFTER`` has held 0 entities,
during service hours (07:00 to 22:00 Sydney). On 2026-12-11 both metro
feeds did this for hours while every poll succeeded (I-45, D-093).
Overnight a feed may run down to nothing, so an empty feed is not
reported then; one already reported stays open, without reminders,
until it carries something again.

The disk is **low** when free
space under the data directory drops below ``--min-free-gb``.

Alerts fire only when the set of problems changes (new problem or
recovery), plus a reminder every ``--remind`` while any stays open, so
a long outage sends a handful of messages, not one every 5 minutes.
Every run prints its result; exit code 0 when healthy, 1 otherwise.

Alerts go to ntfy (https://ntfy.sh), a free push service with a phone
app and no account. The topic name works like a password, so it is
read from ``--ntfy-topic`` or ``ALERT_NTFY_TOPIC`` and never printed.
Messages carry feed names, times and disk figures only: no key, no URL
query and no payload.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections.abc import Callable, Collection, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

from transit_lakehouse.checks.manifest import (
    first_seen,
    parse_window,
    read_polls,
)
from transit_lakehouse.collector.config import Feed, load_feeds

SILENT_AFTER_INTERVALS = 4  # the gap rule's limit (D-007, D-022)
SILENT_MIN_S = 120.0  # rides out one slow poll and the cron's own jitter
EMPTY_AFTER = timedelta(minutes=15)
EMPTY_LOOKBACK = timedelta(hours=24)  # how far back the start is searched
EMPTY_KINDS = frozenset({"trip_updates", "vehicle_positions"})
SERVICE_TZ = ZoneInfo("Australia/Sydney")
SERVICE_HOURS = range(7, 22)  # every polled mode runs, any day of the week
DEFAULT_MIN_FREE_GB = 10.0
DEFAULT_REMIND = "3h"
NTFY_SERVER = "https://ntfy.sh"
# The nightly gold build writes data/gold/gate.json once a day (D-069).
# It runs at 23:30 UTC, waits up to an hour for memory and builds in
# under 20 min, so a result older than this means a night was missed.
GOLD_STALE_AFTER = timedelta(hours=28)


@dataclass(frozen=True)
class Problem:
    """One open problem, keyed so runs can compare sets."""

    key: str
    text: str
    remind: bool = True  # False: worth keeping open, not worth a reminder


def silent_after_s(feed: Feed) -> float:
    return max(SILENT_MIN_S, SILENT_AFTER_INTERVALS * feed.interval_s)


def empty_since(data_dir: Path, feed: str, now: datetime) -> datetime | None:
    """Start of the empty run that reaches ``now``, or None.

    Failed polls say nothing about the feed's content, so they neither
    start nor end a run. A snapshot that could not be parsed has no
    count and ends it.
    """
    return _empty_run(data_dir, feed, now)[0]


def _empty_run(
    data_dir: Path, feed: str, now: datetime
) -> tuple[datetime | None, bool]:
    """``empty_since`` and whether any poll in the lookback succeeded."""
    polls = read_polls(data_dir, now - EMPTY_LOOKBACK, now, only=feed)
    since, any_ok = None, False
    for poll in reversed(polls.get(feed, [])):
        if not poll.ok:
            continue
        any_ok = True
        if poll.entity_count != 0:
            break
        since = poll.fetched_at
    return since, any_ok


def find_empty(
    data_dir: Path, feed: Feed, now: datetime, was_open: bool
) -> Problem | None:
    """The feed's empty problem, if it has one at ``now``."""
    in_service = now.astimezone(SERVICE_TZ).hour in SERVICE_HOURS
    if not (in_service or was_open):
        return None
    since, any_ok = _empty_run(data_dir, feed.name, now)
    if since is None and was_open and not any_ok:
        # Every poll of the lookback failed: nothing shows the feed
        # carries trips again, so it has not recovered (Codex review,
        # 14 Dec). The silent alert reports the failed polls.
        return Problem(
            f"empty:{feed.name}",
            f"{feed.name} empty: no successful poll in the last "
            f"{EMPTY_LOOKBACK / timedelta(hours=1):.0f} h to show it "
            "recovered",
            remind=False,
        )
    if since is None or (now - since < EMPTY_AFTER and not was_open):
        return None
    return Problem(
        f"empty:{feed.name}",
        f"{feed.name} empty: polls succeed but carry nothing since "
        f"{since:%d %b %H:%M} UTC",
        remind=in_service,
    )


def find_problems(
    data_dir: Path,
    feeds: Iterable[Feed],
    now: datetime,
    min_free_gb: float,
    free_bytes: Callable[[Path], int] | None = None,
    already_open: Collection[str] = (),
) -> list[Problem]:
    """Return the problems open at ``now``, in feed order, disk last.

    ``already_open`` holds the problem keys of the previous run: an empty
    feed that was reported stays open after service hours end.
    """
    feeds = list(feeds)
    problems: list[Problem] = []
    if feeds:
        lookback = max(silent_after_s(f) for f in feeds)
        polls = read_polls(data_dir, now - timedelta(seconds=lookback), now)
        for feed in feeds:
            limit = silent_after_s(feed)
            recent = polls.get(feed.name, [])
            ok = [p for p in recent if p.ok]
            # A reported empty feed that then goes silent has not
            # recovered, so it is looked at even without a fresh poll.
            was_open = f"empty:{feed.name}" in already_open
            if feed.kind in EMPTY_KINDS and (
                was_open or (ok and ok[-1].entity_count == 0)
            ):
                empty = find_empty(data_dir, feed, now, was_open)
                if empty:
                    problems.append(empty)
            if ok:
                age = (now - ok[-1].fetched_at).total_seconds()
                if age <= limit:
                    continue
                since = f"last success {ok[-1].fetched_at:%H:%M} UTC"
            else:
                activated = first_seen(data_dir, feed.name)
                if activated is None or activated > now - timedelta(
                    seconds=limit
                ):
                    continue  # not enabled yet, or too new to judge
                since = f"no success for over {limit / 60:.0f} min"
            last = recent[-1] if recent else None
            why = (
                f"; last attempt {last.status or 'network error'}"
                if last and not last.ok
                else "; no attempts (collector down?)"
                if last is None
                else ""
            )
            problems.append(
                Problem(
                    f"silent:{feed.name}", f"{feed.name} silent: {since}{why}"
                )
            )
    free = (free_bytes or _free_bytes)(data_dir)
    if free < min_free_gb * 1e9:
        problems.append(
            Problem(
                "disk",
                f"disk low: {free / 1e9:.1f} GB free "
                f"(alert below {min_free_gb:.0f} GB)",
            )
        )
    return problems


def nightly_day(result: dict) -> str | None:
    """The service day the nightly built when it wrote ``result``.

    The nightly builds yesterday, Sydney time (scripts/gold_nightly.sh).
    """
    checked = result.get("checked_at")
    if not checked:
        return None
    local = datetime.fromisoformat(checked).astimezone(SERVICE_TZ)
    return (local.date() - timedelta(days=1)).isoformat()


def gold_build_failure(result: dict, day: str | None = None) -> str | None:
    """Why ``day``'s gold build failed, or None if it did not.

    ``result`` is a ``gold gate --json`` result; ``day`` defaults to the
    day the nightly built. A day missing from the result failed too: the
    gate lists days from trip outcomes, so a build that stops before
    them (19 Dec, I-52) leaves its day out. An open day is not judged.
    """
    day = day or nightly_day(result)
    if day is None:
        return None
    row = next(
        (d for d in result.get("days", []) if d.get("service_date") == day),
        None,
    )
    if row is None:
        return f"{day}: no result (the build stopped before trip outcomes)"
    if row.get("status") == "open":
        return None
    for c in row.get("checks", []):
        if c.get("check") == "build" and c.get("status") == "fail":
            return f"{day}: {c.get('detail') or 'failed'}"
    return None


def find_gold_problems(data_dir: Path, now: datetime) -> list[Problem]:
    """A failed or missing nightly gold build (I-52).

    Reads the gate result the nightly writes. No file means gold is not
    set up on this host, which is not a problem.
    """
    path = data_dir / "gold" / "gate.json"
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        return [Problem("gold", "gold gate result unreadable", remind=False)]
    problems: list[Problem] = []
    checked = result.get("checked_at")
    if checked:
        at = datetime.fromisoformat(checked)
        if now - at > GOLD_STALE_AFTER:
            problems.append(
                Problem(
                    "gold-stale",
                    f"gold nightly has not run since {at:%Y-%m-%d %H:%M} UTC",
                    remind=False,
                )
            )
    failed = gold_build_failure(result)
    if failed:
        # One key per day, so a second failed night alerts again.
        day = failed.split(":", 1)[0]
        problems.append(
            Problem(
                f"gold-build:{day}",
                f"gold build failed for {failed}",
                remind=False,
            )
        )
    return problems


def gold_built_main(argv: list[str] | None = None) -> int:
    """Exit 1 if the gate result says ``--day``'s gold build failed.

    ``scripts/dashboard_publish.sh`` calls this so a failed build is not
    published over the last good extract (I-52). Exits 0 when the day
    passed or is still open, 1 when it failed or is missing from the
    result, and 3 when there is no result at all.
    """
    parser = argparse.ArgumentParser(prog="checks gold-built")
    parser.add_argument("--day", required=True)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.environ.get("DATA_DIR", "data")),
    )
    args = parser.parse_args(argv)
    path = args.data_dir / "gold" / "gate.json"
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"gold-built: no gate result at {path} ({exc})")
        return 3
    failed = gold_build_failure(result, args.day)
    if failed:
        print(f"gold-built: build failed for {failed}")
        return 1
    print(f"gold-built: {args.day} not failed")
    return 0


def _free_bytes(path: Path) -> int:
    return shutil.disk_usage(path).free


def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {"open": {}, "last_alert": None}


def decide(
    state: dict, problems: list[Problem], now: datetime, remind: timedelta
) -> tuple[str | None, dict]:
    """Return the message to send (or None) and the next state."""
    current = {p.key: p.text for p in problems}
    before = state.get("open", {})
    new = [k for k in current if k not in before]
    fixed = [k for k in before if k not in current]
    last = state.get("last_alert")
    last_at = datetime.fromisoformat(last) if last else None

    lines: list[str] = []
    if new:
        lines += ["NEW: " + current[k] for k in new]
    if fixed:
        lines += ["RECOVERED: " + before[k].split(":")[0] for k in fixed]
    due = [p.text for p in problems if p.remind]
    if not lines and due and (last_at is None or now - last_at >= remind):
        lines = ["STILL OPEN: " + t for t in due]
    if lines and not current:
        lines.append("All feeds healthy again.")

    message = "\n".join(lines) if lines else None
    return message, {
        "open": current,
        "last_alert": now.isoformat() if message else last,
        "checked_at": now.isoformat(),
    }


def send_ntfy(topic: str, title: str, message: str, urgent: bool) -> None:
    resp = httpx.post(
        f"{NTFY_SERVER}/{topic}",
        content=message.encode("utf-8"),
        headers={
            "Title": title,
            "Priority": "high" if urgent else "default",
            "Tags": "rotating_light" if urgent else "white_check_mark",
        },
        timeout=10,
    )
    resp.raise_for_status()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.environ.get("DATA_DIR", "data")),
    )
    parser.add_argument(
        "--feeds",
        type=Path,
        default=Path(os.environ.get("FEEDS_CONFIG", "config/feeds.toml")),
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=Path("docs/reports/watch-state.json"),
        help="Where open problems are remembered between runs.",
    )
    parser.add_argument(
        "--min-free-gb", type=float, default=DEFAULT_MIN_FREE_GB
    )
    parser.add_argument("--remind", default=DEFAULT_REMIND)
    parser.add_argument(
        "--ntfy-topic",
        default=os.environ.get("ALERT_NTFY_TOPIC", ""),
        help="ntfy topic; without one, problems are only printed.",
    )
    args = parser.parse_args(argv)

    now = datetime.now(UTC)
    state = load_state(args.state)
    problems = find_problems(
        args.data_dir,
        load_feeds(args.feeds),
        now,
        args.min_free_gb,
        already_open=state.get("open", {}),
    ) + find_gold_problems(args.data_dir, now)
    message, new_state = decide(
        state, problems, now, parse_window(args.remind)
    )

    stamp = f"{now:%Y-%m-%d %H:%M} UTC"
    if problems:
        print(f"{stamp} watch: {len(problems)} problem(s)")
        for p in problems:
            print(f"  {p.text}")
    else:
        print(f"{stamp} watch: all feeds healthy")

    if message:
        if args.ntfy_topic:
            try:
                send_ntfy(
                    args.ntfy_topic,
                    "Transit collector: problem"
                    if problems
                    else "Transit collector: recovered",
                    message,
                    urgent=bool(problems),
                )
                print("  alert sent")
            except httpx.HTTPError as exc:
                # Keep the old state so the alert is retried next run.
                print(f"  alert failed: {type(exc).__name__}")
                new_state = {**state, "checked_at": now.isoformat()}
        else:
            print("  (no ntfy topic set; alert not sent)")

    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(json.dumps(new_state, indent=2), encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
