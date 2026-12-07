"""A stray overnight row does not hide a train's run (I-35).

At 01:00 Sydney the train feed lists, then drops, trips it carried
over from the day before. Such a row, hours before the next run, is a
run of its own in stg_rt_run; no timetable trip is near it, so it is
dated by its own Sydney day, which is the day of the next real run. In
fct_trip_outcome both then share one trip id and start date, and the
group's left_feed_at was the stray REMOVED row, so the run seemed to
leave the feed hours before its timetabled start: D-079's time window
found no run and the trip read as never seen. On 1 and 3 Dec 2026 four
train trips the feed cancelled were reported as ghosts that way.

Here T1 (08:00) is listed for one snapshot at 01:00:41 and dropped at
01:01:11. Its real run is listed from 07:50, and the feed cancels it at
07:58 and keeps it listed as cancelled to the end of the data.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from tests.test_gold_trains import DELAY, STOPS, TU_FEED, at, gtfs, sched
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

STRAY_AT = at("01:00", 41)
CANCELLED_AT = at("07:58")


def snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    if t == STRAY_AT or t >= at("07:50"):
        ent = msg.entity.add()
        ent.id = "T1"
        tu = ent.trip_update
        tu.trip.trip_id = "T1"  # no start_date, as Sydney Trains send
        if t >= CANCELLED_AT:
            tu.trip.schedule_relationship = (
                gtfs_realtime_pb2.TripDescriptor.CANCELED
            )
        else:
            for i in range(1, STOPS + 1):
                stu = tu.stop_time_update.add()
                stu.stop_id = f"S{i}"
                stu.arrival.delay = DELAY[i]
                stu.arrival.time = int(sched(i).timestamp()) + DELAY[i]
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("train_stray") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    for first, last in (
        (at("00:59", 41), at("01:02", 11)),
        (at("07:30", 11), at("08:30", 11)),
    ):
        t = first
        while t <= last:
            lander.land(TU_FEED.name, t, snapshot(t))
            t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def query(db, sql: str) -> list[tuple]:
    with duckdb.connect(str(db)) as con:
        return con.execute(sql).fetchall()


def test_the_stray_row_shares_the_runs_start_date(db) -> None:
    # the premise: both runs fall in one trip id and start date
    assert query(
        db,
        "select start_date, count(*) from staging.stg_rt_run"
        " where trip_id = 'T1' group by 1",
    ) == [("20261118", 2)]


def test_the_cancelled_run_is_not_a_ghost(db) -> None:
    # Before the fix T1 was not seen, so with no other trip of its
    # operator seen it was not judged; on the real days, with other
    # trains seen, it was never_seen
    assert query(
        db,
        "select seen_tu, outcome, left_feed_at from gold.fct_trip_outcome"
        " where trip_id = 'T1' and service_date = '2026-11-18'",
    ) == [(True, "cancelled", None)]
