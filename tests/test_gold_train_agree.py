"""A replacement train run is not judged on timetable agreement (D-080).

On 30 Nov to 5 Dec 2026, 220 of the 244 train arrivals that carried the
feed's own scheduled time came from runs the feed marked REPLACEMENT or
CANCELED, whose plan can differ from the timetable by a steady offset
(docs/reports/train-schedule-agree-20261206.md). T1 here runs SCHEDULED
until 07:58, then REPLACEMENT with every feed time 120 s off the
timetable: none of its arrivals is judged, and all are counted as
unjudged.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from tests.test_gold_trains import (
    DELAY,
    START,
    STOPS,
    TU_FEED,
    at,
    gtfs,
    sched,
)
from tests.test_gold_trains import listed as listed_on_time
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

OFFSET_S = 120
REPLACED_AT = at("07:58")


def snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    stops = listed_on_time(t)
    if t >= at(START, -600) and stops:
        ent = msg.entity.add()
        ent.id = "T1"
        tu = ent.trip_update
        tu.trip.trip_id = "T1"
        replaced = t >= REPLACED_AT
        if replaced:
            tu.trip.schedule_relationship = (
                gtfs_realtime_pb2.TripDescriptor.REPLACEMENT
            )
        for i in stops:
            stu = tu.stop_time_update.add()
            stu.stop_id = f"S{i}"
            stu.arrival.delay = DELAY[i]
            off = OFFSET_S if replaced else 0
            stu.arrival.time = int(sched(i).timestamp()) + DELAY[i] + off
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("train_agree") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at("07:30")
    while t <= at("08:30"):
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


def test_a_replacement_run_is_not_judged(db) -> None:
    rows = query(
        db,
        "select stop_id, schedule_disagreement_s, scheduled_run"
        " from gold.fct_stop_arrival order by stop_sequence",
    )
    assert rows == [(f"S{i}", OFFSET_S, False) for i in range(1, STOPS + 1)]
    assert query(
        db,
        "select schedule_agree_share, schedule_checked, schedule_unjudged"
        " from gold.dq_stop_arrival where mode = 'train'",
    ) == [(None, 0, STOPS)]
