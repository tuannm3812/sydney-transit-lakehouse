"""A trip still listed when capture ends did not vanish (D-085).

The Central Coast & Newcastle intercity trains stop updating past Wyee
yet stay in the trip updates for hours, with the same stops ahead,
while their positions run on to Newcastle (28 Nov 2026). Gold read the
last change as the moment the train left, so it judged them partial
and the Phase 3 hand-check found them in hundreds of later snapshots.
D-045 defines a vanished trip as one that left the feed with stops to
go; here T1 never leaves it, so it ran, with medium confidence. The
same train leaving the feed early stays partial.

A frozen feed is captured (D-084) but cannot show a trip that only
exists inside the freeze: on 28 Nov TfNSW served the same bus bytes for
2.8 hours overnight, and every bus due then read as never seen. When the
feed is frozen during T1's run, T1 is not judged (D-085).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from tests.test_gold_train_vanish import DELAY, STOPS, TU_FEED, at, gtfs
from transit_lakehouse.collector.landing import Lander, PollRecord
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable


def snapshot(t: datetime, leaves: bool) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    if at(-10) <= t and (not leaves or t < at(12)):
        ent = msg.entity.add()
        ent.id = "T1"
        tu = ent.trip_update
        tu.trip.trip_id = "T1"  # no start_date, as Sydney Trains send
        # stops drop off as passed until 08:12, then the list freezes
        frozen = min(t, at(12))
        for i in range(1, STOPS + 1):
            if at(5 * (i - 1)) < frozen - timedelta(minutes=1):
                continue
            stu = tu.stop_time_update.add()
            stu.stop_id = f"S{i}"
            stu.arrival.delay = DELAY
    return msg.SerializeToString()


def build_day(tmp_path_factory, leaves: bool, frozen: bool = False):
    data_dir = tmp_path_factory.mktemp("stale") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at(-30)
    while t <= at(60):
        if frozen and at(-15) < t < at(40):
            outcome = "unchanged"  # the 08:-15 bytes, served again
        else:
            outcome = "new"
            lander.land(TU_FEED.name, t, snapshot(t, leaves))
        lander.record(
            PollRecord(
                feed=TU_FEED.name,
                fetched_at=t.isoformat(),
                status=200,
                outcome=outcome,
                latency_ms=100.0,
            )
        )
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def outcome(db, cols="outcome, confidence, left_feed_at is null"):
    with duckdb.connect(str(db)) as con:
        return con.execute(
            f"select {cols}"
            " from gold.fct_trip_outcome"
            " where trip_id = 'T1' and service_date = '2026-11-18'"
        ).fetchall()


@pytest.fixture(scope="module")
def listed_db(tmp_path_factory):
    return build_day(tmp_path_factory, leaves=False)


@pytest.fixture(scope="module")
def left_db(tmp_path_factory):
    return build_day(tmp_path_factory, leaves=True)


def test_a_train_still_listed_at_the_end_ran(listed_db) -> None:
    assert outcome(listed_db) == [("ran", "medium", True)]
    with duckdb.connect(str(listed_db)) as con:
        ghosts = con.execute(
            "select count(*) from gold.fct_ghost_trip"
        ).fetchall()
    assert ghosts == [(0,)]


def test_the_same_train_leaving_early_is_partial(left_db) -> None:
    assert outcome(left_db) == [("partial", "medium", False)]


@pytest.fixture(scope="module")
def frozen_db(tmp_path_factory):
    return build_day(tmp_path_factory, leaves=False, frozen=True)


def test_a_trip_inside_a_frozen_feed_is_not_judged(frozen_db) -> None:
    assert outcome(frozen_db, "tu_covered, tu_quiet, outcome, confidence") == [
        (True, True, "not_judged", None)
    ]
