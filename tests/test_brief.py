"""The daily brief written from the public extract (D-091)."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import duckdb
import pytest

from transit_lakehouse.gold import brief

DAY = date(2026, 12, 10)  # a Thursday


def _day_type(d: date) -> str:
    return "weekend" if d.isoweekday() >= 6 else "weekday"


def _write(out: Path, name: str, cols: str, rows: list[tuple]) -> None:
    with duckdb.connect() as con:
        con.execute(f"create table t ({cols})")
        if rows:
            marks = ", ".join("?" for _ in rows[0])
            con.executemany(f"insert into t values ({marks})", rows)
        path = (out / f"{name}.parquet").as_posix()
        con.execute(f"copy t to '{path}' (format parquet)")


HONESTY = (
    "service_date date, day_type varchar, mode varchar, region varchar,"
    " route_id varchar, route_short_name varchar, agency_id varchar,"
    " agency_name varchar, trips_scheduled bigint, trips_judged bigint,"
    " trips_ran bigint, trips_cancelled bigint, trips_missing bigint,"
    " trips_missing_high bigint, trips_vanished bigint,"
    " ran_share double, ghost_share double"
)
DAYS = (
    "service_date date, day_type varchar, trips_scheduled bigint,"
    " trips_judged bigint, trips_ran bigint, trips_missing bigint,"
    " trips_vanished bigint, trips_cancelled bigint"
)
EVENTS = (
    "service_date date, mode varchar, region varchar, route_id varchar,"
    " route_short_name varchar, direction_id integer,"
    " lead_trip_id varchar, follow_trip_id varchar, stops_paired bigint,"
    " stops_bunched bigint, stops_overtaken bigint, share_of_stops double,"
    " min_gap_s integer, scheduled_gap_s double, first_bunched varchar,"
    " local_hour bigint, day_type varchar"
)
MATCH = (
    "service_date date, mode varchar, realtime_trips bigint,"
    " matched_trips bigint, match_share double, unplanned_trips bigint,"
    " blip_trips bigint, unlisted_trips bigint"
)


def _route(d, mode, route, judged, missing=0, vanished=0, cancelled=0):
    ran = judged - missing - vanished - cancelled
    return (
        d, _day_type(d), mode, "sydney", f"r{route}", route, "a",
        "Op " + mode, judged, judged, ran, cancelled, missing, missing,
        vanished, ran / judged, (missing + vanished) / judged,
    )  # fmt: skip


def _extract(
    out: Path,
    routes: dict[date, list[tuple]],
    events: list[tuple] = (),
    match: list[tuple] = (),
) -> Path:
    rows = [r for rs in routes.values() for r in rs]
    _write(out, "route_honesty", HONESTY, rows)
    days = []
    for d, rs in routes.items():
        days.append(
            (
                d, _day_type(d), sum(r[8] for r in rs),
                sum(r[9] for r in rs), sum(r[10] for r in rs),
                sum(r[12] for r in rs), sum(r[14] for r in rs),
                sum(r[11] for r in rs),
            )
        )  # fmt: skip
    _write(out, "service_days", DAYS, days)
    _write(out, "bunching_events", EVENTS, list(events))
    _write(out, "trip_match", MATCH, list(match))
    return out


def _usual_week(extra: dict[date, list[tuple]] | None = None):
    """Seven quiet days before DAY, then DAY itself from ``extra``."""
    routes = {}
    for i in range(7, 0, -1):
        d = DAY - timedelta(days=i)
        routes[d] = [
            _route(d, "bus", "333", 1000, missing=5),
            _route(d, "train", "T1", 800, missing=4),
        ]
    routes.update(extra or {})
    return routes


def _event(route, stops, at, d=DAY):
    return (
        d, "bus", "sydney", f"r{route}", route, 0, "a", "b", stops + 2,
        stops, 0, 0.5, 30, 600.0, at, int(at[:2]), _day_type(d),
    )  # fmt: skip


def _items(out: Path, day: date = DAY, section: str | None = None):
    return [
        i
        for i in brief.build(out)
        if i.service_date == day and (section is None or i.section == section)
    ]


def test_summary_compares_with_the_days_before(tmp_path: Path) -> None:
    routes = _usual_week(
        {
            DAY: [
                _route(DAY, "bus", "333", 1000, missing=30, cancelled=10),
                _route(DAY, "train", "T1", 800, missing=4),
            ]
        }
    )
    [s] = _items(_extract(tmp_path, routes), section="summary")
    assert s.headline == "97.6% of checked trips ran"
    assert s.body.startswith(
        "Of 1,800 trips checked on Thursday 10 December, 1,756 ran,"
        " 10 were cancelled and 34 were flagged as ghosts (34 never seen,"
        " 0 vanished part-way)."
    )
    assert "1.9 points worse than the 7 days before (99.5%)" in s.body
    assert "Bus ran least: 96.0% of its checked trips ran." in s.body


def test_first_day_has_no_comparison(tmp_path: Path) -> None:
    routes = {DAY: [_route(DAY, "bus", "333", 1000, missing=5)]}
    [s] = _items(_extract(tmp_path, routes), section="summary")
    assert "days before" not in s.body


def test_ghost_routes_ranked_with_thresholds(tmp_path: Path) -> None:
    routes = _usual_week(
        {
            DAY: [
                _route(DAY, "bus", "333", 1000, missing=5),
                _route(DAY, "bus", "370", 140, missing=9, vanished=3),
                _route(DAY, "bus", "tiny", 4, missing=3),  # too few
                _route(DAY, "bus", "one", 50, missing=1),  # one ghost
                _route(DAY, "train", "T1", 800, missing=5),
                _route(DAY, "train", "T2", 300, vanished=2),
            ]
        }
    )
    got = _items(_extract(tmp_path, routes), section="ghosts")
    assert [i.headline for i in got] == [
        "Route 370 (Bus): 12 ghost trips",
        # ties on count go to the higher share
        "T1 (Trains): 5 ghost trips",
        "Route 333 (Bus): 5 ghost trips",
    ]
    assert got[0].body == (
        "12 of 140 checked trips (8.6%) were ghosts: 9 never seen and"
        " 3 vanished part-way. Operator: Op bus."
    )


def _shared(d, rid, agency, judged, missing):
    """A bus route named 63CN, run by ``agency`` as route ``rid``."""
    return (
        d, _day_type(d), "bus", "sydney", rid, "63CN", rid, agency,
        judged, judged, judged - missing, 0, missing, missing, 0,
        (judged - missing) / judged, missing / judged,
    )  # fmt: skip


def test_a_shared_route_name_is_split_by_operator(tmp_path: Path) -> None:
    # Codex review, 14 Dec: several operators run a route named 63CN;
    # their ghosts must not be added together under one operator.
    routes = _usual_week(
        {
            DAY: [
                _route(DAY, "bus", "333", 1000, missing=3),
                _shared(DAY, "2441_63CN", "Op A", 20, 4),
                _shared(DAY, "2459_63CN", "Op B", 20, 2),
                _shared(DAY, "2460_63CN", "Op C", 20, 2),
            ]
        }
    )
    events = [
        (
            DAY,
            "bus",
            "sydney",
            rid,
            "63CN",
            0,
            "a",
            "b",
            5,
            3,
            0,
            0.5,
            30,
            600.0,
            "08:00",
            8,
            _day_type(DAY),
        )  # fmt: skip
        for rid in ("2441_63CN", "2441_63CN", "2459_63CN")
    ]
    out = _extract(tmp_path, routes, events)
    got = _items(out, section="ghosts")
    assert [i.headline for i in got] == [
        "Route 63CN (Bus, Op A): 4 ghost trips",
        "Route 333 (Bus): 3 ghost trips",
        "Route 63CN (Bus, Op B): 2 ghost trips",
    ]
    assert got[0].body.endswith("Operator: Op A.")
    bunches = _items(out, section="bunching")
    assert [i.headline for i in bunches] == [
        "Route 63CN (Bus, Op A): 2 bunches",
        "Route 63CN (Bus, Op B): 1 bunch",
    ]


def test_bunching_names_the_longest_bunch(tmp_path: Path) -> None:
    routes = _usual_week({DAY: [_route(DAY, "bus", "333", 1000)]})
    events = [
        _event("370", 5, "07:42"),
        _event("370", 14, "17:05"),
        _event("370", 3, "08:00"),
        _event("333", 4, "24:10"),
    ]
    got = _items(_extract(tmp_path, routes, events), section="bunching")
    assert [i.headline for i in got] == [
        "Route 370 (Bus): 3 bunches",
        "Route 333 (Bus): 1 bunch",
    ]
    assert got[0].body == (
        "Two vehicles ran together 3 times, at 22 stops in all. The"
        " longest bunch lasted 14 stops from 5:05 pm."
    )
    assert got[1].body.endswith("lasted 4 stops from 12:10 am.")


def test_a_route_that_keeps_leading_is_noted(tmp_path: Path) -> None:
    routes = _usual_week({DAY: [_route(DAY, "bus", "333", 1000)]})
    events = [
        _event("333", 5, "07:42", d=DAY - timedelta(days=i)) for i in range(4)
    ] + [_event("370", 5, "07:42", d=DAY - timedelta(days=4))]
    out = _extract(tmp_path, routes, events)
    [b] = _items(out, section="bunching")
    assert b.body.endswith(
        "It has led this list every day since Monday 7 December."
    )
    [two_days] = _items(out, DAY - timedelta(days=2), "bunching")
    assert "led this list" not in two_days.body


def test_a_clean_day_says_so(tmp_path: Path) -> None:
    routes = _usual_week(
        {
            DAY: [
                _route(DAY, "bus", "333", 1000, missing=5),
                _route(DAY, "train", "T1", 800, missing=4),
            ]
        }
    )
    match = [(DAY, "bus", 1000, 990, 0.99, 0, 0, 0)]
    out = _extract(tmp_path, routes, match=match)
    [q] = _items(out, section="quality")
    assert q.headline == "No data-quality flags"
    [b] = _items(out, section="bunching")
    assert b.headline == "No bunches recorded"


def test_quality_flags(tmp_path: Path) -> None:
    # Bus ghosts jump, trains vanish, the day is short, and the bus
    # feed's trips do not match the timetable.
    routes = _usual_week({DAY: [_route(DAY, "bus", "333", 600, missing=40)]})
    match = [(DAY, "bus", 600, 540, 0.9, 0, 0, 0)]
    got = _items(_extract(tmp_path, routes, match=match), section="quality")
    assert [i.headline for i in got] == [
        "Bus trips did not match the timetable",
        "Bus ghosts jumped",
        "No Trains trips were checked",
        "Fewer trips checked than usual",
    ]
    assert got[0].body.startswith(
        "Only 90.0% of 600 realtime Bus trips matched the day's timetable"
        " (target 95%)."
    )
    assert got[1].body.startswith(
        "6.7% of Bus trips were ghosts, 13.3 times its usual 0.5%."
    )
    assert "about 800 checked trips a day" in got[2].body
    assert got[3].body.startswith(
        "600 trips were checked, 67% fewer than a usual weekday (1,800)."
    )


def test_write_keeps_every_day(tmp_path: Path) -> None:
    out = _extract(tmp_path, _usual_week({DAY: [_route(DAY, "bus", "1", 50)]}))
    n = brief.write(out)
    rows = duckdb.sql(
        "select service_date, day_label, section, item from"
        f" read_parquet('{(out / 'briefs.parquet').as_posix()}')"
    ).fetchall()
    assert len(rows) == n
    assert rows[0][:2] == (DAY, "Thursday 10 December 2026")
    assert len({r[0] for r in rows}) == 8
    assert {r[2] for r in rows} == {"summary", "ghosts", "bunching", "quality"}


@pytest.mark.parametrize(
    ("hhmm", "want"),
    [("00:05", "12:05 am"), ("07:42", "7:42 am"), ("12:00", "12:00 pm"),
     ("13:05", "1:05 pm"), ("25:30", "1:30 am")],
)  # fmt: skip
def test_clock(hhmm: str, want: str) -> None:
    assert brief.clock(hhmm) == want
