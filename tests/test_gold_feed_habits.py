"""Two habits of TfNSW's trip-update feeds are not judged (D-094).

The 13 Dec 2026 hand-check of the R4-01 ghost trips found that a
quarter of them came from how the feeds work, not from missing runs:

- The bus feed stops listing a trip about 120 minutes after its
  timetabled start. Every judged bus trip timetabled for longer had
  left the feed by then (30 Nov to 11 Dec), with stops still to go, so
  long routes such as 2451 and S908 read as vanished every weekday. L1
  here runs 180 minutes and leaves the feed at 120 with four stops to
  go: not judged. L2 leaves at 60, before the cap: still partial. L3
  leaves at 130 with three stops to go, past the cap, so the cap does
  not explain it: still partial (listing_cap_max_minutes, D-095).
- Some train runs are never in the trip updates at all, such as the
  four-stop Bathurst to Lithgow trains of the Blue Mountains line. T2
  runs between two stations no tracked trip of its route runs between:
  not judged. T3 runs between the same two ends as T1, which was
  tracked: still never seen. So does T4, which starts at another
  platform of T1's first station: ends are matched by station (D-097).
"""

from __future__ import annotations

import io
import zipfile
from datetime import UTC, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from transit_lakehouse.collector.config import Feed
from transit_lakehouse.collector.landing import Lander, PollRecord
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

ORIGIN = datetime(2026, 11, 17, 13, 0, tzinfo=UTC)  # 18 Nov, AEDT
BUS = Feed("buses_tripupdates", "trip_updates", "https://x/b", 30)
TRAIN = Feed("sydneytrains_tripupdates", "trip_updates", "https://x/t", 30)

# trip -> (route, stops, minutes between stops, first departure)
BUS_TRIPS = {
    "L1": ("B", 10, 20, 0),
    "L2": ("B", 10, 20, 0),
    "L3": ("B", 10, 20, 0),
}
# trip -> (route, first stop, last stop, minutes apart, first departure)
TRAIN_TRIPS = {
    "T1": ("T", 1, 8, 5, 0),
    "T2": ("T", 5, 8, 5, 10),
    "T3": ("T", 1, 8, 5, 10),
    "T4": ("T", 1, 8, 5, 20),
}
# bus trips leave the feed here
LISTED_UNTIL = {"L1": 120, "L2": 60, "L3": 130}
PLATFORM = {"T4": {1: "S1b"}}  # T4 starts at another platform of S1


def at(minutes: float) -> datetime:
    return ORIGIN + timedelta(hours=8, minutes=minutes)


def hms(t: datetime) -> str:
    s = int((t - ORIGIN).total_seconds())
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def bus_stops(trip: str) -> list[tuple[str, datetime]]:
    _, n, gap, start = BUS_TRIPS[trip]
    return [(f"B{i}", at(start + gap * (i - 1))) for i in range(1, n + 1)]


def train_stops(trip: str) -> list[tuple[str, datetime]]:
    _, first, last, gap, start = TRAIN_TRIPS[trip]
    swap = PLATFORM.get(trip, {})
    return [
        (swap.get(i, f"S{i}"), at(start + gap * (i - first)))
        for i in range(first, last + 1)
    ]


