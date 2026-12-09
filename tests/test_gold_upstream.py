"""A short TfNSW outage does not break capture, within D-037 (D-081).

On 6 Dec 2026 TfNSW failed every poll of every feed for about six
minutes. The gold capture stretch broke there, so no trip that started
before it was covered and capture fell to 0.70 to 0.79 in every mode.
Here the bus day of test_gold_capped loses its snapshots from 07:55 to
08:01. When the collector kept polling and TfNSW answered 504, the gap
is bridged and C1 (08:00) is judged; when the collector itself went
silent, it is not. When every poll in the gap succeeded but the feed
did not change, as both ferry feeds did for 31 minutes on 7 Dec 2026,
nothing was lost: the gap is bridged with no allowance (D-084).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import duckdb
import pytest

from tests.test_gold_capped import TU_FEED, at, gtfs, snapshot
from transit_lakehouse.collector.landing import Lander, PollRecord
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.gold.upstream import Gap, within_allowance
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

GAP_FROM, GAP_TO = at("07:55"), at("08:01")


def record(lander: Lander, t: datetime, status: int, outcome: str) -> None:
    lander.record(
        PollRecord(
            feed=TU_FEED.name,
            fetched_at=t.isoformat(),
            status=status,
            outcome=outcome,
            latency_ms=100.0,
        )
    )


def build_day(tmp_path_factory, name: str, upstream: bool, quiet=False):
    data_dir = tmp_path_factory.mktemp(name) / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at("07:30")
    while t <= at("08:40"):
        if GAP_FROM < t < GAP_TO:
            if quiet:
                record(lander, t, 200, "unchanged")
            elif upstream:
                record(lander, t, 504, "http_error")
        else:
            lander.land(TU_FEED.name, t, snapshot(t))
            record(lander, t, 200, "new")
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def query(db, sql: str) -> list[tuple]:
    with duckdb.connect(str(db)) as con:
        return con.execute(sql).fetchall()


@pytest.fixture(scope="module")
def upstream_db(tmp_path_factory):
    return build_day(tmp_path_factory, "upstream", upstream=True)


@pytest.fixture(scope="module")
def quiet_db(tmp_path_factory):
    return build_day(tmp_path_factory, "quiet", upstream=False, quiet=True)


@pytest.fixture(scope="module")
def own_db(tmp_path_factory):
    return build_day(tmp_path_factory, "own_gap", upstream=False)


C1 = (
    "select tu_covered from gold.fct_trip_outcome"
    " where trip_id = 'C1' and service_date = '2026-11-18'"
)


def test_an_upstream_outage_is_bridged(upstream_db) -> None:
    gaps = query(
        upstream_db, "select feed, gap_from, gap_to from ops.upstream_gap"
    )
    assert [(f, a, b) for f, a, b in gaps] == [
        (TU_FEED.name, GAP_FROM, GAP_TO)
    ]
    assert query(
        upstream_db,
        "select count(*) from staging.stg_capture_window"
        f" where feed = '{TU_FEED.name}'",
    ) == [(1,)]
    assert query(upstream_db, C1) == [(True,)]


def test_a_gap_the_collector_caused_is_not(own_db) -> None:
    assert query(own_db, "select count(*) from ops.upstream_gap") == [(0,)]
    assert query(own_db, "select count(*) from ops.quiet_gap") == [(0,)]
    assert query(own_db, C1) == [(False,)]


def test_a_feed_that_did_not_change_is_captured(quiet_db) -> None:
    assert query(quiet_db, "select count(*) from ops.upstream_gap") == [(0,)]
    gaps = query(quiet_db, "select feed, gap_from, gap_to from ops.quiet_gap")
    assert [(f, a, b) for f, a, b in gaps] == [
        (TU_FEED.name, GAP_FROM, GAP_TO)
    ]
    assert query(quiet_db, C1) == [(True,)]


def test_a_trip_during_a_frozen_feed_is_not_judged(quiet_db) -> None:
    # captured (the feed answered), but six frozen minutes at C1's start
    # could hide it, so no outcome is claimed (D-085)
    assert query(
        quiet_db,
        "select tu_covered, tu_quiet, outcome, confidence"
        " from gold.fct_trip_outcome"
        " where trip_id = 'C1' and service_date = '2026-11-18'",
    ) == [(True, True, "not_judged", None)]


def gap(day: int, hour: int, minutes: float) -> Gap:
    a = datetime(2026, 12, day, hour, tzinfo=UTC)
    return Gap("f", a, a + timedelta(minutes=minutes))


def test_the_allowance_is_30_minutes_a_day() -> None:
    gaps = [gap(6, 2, 20), gap(6, 4, 15), gap(7, 2, 20)]
    # the second gap of 6 Dec would take the day to 35 minutes
    assert within_allowance(gaps) == [gaps[0], gaps[2]]


def test_the_allowance_is_2_outages_a_week() -> None:
    gaps = [gap(1, 2, 5), gap(3, 2, 5), gap(5, 2, 5), gap(9, 2, 5)]
    # 5 Dec would be a third outage within 7 days; by 9 Dec the 1 Dec
    # outage has left the week
    assert within_allowance(gaps) == [gaps[0], gaps[1], gaps[3]]


def test_gaps_within_30_minutes_are_one_outage() -> None:
    gaps = [gap(1, 2, 5), gap(3, 2, 5), gap(3, 2, 5)]
    gaps[2] = Gap(
        "f",
        gaps[1].gap_to + timedelta(minutes=10),
        gaps[1].gap_to + timedelta(minutes=12),
    )
    assert within_allowance(gaps) == gaps
