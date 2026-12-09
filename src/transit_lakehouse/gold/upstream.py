"""Short TfNSW outages that do not break a capture stretch (D-081).

The gold gate judges a trip only when one unbroken stretch of its
trip-update feed covers it (``stg_capture_window``), and a stretch ends
at any gap over ``coverage_max_gap_s``. On 6 Dec 2026 a six-minute
TfNSW outage at 02:43 UTC split every feed's day in two, so every trip
that started before it went uncovered and capture fell to 0.70 to 0.79
in every mode.

Phase 0 met the same problem and allows short upstream outages (D-037):
a gap in which the collector kept polling and TfNSW failed every
attempt (``checks.capture.is_upstream_gap``), up to 30 minutes a feed a
UTC day and 2 outages a week. The same allowance applies here: the
allowed gaps are written to ``ops.upstream_gap`` before each build, and
``stg_capture_window`` does not start a new stretch across one. Gaps the
collector caused, or outages beyond the allowance, still break it.

A feed that does not change lands nothing: the collector records an
``unchanged`` poll and bronze gets no snapshot. On 7 Dec 2026 both
ferry feeds sent the same bytes for 31 minutes late at night, the
capture stretch broke, and 100 ferry trips went uncovered though every
poll succeeded. Such a quiet gap (``ops.quiet_gap``) was captured, so it
never breaks a stretch and needs no allowance (D-084).
"""

from __future__ import annotations

import itertools
import logging
import os
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import duckdb

from transit_lakehouse.checks.capture import (
    OUTAGE_MERGE_S,
    UPSTREAM_DAILY_LIMIT_S,
    UPSTREAM_WEEKLY_OUTAGES,
    is_upstream_gap,
)
from transit_lakehouse.checks.manifest import Poll, read_polls
from transit_lakehouse.collector.config import load_feeds

log = logging.getLogger(__name__)

TABLE = "ops.upstream_gap"
QUIET_TABLE = "ops.quiet_gap"
REALTIME_KINDS = ("trip_updates", "vehicle_positions")
DEFAULT_INTERVAL_S = 30.0
WEEK = timedelta(days=7)


@dataclass(frozen=True)
class Gap:
    feed: str
    gap_from: datetime
    gap_to: datetime

    @property
    def seconds(self) -> float:
        return (self.gap_to - self.gap_from).total_seconds()


def upstream_gaps(
    feed: str, polls: list[Poll], max_gap_s: float, interval_s: float
) -> list[Gap]:
    """Gaps over max_gap_s between successful polls that TfNSW caused."""
    ok = [p.fetched_at for p in polls if p.ok]
    return [
        Gap(feed, a, b)
        for a, b in itertools.pairwise(ok)
        if (b - a).total_seconds() > max_gap_s
        and is_upstream_gap(polls, a, b, interval_s)
    ]


def quiet_gaps(feed: str, polls: list[Poll], max_gap_s: float) -> list[Gap]:
    """Gaps over max_gap_s between landed polls in which the collector
    polled successfully throughout and the feed was unchanged."""
    gaps = []
    landed = [p for p in polls if p.outcome == "new"]
    for a, b in itertools.pairwise(landed):
        if (b.fetched_at - a.fetched_at).total_seconds() <= max_gap_s:
            continue
        inside = [
            p for p in polls if a.fetched_at < p.fetched_at < b.fetched_at
        ]
        if not inside or any(p.outcome != "unchanged" for p in inside):
            continue
        marks = [a.fetched_at, *(p.fetched_at for p in inside), b.fetched_at]
        if all(
            (y - x).total_seconds() <= max_gap_s
            for x, y in itertools.pairwise(marks)
        ):
            gaps.append(Gap(feed, a.fetched_at, b.fetched_at))
    return gaps


