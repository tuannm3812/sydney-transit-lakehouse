from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from transit_lakehouse.checks.watch import (
    Problem,
    decide,
    find_gold_problems,
    find_problems,
    gold_built_main,
)
from transit_lakehouse.collector.config import Feed

NOW = datetime(2026, 11, 20, 14, 40, tzinfo=UTC)
GB = 1_000_000_000


def _feed(name: str = "buses_vehiclepos", interval: float = 15) -> Feed:
    return Feed(
        name=name,
        kind="vehicle_positions",
        url="https://api.example.test/v1/gtfs/vehiclepos/buses",
        interval_s=interval,
    )


def _polls(tmp: Path, feed: str, rows: list[tuple[float, int | None]]):
    """rows: (seconds before NOW, status); 200 is a success."""
    for ago, status in rows:
        ts = NOW - timedelta(seconds=ago)
        path = (
            tmp
            / "manifest"
            / f"feed={feed}"
            / f"date={ts:%Y-%m-%d}"
            / f"hour={ts:%H}.jsonl"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "fetched_at": ts.isoformat(),
            "status": status,
            "outcome": "new" if status == 200 else "http_error",
        }
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")


def _problems(tmp: Path, feeds: list[Feed], free_gb: float = 50):
    return find_problems(
        tmp, feeds, NOW, 10, free_bytes=lambda _: int(free_gb * GB)
    )


def test_healthy_feed_has_no_problem(tmp_path: Path) -> None:
    _polls(tmp_path, "buses_vehiclepos", [(t, 200) for t in (45, 30, 15)])
    assert _problems(tmp_path, [_feed()]) == []


def test_outage_makes_feed_silent(tmp_path: Path) -> None:
    # Like I-06: success 10 min ago, then only 502s.
    rows = [(3600, 200), (600, 200)] + [(t, 502) for t in (300, 150, 15)]
    _polls(tmp_path, "buses_vehiclepos", rows)
    (p,) = _problems(tmp_path, [_feed()])
    assert p.key == "silent:buses_vehiclepos"
    assert "last attempt 502" in p.text


def test_dead_collector_is_silent(tmp_path: Path) -> None:
    _polls(tmp_path, "buses_vehiclepos", [(7200, 200)])
    (p,) = _problems(tmp_path, [_feed()])
    assert "collector down" in p.text


def test_new_feed_is_not_judged_yet(tmp_path: Path) -> None:
    _polls(tmp_path, "buses_vehiclepos", [(30, 502)])
    assert _problems(tmp_path, [_feed()]) == []


def test_slow_feed_uses_its_own_interval(tmp_path: Path) -> None:
    # A 6-hourly timetable polled 7 h ago is fine (limit 24 h).
    _polls(tmp_path, "static_gtfs", [(7 * 3600, 200)])
    assert _problems(tmp_path, [_feed("static_gtfs", 6 * 3600)]) == []


def test_low_disk(tmp_path: Path) -> None:
    (p,) = _problems(tmp_path, [], free_gb=4.2)
    assert p.key == "disk"
    assert "4.2 GB free" in p.text


def test_alert_only_on_change_then_remind_then_recover() -> None:
    remind = timedelta(hours=3)
    down = [Problem("silent:a", "a silent: last success 14:26 UTC")]
    msg, state = decide({}, down, NOW, remind)
    assert msg and msg.startswith("NEW: a silent")
    msg, state = decide(state, down, NOW + timedelta(minutes=5), remind)
    assert msg is None
    msg, state = decide(state, down, NOW + timedelta(hours=3), remind)
    assert msg and msg.startswith("STILL OPEN")
    msg, state = decide(state, [], NOW + timedelta(hours=4), remind)
    assert msg and "RECOVERED: a silent" in msg
    assert "healthy again" in msg
    assert state["open"] == {}


# 11 Dec 2026 (I-45): the metro feeds went empty at 07:07:33 UTC, 18:07
# Sydney. Polls kept succeeding.
EMPTIED = datetime(2026, 12, 11, 7, 7, 33, tzinfo=UTC)
METRO = "metro_tripupdates"


def _metro(kind: str = "trip_updates") -> Feed:
    return Feed(
        name=METRO,
        kind=kind,
        url="https://api.example.test/v2/gtfs/realtime/metro",
        interval_s=60,
    )


def _count_polls(
    tmp: Path, start: datetime, end: datetime, count: int | None, **extra
) -> None:
    """One successful poll a minute, start <= t < end."""
    ts = start
    while ts < end:
        path = (
            tmp
            / "manifest"
            / f"feed={METRO}"
            / f"date={ts:%Y-%m-%d}"
            / f"hour={ts:%H}.jsonl"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "fetched_at": ts.isoformat(),
            "status": 200,
            "outcome": "new",
            "entity_count": count,
            **extra,
        }
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        ts += timedelta(minutes=1)