def gtfs() -> bytes:
    stop_rows = [
        f"B{i},Bus stop {i},-33.87,{151.0 + 0.01 * i},,0\n"
        for i in range(1, 11)
    ]
    stop_rows += [
        f"S{i},Station {i},-33.80,{151.0 + 0.02 * i},"
        f"{'ST1' if i == 1 else ''},0\n"
        for i in range(1, 9)
    ]
    stop_rows += [
        "S1b,Station 1 platform 2,-33.80,151.02,ST1,0\n",
        "ST1,Station 1,-33.80,151.02,,1\n",
    ]
    trips = [f"B,WK,{t},0\n" for t in BUS_TRIPS]
    trips += [f"T,WK,{t},0\n" for t in TRAIN_TRIPS]
    times = []
    for trip in BUS_TRIPS:
        for seq, (stop, t) in enumerate(bus_stops(trip), start=1):
            times.append(f"{trip},{hms(t)},{hms(t)},{stop},{seq}\n")
    for trip in TRAIN_TRIPS:
        for seq, (stop, t) in enumerate(train_stops(trip), start=1):
            times.append(f"{trip},{hms(t)},{hms(t)},{stop},{seq}\n")
    files = {
        "agency.txt": "agency_id,agency_name,agency_url,agency_timezone\n"
        "BO,Bus Operator,https://x,Australia/Sydney\n"
        "SydneyTrains,Sydney Trains,https://x,Australia/Sydney\n",
        "routes.txt": "route_id,agency_id,route_short_name,route_type\n"
        "B,BO,999,700\nT,SydneyTrains,BMT,2\n",
        "stops.txt": "stop_id,stop_name,stop_lat,stop_lon,"
        "parent_station,location_type\n" + "".join(stop_rows),
        "calendar.txt": "service_id,monday,tuesday,wednesday,thursday,"
        "friday,saturday,sunday,start_date,end_date\n"
        "WK,1,1,1,1,1,0,0,20261101,20261231\n",
        "trips.txt": "route_id,service_id,trip_id,direction_id\n"
        + "".join(trips),
        "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,"
        "stop_sequence\n" + "".join(times),
        "feed_info.txt": "feed_publisher_name,feed_version,"
        "feed_start_date,feed_end_date\nTfNSW,v1,20261117,20261231\n",
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


def bus_snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    for trip, until in LISTED_UNTIL.items():
        if not at(-10) <= t < at(until):
            continue
        ent = msg.entity.add()
        ent.id = trip
        tu = ent.trip_update
        tu.trip.trip_id = trip
        tu.trip.start_date = "20261118"
        for stop, due in bus_stops(trip):
            if due < t - timedelta(minutes=1):
                continue  # bus feeds drop each stop once passed
            stu = tu.stop_time_update.add()
            stu.stop_id = stop
            stu.arrival.time = int(due.timestamp())
    return msg.SerializeToString()


def train_snapshot(t: datetime) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    if t >= at(-10):  # T1 only, listed to the end of capture
        ent = msg.entity.add()
        ent.id = "T1"
        tu = ent.trip_update
        tu.trip.trip_id = "T1"
        for stop, _ in train_stops("T1"):
            stu = tu.stop_time_update.add()
            stu.stop_id = stop
            stu.arrival.delay = 0
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def gold_db(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("habits") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at(-30)
    while t <= at(210):
        for feed, snap in ((BUS, bus_snapshot), (TRAIN, train_snapshot)):
            lander.land(feed.name, t, snap(t))
            lander.record(
                PollRecord(
                    feed=feed.name,
                    fetched_at=t.isoformat(),
                    status=200,
                    outcome="new",
                    latency_ms=100.0,
                )
            )
        t += timedelta(seconds=60)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [BUS, TRAIN])
    build(data_dir, None, {"outcome_grace_minutes": 20}, None)
    return gold_paths(data_dir)["db"]


def outcomes(db) -> dict[str, tuple]:
    with duckdb.connect(str(db)) as con:
        rows = con.execute(
            "select trip_id, mode, tu_covered, outcome"
            " from gold.fct_trip_outcome where service_date = '2026-11-18'"
        ).fetchall()
    return {r[0]: r[1:] for r in rows}


def test_a_bus_dropped_at_the_listing_cap_is_not_judged(gold_db) -> None:
    got = outcomes(gold_db)
    assert got["L1"] == ("bus", True, "not_judged")
    assert got["L2"] == ("bus", True, "partial")
    # past listing_cap_max_minutes: a trip that really stopped (D-095)
    assert got["L3"] == ("bus", True, "partial")


def test_an_untracked_train_run_is_not_judged(gold_db) -> None:
    got = outcomes(gold_db)
    assert got["T1"] == ("train", True, "ran")
    assert got["T2"] == ("train", True, "not_judged")
    assert got["T3"] == ("train", True, "never_seen")
    # another platform of the same end station still counts as tracked
    assert got["T4"] == ("train", True, "never_seen")


def test_only_the_untracked_and_early_trips_are_ghosts(gold_db) -> None:
    with duckdb.connect(str(gold_db)) as con:
        ghosts = con.execute(
            "select trip_id from gold.fct_ghost_trip order by trip_id"
        ).fetchall()
    assert ghosts == [("L2",), ("L3",), ("T3",), ("T4",)]
