"""An undated feed's trips count when the service day picks its version.

Sydney Trains send no start_date (D-059). stg_service_day scored only
dated trips, so a same-day publish that carries a day's train trips
could not beat the version fetched before the day (review 2026-11-29,
#2). The day of test_gold_real_quirks, with the feed sending no
start_date: the day must still take the version made during it.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import duckdb
from google.transit import gtfs_realtime_pb2

from tests.test_gold_real_quirks import DURING, EARLY, at, listed_until
from tests.test_timetable import gtfs_zip
from transit_lakehouse.collector.config import Feed
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

TU_FEED = Feed("sydneytrains_tripupdates", "trip_updates", "https://x/t", 30)


def tu_snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    for trip, times in DURING.items():
        if not at(times[0]) - timedelta(minutes=30) <= t < listed_until(trip):
            continue
        ent = msg.entity.add()
        ent.id = trip
        tu = ent.trip_update
        tu.trip.trip_id = trip  # no start_date
        for i, hms in enumerate(times, start=1):
            stu = tu.stop_time_update.add()
            stu.stop_id = f"S{i}"
            stu.arrival.delay = 0
            stu.arrival.time = int(at(hms).timestamp())
    return msg.SerializeToString()


def test_undated_trips_pick_the_version_that_carries_them(
    tmp_path: Path,
) -> None:
    data_dir = tmp_path / "data"
    lander = Lander(data_dir)
    for fetched, times in (
        (datetime(2026, 11, 17, 7, 45, tzinfo=UTC), EARLY),
        (datetime(2026, 11, 17, 22, 30, tzinfo=UTC), DURING),
    ):
        lander.land("static_gtfs", fetched, gtfs_zip(times), compress=False)
    t = datetime(2026, 11, 17, 20, 15, tzinfo=UTC)
    while t <= datetime(2026, 11, 17, 22, 0, tzinfo=UTC):
        lander.land(TU_FEED.name, t, tu_snapshot(t))
        t += timedelta(seconds=60)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    assert build(data_dir, None, {"outcome_grace_minutes": 20}, None) == 0
    with duckdb.connect(str(gold_paths(data_dir)["db"])) as con:
        [(version,)] = con.execute(
            "select version from staging.stg_service_day"
            " where service_date = date '2026-11-18'"
        ).fetchall()
    assert version.startswith("20261117T223000")
