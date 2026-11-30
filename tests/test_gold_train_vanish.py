"""A delay-only train that leaves the feed early is partial, not ran.

Sydney Trains send most stop predictions as a delay with no time
(D-059). Gold used to count only stops with a time as still ahead, so
such a train read as 0 stops ahead and was judged ran however early it
vanished (review 2026-11-29, #1). T1 runs eight stops five minutes
apart from 08:00, 60 s late, and the feed keeps every stop listed (as
the metro, light rail and ferry feeds do), so only the predicted times
can say how far it got. It leaves the feed at 08:12, five stops short
and more than ten minutes before its scheduled end.
"""

from __future__ import annotations

import io
import zipfile
from datetime import UTC, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from transit_lakehouse.collector.config import Feed
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

TU_FEED = Feed("sydneytrains_tripupdates", "trip_updates", "https://x/ttu", 30)
ORIGIN = datetime(2026, 11, 17, 13, 0, tzinfo=UTC)  # 18 Nov, AEDT
STOPS = 8
DELAY = 60


def at(minutes: float) -> datetime:
    return ORIGIN + timedelta(hours=8, minutes=minutes)


def sched(seq: int) -> datetime:
    return at(5 * (seq - 1))


def gtfs() -> bytes:
    def hms(t: datetime) -> str:
        s = int((t - ORIGIN).total_seconds())
        return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"

    files = {
        "agency.txt": "agency_id,agency_name,agency_url,agency_timezone\n"
        "SydneyTrains,Sydney Trains,https://x,Australia/Sydney\n",
        "routes.txt": "route_id,agency_id,route_short_name,route_type\n"
        "T1R,SydneyTrains,T1,2\n",
        "stops.txt": "stop_id,stop_name,stop_lat,stop_lon\n"
        + "".join(
            f"S{i},Station {i},-33.87,{151.10 + 0.02 * i}\n"
            for i in range(1, STOPS + 1)
        ),
        "calendar.txt": "service_id,monday,tuesday,wednesday,thursday,"
        "friday,saturday,sunday,start_date,end_date\n"
        "WK,1,1,1,1,1,0,0,20261101,20261231\n",
        "trips.txt": "route_id,service_id,trip_id,direction_id\nT1R,WK,T1,0\n",
        "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,"
        "stop_sequence\n"
        + "".join(
            f"T1,{hms(sched(i))},{hms(sched(i))},S{i},{10 * i}\n"
            for i in range(1, STOPS + 1)
        ),
        "feed_info.txt": "feed_publisher_name,feed_version,"
        "feed_start_date,feed_end_date\nTfNSW,v1,20261117,20261231\n",
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


def snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    if at(-10) <= t < at(12):
        ent = msg.entity.add()
        ent.id = "T1"
        tu = ent.trip_update
        tu.trip.trip_id = "T1"  # no start_date, as Sydney Trains send
        for i in range(1, STOPS + 1):
            stu = tu.stop_time_update.add()
            stu.stop_id = f"S{i}"
            stu.arrival.delay = DELAY  # a delay and no time
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("vanish") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at(-30)
    while t <= at(60):
        lander.land(TU_FEED.name, t, snapshot(t))
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def test_a_delay_only_train_that_vanished_early_is_partial(db) -> None:
    with duckdb.connect(str(db)) as con:
        rows = con.execute(
            "select outcome, min_stops_left from gold.fct_trip_outcome"
            " where trip_id = 'T1' and service_date = '2026-11-18'"
        ).fetchall()
    # S4 to S8 were due after 08:12 (plus 60 s), so five stops were ahead
    assert rows == [("partial", 5)]