def _at(tmp: Path, now: datetime, feed: Feed | None = None, was=()):
    return find_problems(
        tmp,
        [feed or _metro()],
        now,
        10,
        free_bytes=lambda _: 50 * GB,
        already_open=was,
    )


def test_metro_going_empty_is_reported_after_15_minutes(
    tmp_path: Path,
) -> None:
    _count_polls(tmp_path, EMPTIED - timedelta(hours=1), EMPTIED, 82)
    _count_polls(tmp_path, EMPTIED, EMPTIED + timedelta(minutes=40), 0)
    assert _at(tmp_path, EMPTIED + timedelta(minutes=14)) == []
    (p,) = _at(tmp_path, EMPTIED + timedelta(minutes=15))
    assert p.key == f"empty:{METRO}"
    assert "since 11 Dec 07:07 UTC" in p.text


def test_one_trip_ends_an_empty_run(tmp_path: Path) -> None:
    mid = EMPTIED + timedelta(minutes=20)
    end = mid + timedelta(minutes=11)
    _count_polls(tmp_path, EMPTIED, mid, 0)
    _count_polls(tmp_path, mid, mid + timedelta(minutes=1), 1)
    _count_polls(tmp_path, mid + timedelta(minutes=1), end, 0)
    assert _at(tmp_path, end) == []


def test_failed_polls_do_not_end_an_empty_run(tmp_path: Path) -> None:
    mid = EMPTIED + timedelta(minutes=10)
    _count_polls(tmp_path, EMPTIED, mid, 0)
    _count_polls(
        tmp_path,
        mid,
        mid + timedelta(minutes=2),
        None,
        status=502,
        outcome="http_error",
    )
    _count_polls(
        tmp_path, mid + timedelta(minutes=2), mid + timedelta(minutes=8), 0
    )
    assert len(_at(tmp_path, mid + timedelta(minutes=8))) == 1


def test_unparsed_snapshots_are_not_empty(tmp_path: Path) -> None:
    end = EMPTIED + timedelta(minutes=30)
    _count_polls(tmp_path, EMPTIED, end, None)
    assert _at(tmp_path, end) == []


def test_only_trip_and_vehicle_feeds_can_be_empty(tmp_path: Path) -> None:
    # No service alerts is good news, not a fault.
    end = EMPTIED + timedelta(minutes=30)
    _count_polls(tmp_path, EMPTIED, end, 0)
    assert _at(tmp_path, end, _metro("service_alerts")) == []
    assert len(_at(tmp_path, end, _metro("vehicle_positions"))) == 1


def test_empty_overnight_is_normal_until_service_starts(
    tmp_path: Path,
) -> None:
    # 07:00 Sydney is 20:00 UTC in daylight saving time.
    opens = datetime(2026, 12, 11, 20, 0, tzinfo=UTC)
    _count_polls(
        tmp_path, opens - timedelta(hours=4), opens + timedelta(minutes=1), 0
    )
    assert _at(tmp_path, opens - timedelta(seconds=1)) == []
    assert len(_at(tmp_path, opens + timedelta(seconds=1))) == 1


def test_service_hours_follow_daylight_saving(tmp_path: Path) -> None:
    # In winter 07:00 Sydney is 21:00 UTC.
    opens = datetime(2026, 7, 10, 21, 0, tzinfo=UTC)
    _count_polls(
        tmp_path, opens - timedelta(hours=2), opens + timedelta(minutes=1), 0
    )
    assert _at(tmp_path, opens - timedelta(seconds=1)) == []
    assert len(_at(tmp_path, opens + timedelta(seconds=1))) == 1


def test_open_empty_feed_stays_open_overnight_without_reminders(
    tmp_path: Path,
) -> None:
    closes = datetime(2026, 12, 11, 11, 0, tzinfo=UTC)  # 22:00 Sydney
    night = closes + timedelta(hours=4)
    _count_polls(tmp_path, EMPTIED, night, 0)
    (p,) = _at(tmp_path, closes - timedelta(minutes=5))
    remind = timedelta(hours=3)
    msg, state = decide({}, [p], closes - timedelta(minutes=5), remind)
    assert msg and msg.startswith("NEW")

    later = _at(tmp_path, night, was=state["open"])
    assert [x.key for x in later] == [p.key]
    msg, state = decide(state, later, night, remind)
    assert msg is None  # no false recovery, no 2 am reminder

    back = night + timedelta(minutes=1)
    _count_polls(tmp_path, night, back, 40)
    msg, state = decide(
        state, _at(tmp_path, back, was=state["open"]), back, remind
    )
    assert msg and f"RECOVERED: {METRO} empty" in msg