def within_allowance(gaps: list[Gap]) -> list[Gap]:
    """The gaps of one feed that D-037 allows, oldest first.

    A gap is allowed while its UTC day's allowed gaps stay within 30
    minutes and the 7 days up to it hold at most 2 outages (gaps within
    OUTAGE_MERGE_S of each other are one outage). A gap past either
    limit is not allowed and does not use the allowance.
    """
    allowed: list[Gap] = []
    outage_ends: list[datetime] = []  # last gap end of each outage
    for g in sorted(gaps, key=lambda g: g.gap_from):
        day = g.gap_from.date()
        used = sum(a.seconds for a in allowed if a.gap_from.date() == day)
        if used + g.seconds > UPSTREAM_DAILY_LIMIT_S:
            continue
        same = bool(outage_ends) and (
            (g.gap_from - outage_ends[-1]).total_seconds() <= OUTAGE_MERGE_S
        )
        recent = [e for e in outage_ends if e > g.gap_from - WEEK]
        if not same and len(recent) >= UPSTREAM_WEEKLY_OUTAGES:
            continue
        allowed.append(g)
        if same:
            outage_ends[-1] = max(outage_ends[-1], g.gap_to)
        else:
            outage_ends.append(g.gap_to)
    return allowed


def manifest_days(data_dir: Path) -> tuple[date, date] | None:
    days = sorted(
        date.fromisoformat(p.name.removeprefix("date="))
        for p in (data_dir / "manifest").glob("feed=*/date=*")
    )
    return (days[0], days[-1]) if days else None


def bridged_gaps(
    data_dir: Path,
    since: date | None,
    until: date | None,
    max_gap_s: float,
    feeds_path: Path | None = None,
) -> tuple[list[Gap], list[Gap]]:
    """Allowed upstream gaps and quiet gaps of the realtime feeds in the
    build window.

    The window is read from a week before ``since`` so that the weekly
    outage count sees the outages before it.
    """
    span = manifest_days(data_dir)
    if span is None:
        return [], []
    first = since or span[0]
    last = (until or span[1]) + timedelta(days=1)
    start = datetime.combine(first, time(), UTC) - WEEK
    end = datetime.combine(last, time(), UTC) + timedelta(days=1)
    intervals: dict[str, float] = {}
    path = feeds_path or Path(
        os.environ.get("FEEDS_CONFIG", "config/feeds.toml")
    )
    try:
        intervals = {
            f.name: float(f.interval_s)
            for f in load_feeds(path)
            if f.kind in REALTIME_KINDS
        }
    except (OSError, ValueError) as exc:
        log.warning("feeds config not read (%s); intervals default", exc)
    # One day of polls at a time, overlapping by an hour so a gap across
    # midnight is still seen: a week of every feed's polls at once would
    # cost the build's memory.
    found: dict[str, set[Gap]] = {}
    quiet: set[Gap] = set()
    day = start
    while day < end:
        polls_by_feed = read_polls(
            data_dir, day - timedelta(hours=1), day + timedelta(days=1)
        )
        for feed, polls in polls_by_feed.items():
            if intervals and feed not in intervals:
                continue
            interval = intervals.get(feed, DEFAULT_INTERVAL_S)
            found.setdefault(feed, set()).update(
                upstream_gaps(feed, polls, max_gap_s, interval)
            )
            quiet.update(quiet_gaps(feed, polls, max_gap_s))
        day += timedelta(days=1)
    allowed = [
        g for gaps in found.values() for g in within_allowance(list(gaps))
    ]
    return allowed, sorted(quiet, key=lambda g: (g.feed, g.gap_from))


def write_gaps(
    con: duckdb.DuckDBPyConnection,
    gaps: list[Gap],
    table: str = TABLE,
) -> None:
    con.execute("create schema if not exists ops")
    con.execute(
        f"create or replace table {table} ("
        "feed varchar, gap_from timestamptz, gap_to timestamptz)"
    )
    if gaps:
        con.executemany(
            f"insert into {table} values (?, ?, ?)",  # noqa: S608
            [(g.feed, g.gap_from, g.gap_to) for g in gaps],
        )
