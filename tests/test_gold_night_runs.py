"""A night run belongs to the service day whose timetable dates it so.

On 5 Dec 2026 route 52 trip 2804266, timetabled at about 03:00 the
next morning on Friday's service day, also ran in the feed at 03:03 on
Friday morning, dated 5 Dec. Gold found no after-midnight run of it in
Thursday's timetable, so that run was not moved back a day: it stayed
on 5 Dec beside the real Friday-night run (dated 6 Dec, moved back to
5 Dec), and the two gave fct_headway duplicate keys (I-31, D-077).

Here the timetable runs E1 (24:30), N0 (26:50) and N1 (27:00) on
weekdays only.
Both run in the feed on Sunday night, dated Monday 23 Nov, which no
timetable day schedules, and on Monday night, dated 24 Nov, which is
Monday's service day. Only the Monday-night runs are Monday's trips.

The first fix (D-077) matched a run on the start date the timetable
implies, which dropped 12 metro runs after midnight on 5 Dec: the metro
feed dates them by the operating day. E1 is such a run, so the match
goes by time instead (D-078).
"""

from __future__ import annotations

import io
import zipfile
from datetime import UTC, date, datetime, timedelta

import duckdb
import pytest
from google.transit import gtfs_realtime_pb2

from transit_lakehouse.collector.config import Feed
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build, build_days, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

TU_FEED = Feed("buses_tripupdates", "trip_updates", "https://x/tu", 30)
MONDAY = date(2026, 11, 23)
# Monday 23 Nov 2026 starts at 13:00 UTC on 22 Nov (AEDT).
ORIGIN = datetime(2026, 11, 22, 13, 0, tzinfo=UTC)
# minutes after the origin
FIRST = {"E1": 24 * 60 + 30, "N0": 26 * 60 + 50, "N1": 27 * 60}
# E1 runs on Monday night only, and the feed dates it by the operating
# day, as the Sydney Metro feed does (D-078)
BY_SERVICE_DAY = {"E1": "20261123"}
STOPS = 3
# Each night's runs: the day origin they run from and their start_date
NIGHTS = {"20261123": ORIGIN - timedelta(days=1), "20261124": ORIGIN}


def sched(origin: datetime, trip: str, seq: int) -> datetime:
    return origin + timedelta(minutes=FIRST[trip] + 2 * (seq - 1))


