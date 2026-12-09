"""Each mode reads the timetable version that carries its trips (I-42).

TfNSW renumbers Sydney Metro trip ids in each publish. Gold chose one
timetable version a day by all modes' realtime trips together, and on
8 Dec 2026 a version that carried 368 more train ids won though it held
none of the metro ids that ran that day: metro matched no trip and the
day failed the gate.

Here version A (published the day before) carries bus trips B1 to B3
and metro trip M-old; version B (published during the day) carries B1
only and the renumbered metro trip M-new, which is the one that runs.
The day's version is A (3 bus ids against 2 trips in B), but metro
must read B.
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

BUS = Feed("buses_tripupdates", "trip_updates", "https://x/b", 30)
METRO = Feed("metro_tripupdates", "trip_updates", "https://x/m", 30)
# Wednesday 18 Nov 2026 starts at 13:00 UTC on 17 Nov (AEDT).
ORIGIN = datetime(2026, 11, 17, 13, 0, tzinfo=UTC)
START = {"B1": 8 * 60, "B2": 8 * 60 + 10, "B3": 8 * 60 + 20}
METRO_START = 8 * 60 + 5


def at(minutes: float) -> datetime:
    return ORIGIN + timedelta(minutes=minutes)


def gtfs(bus: list[str], metro: str, version: str) -> bytes:
    def hms(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}:00"

    trips = [(t, "R1", START[t]) for t in bus] + [(metro, "M1", METRO_START)]
    files = {
        "agency.txt": "agency_id,agency_name,agency_url,agency_timezone\n"
        "A1,Buses,https://x,Australia/Sydney\n"
        "SMNW,Metro,https://x,Australia/Sydney\n",
        "routes.txt": "route_id,agency_id,route_short_name,route_type\n"
        "R1,A1,52,700\nM1,SMNW,M,401\n",
        "stops.txt": "stop_id,stop_name,stop_lat,stop_lon\n"
        "S1,Stop 1,-33.87,151.20\nS2,Stop 2,-33.87,151.21\n",
        "calendar.txt": "service_id,monday,tuesday,wednesday,thursday,"
        "friday,saturday,sunday,start_date,end_date\n"
        "WK,1,1,1,1,1,1,1,20261101,20261231\n",
        "trips.txt": "route_id,service_id,trip_id,direction_id\n"
        + "".join(f"{r},WK,{t},0\n" for t, r, _ in trips),
        "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,"
        "stop_sequence\n"
        + "".join(
            f"{t},{hms(m)},{hms(m)},S1,1\n{t},{hms(m + 4)},{hms(m + 4)},S2,2\n"
            for t, _, m in trips
        ),
        "feed_info.txt": "feed_publisher_name,feed_version,"
        f"feed_start_date,feed_end_date\nTfNSW,{version},20261101,20261231\n",
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


def snapshot(t: datetime, trips: dict[str, int]) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    for trip, m in trips.items():
        if not at(m - 10) <= t < at(m + 5):
            continue
        ent = msg.entity.add()
        ent.id = trip
        tu = ent.trip_update
        tu.trip.trip_id = trip
        tu.trip.start_date = "20261118"
        for seq, off in ((1, 0), (2, 4)):
            if t < at(m + off) + timedelta(seconds=30):
                stu = tu.stop_time_update.add()
                stu.stop_sequence = seq
                stu.stop_id = f"S{seq}"
                stu.arrival.delay = 0
                stu.arrival.time = int(at(m + off).timestamp())
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("mode_version") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        ORIGIN - timedelta(hours=3),
        gtfs(["B1", "B2", "B3"], "M-old", "A"),
        compress=False,
    )
    lander.land(
        "static_gtfs",
        ORIGIN + timedelta(hours=2),
        gtfs(["B1"], "M-new", "B"),
        compress=False,
    )
    t = at(7 * 60 + 30)
    while t <= at(9 * 60):
        lander.land(BUS.name, t, snapshot(t, START))
        lander.land(METRO.name, t, snapshot(t, {"M-new": METRO_START}))
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog, max_versions=None)
    run_once(data_dir, catalog, [BUS, METRO])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def query(db, sql: str) -> list[tuple]:
    with duckdb.connect(str(db)) as con:
        return con.execute(sql).fetchall()


def test_metro_reads_the_version_that_carries_its_trips(db) -> None:
    versions = dict(
        query(
            db,
            "select mode, version from staging.stg_service_day_mode"
            " where service_date = '2026-11-18'",
        )
    )
    (day,) = query(
        db,
        "select version from staging.stg_service_day"
        " where service_date = '2026-11-18'",
    )[0]
    assert versions["bus"] == day
    assert versions["metro"] != day
    assert query(
        db,
        "select mode, realtime_trips, matched_trips from gold.dq_trip_match"
        " where service_date = '2026-11-18' order by 1",
    ) == [("bus", 3, 3), ("metro", 1, 1)]
    assert query(
        db,
        "select trip_id, outcome from gold.fct_trip_outcome"
        " where service_date = '2026-11-18' order by 1",
    ) == [
        ("B1", "ran"),
        ("B2", "ran"),
        ("B3", "ran"),
        ("M-new", "ran"),
    ]