def test_empty_feed_that_goes_silent_has_not_recovered(
    tmp_path: Path,
) -> None:
    end = EMPTIED + timedelta(minutes=30)
    _count_polls(tmp_path, EMPTIED, end, 0)
    (p,) = _at(tmp_path, end)
    _, state = decide({}, [p], end, timedelta(hours=3))
    later = end + timedelta(minutes=20)
    now_open = _at(tmp_path, later, was=state["open"])
    assert {x.key for x in now_open} == {f"empty:{METRO}", f"silent:{METRO}"}
    msg, _ = decide(state, now_open, later, timedelta(hours=3))
    assert msg and "NEW" in msg and "RECOVERED" not in msg


def test_empty_feed_silent_past_the_lookback_has_not_recovered(
    tmp_path: Path,
) -> None:
    # Codex review, 14 Dec: once every successful poll is older than
    # the 24-hour lookback, the empty run cannot be found; that is no
    # sign the feed carries trips again.
    end = EMPTIED + timedelta(minutes=30)
    _count_polls(tmp_path, EMPTIED, end, 0)
    (p,) = _at(tmp_path, end)
    _, state = decide({}, [p], end, timedelta(hours=3))
    later = end + timedelta(hours=25)
    now_open = _at(tmp_path, later, was=state["open"])
    assert {x.key for x in now_open} == {f"empty:{METRO}", f"silent:{METRO}"}
    msg, _ = decide(state, now_open, later, timedelta(hours=3))
    assert msg and "RECOVERED" not in msg


# The nightly ran at 10:45 Sydney on 20 Nov, so it built 19 Nov.
GATE_AT = datetime(2026, 11, 19, 23, 45, tzinfo=UTC)


def _gate(tmp: Path, days: list[tuple[str, str, str]], at=GATE_AT) -> None:
    """days: (service_date, day status, build check status)."""
    path = tmp / "gold" / "gate.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "checked_at": at.isoformat(),
        "days": [
            {
                "service_date": d,
                "status": status,
                "checks": [
                    {"check": "build", "status": build, "detail": "1 failed"}
                ],
            }
            for d, status, build in days
        ],
    }
    path.write_text(json.dumps(result), encoding="utf-8")


def test_no_gate_result_is_no_gold_problem(tmp_path: Path) -> None:
    assert find_gold_problems(tmp_path, NOW) == []


def test_a_good_night_is_no_gold_problem(tmp_path: Path) -> None:
    _gate(
        tmp_path,
        [("2026-11-18", "fail", "pass"), ("2026-11-19", "pass", "pass")],
    )
    assert find_gold_problems(tmp_path, NOW) == []


def test_a_failed_build_alerts_once_per_day(tmp_path: Path) -> None:
    _gate(
        tmp_path,
        [("2026-11-18", "pass", "pass"), ("2026-11-19", "fail", "fail")],
    )
    (p,) = find_gold_problems(tmp_path, NOW)
    assert p.key == "gold-build:2026-11-19" and not p.remind
    assert "2026-11-19" in p.text


def test_a_build_that_left_no_outcomes_alerts(tmp_path: Path) -> None:
    # 19 Dec (I-52): the build stopped before fct_trip_outcome, so the
    # gate result had no row for the day at all.
    _gate(tmp_path, [("2026-11-18", "pass", "pass")])
    (p,) = find_gold_problems(tmp_path, NOW)
    assert p.key == "gold-build:2026-11-19"
    assert "no result" in p.text


def test_an_old_failure_is_not_news(tmp_path: Path) -> None:
    _gate(
        tmp_path,
        [("2026-11-18", "fail", "fail"), ("2026-11-19", "pass", "pass")],
    )
    assert find_gold_problems(tmp_path, NOW) == []


def test_a_missed_night_alerts(tmp_path: Path) -> None:
    _gate(
        tmp_path,
        [("2026-11-18", "pass", "pass")],
        at=NOW - timedelta(hours=40),
    )
    keys = {p.key for p in find_gold_problems(tmp_path, NOW)}
    assert "gold-stale" in keys


def test_gold_built_exit_codes(tmp_path: Path) -> None:
    _gate(
        tmp_path,
        [
            ("2026-11-17", "open", "fail"),
            ("2026-11-18", "pass", "pass"),
            ("2026-11-19", "fail", "fail"),
        ],
    )
    args = ["--data-dir", str(tmp_path), "--day"]
    assert gold_built_main([*args, "2026-11-19"]) == 1
    assert gold_built_main([*args, "2026-11-18"]) == 0
    assert gold_built_main([*args, "2026-11-17"]) == 0
    assert gold_built_main([*args, "2026-11-16"]) == 1
    missing = ["--data-dir", str(tmp_path / "x"), "--day", "2026-11-19"]
    assert gold_built_main(missing) == 3