def gtfs() -> bytes:
    def hms(m: int) -> str:
        return f"{m // 60:02d}:{m % 60:02d}:00"

    files = {
        "agency.txt": "agency_id,agency_name,agency_url,agency_timezone\n"
        "A1,Test Buses,https://x,Australia/Sydney\n",
        "routes.txt": "route_id,agency_id,route_short_name,route_type\n"
        "R1,A1,52,700\n",
        "stops.txt": "stop_id,stop_name,stop_lat,stop_lon\n"
        + "".join(
            f"S{i},Stop {i},-33.87,{151.20 + 0.01 * i}\n"
            for i in range(1, STOPS + 1)
        ),
        "calendar.txt": "service_id,monday,tuesday,wednesday,thursday,"
        "friday,saturday,sunday,start_date,end_date\n"
        "WK,1,1,1,1,1,0,0,20261101,20261231\n",
        "trips.txt": "route_id,service_id,trip_id,direction_id\n"
        + "".join(f"R1,WK,{t},0\n" for t in FIRST),
        "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,"
        "stop_sequence\n"
        + "".join(
            f"{t},{hms(m + 2 * (i - 1))},{hms(m + 2 * (i - 1))},S{i},{i}\n"
            for t, m in FIRST.items()
            for i in range(1, STOPS + 1)
        ),
        "feed_info.txt": "feed_publisher_name,feed_version,"
        "feed_start_date,feed_end_date\nTfNSW,v1,20261101,20261231\n",
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


def snapshot(t: datetime, start_date: str, origin: datetime) -> bytes:
    """Each trip is listed from 20 min before its start, on time, and
    drops each stop 30 s after it is due."""
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    msg.header.timestamp = int(t.timestamp())
    for trip in FIRST:
        if trip in BY_SERVICE_DAY and origin != ORIGIN:
            continue
        if t < sched(origin, trip, 1) - timedelta(minutes=20):
            continue
        stops = [
            i
            for i in range(1, STOPS + 1)
            if t < sched(origin, trip, i) + timedelta(seconds=30)
        ]
        if not stops:
            continue
        ent = msg.entity.add()
        ent.id = trip
        tu = ent.trip_update
        tu.trip.trip_id = trip
        tu.trip.start_date = BY_SERVICE_DAY.get(trip, start_date)
        for i in stops:
            stu = tu.stop_time_update.add()
            stu.stop_sequence = i
            stu.stop_id = f"S{i}"
            stu.arrival.delay = 0
            stu.arrival.time = int(sched(origin, trip, i).timestamp())
    return msg.SerializeToString()


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("night_runs") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 20, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    for start_date, origin in NIGHTS.items():
        t = origin + timedelta(hours=24)
        while t <= origin + timedelta(hours=27, minutes=20):
            lander.land(TU_FEED.name, t, snapshot(t, start_date, origin))
            t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    return data_dir


GRACE = {"outcome_grace_minutes": 20}


def query(data_dir, sql: str) -> list[tuple]:
    with duckdb.connect(str(gold_paths(data_dir)["db"])) as con:
        return con.execute(sql).fetchall()


def monday_runs(data_dir) -> list[tuple]:
    return query(
        data_dir,
        "select distinct trip_id, start_date from gold.fct_stop_arrival"
        f" where service_date = date '{MONDAY}' order by 1",
    )


def failed(data_dir) -> list[str]:
    return [
        n
        for (n,) in query(
            data_dir,
            "select node from gold.dq_results"
            " where status not in ('pass', 'success')",
        )
    ]


@pytest.mark.parametrize("windowed", [False, True])
def test_only_the_timetabled_night_run_is_mondays(data_dir, windowed) -> None:
    if windowed:
        build_days(data_dir, [MONDAY], GRACE, None)
    else:
        build(data_dir, None, GRACE, None)
    assert monday_runs(data_dir) == [
        ("E1", "20261123"),
        ("N0", "20261124"),
        ("N1", "20261124"),
    ]
    # Half of Monday's realtime runs are Sunday night's, which rightly
    # fails the match share; nothing else may fail (the headway keys
    # and the stop arrival bars did before D-077).
    assert [n for n in failed(data_dir) if "trip_match" not in n] == []
    # Monday's headways: N0 after E1, N1 after N0, once each
    assert query(
        data_dir,
        "select prev_trip_id, trip_id, count(*) from gold.fct_headway"
        f" where service_date = date '{MONDAY}' group by all order by 1",
    ) == [("E1", "N0", STOPS), ("N0", "N1", STOPS)]


def test_the_unscheduled_run_counts_as_unmatched(data_dir) -> None:
    build(data_dir, None, GRACE, None)
    # Sunday night's runs, dated Monday, are no trip of Monday's
    # timetable, so the match share shows them (D-077); E1, dated by
    # its operating day, is Monday's trip (D-078)
    assert query(
        data_dir,
        "select realtime_trips, matched_trips from gold.dq_trip_match"
        f" where service_date = date '{MONDAY}' and mode = 'bus'",
    ) == [(5, 3)]


def test_each_night_run_is_its_own_days_outcome(data_dir) -> None:
    build(data_dir, None, GRACE, None)
    # E1, dated by its operating day, ran: joining on start_date read
    # it as never seen (D-078); N0 ran on Monday night (N1 ends too
    # close to the last snapshot to be judged)
    assert query(
        data_dir,
        "select trip_id, outcome from gold.fct_trip_outcome"
        f" where service_date = date '{MONDAY}' and trip_id <> 'N1'"
        " order by 1",
    ) == [("E1", "ran"), ("N0", "ran")]
