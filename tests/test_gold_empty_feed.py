"""A feed that answers empty after carrying trips shows nothing (D-092).

On 11 Dec 2026 at 07:07:33 UTC both Sydney Metro feeds dropped from 82
trips to none in one poll and stayed empty while metro ran. Every poll
succeeded, so capture held, and 129 metro trips read as ghosts: 58
vanished at that poll, 71 never seen after it. An empty stretch next to
at least ``mass_removal_min_trips`` is treated like a frozen feed
(D-085): the trips it overlaps are not judged. Here T1 is the only trip,
so the fixture lowers that bar to 1; at 2, the same day is judged.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import duckdb
import pytest

from tests.test_gold_stale_listing import outcome, snapshot
from tests.test_gold_train_vanish import TU_FEED, at, gtfs
from transit_lakehouse.collector.landing import Lander, PollRecord
from transit_lakehouse.gold.__main__ import build, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable


def build_day(tmp_path_factory, min_trips: int, **extra):
    data_dir = tmp_path_factory.mktemp("empty") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at(-30)
    while t <= at(60):
        # T1 is listed until 08:12, then every snapshot is empty but new
        # (its header time moves on), as the metro feeds were.
        lander.land(TU_FEED.name, t, snapshot(t, leaves=True))
        lander.record(
            PollRecord(
                feed=TU_FEED.name,
                fetched_at=t.isoformat(),
                status=200,
                outcome="new",
                latency_ms=100.0,
            )
        )
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    variables = {
        "outcome_grace_minutes": 20,
        "mass_removal_min_trips": min_trips,
        **extra,
    }
    build(data_dir, None, variables, None)
    return gold_paths(data_dir)["db"]


@pytest.fixture(scope="module")
def empty_db(tmp_path_factory):
    return build_day(tmp_path_factory, min_trips=1)


@pytest.fixture(scope="module")
def judged_db(tmp_path_factory):
    return build_day(tmp_path_factory, min_trips=2)


@pytest.fixture(scope="module")
def open_start_db(tmp_path_factory):
    # The files read begin with the feed empty (at(-30) to at(-10), when
    # T1 is first listed): a stretch with no snapshot before it (D-095).
    return build_day(
        tmp_path_factory, min_trips=2, empty_gap_open_min_minutes=15
    )


def test_a_trip_when_the_feed_went_empty_is_not_judged(empty_db) -> None:
    assert outcome(empty_db, "tu_covered, tu_quiet, outcome") == [
        (True, True, "not_judged")
    ]
    with duckdb.connect(str(empty_db)) as con:
        gaps = con.execute(
            "select gap_from, gap_to, before_trips, after_trips"
            " from staging.stg_empty_gap"
        ).fetchall()
        ghosts = con.execute("select count(*) from gold.fct_ghost_trip")
        assert ghosts.fetchall() == [(0,)]
    # The empty run before T1 is listed is next to one trip as well, but
    # ends as T1's run begins; the run from 08:12 stays empty to the end.
    assert [g[:2] for g in gaps if g[0] >= at(0)] == [(at(12), at(60))]


def test_an_empty_feed_next_to_few_trips_is_still_judged(judged_db) -> None:
    assert outcome(judged_db, "tu_quiet, outcome") == [(False, "partial")]


def test_an_empty_start_of_the_files_counts_if_long(open_start_db) -> None:
    # Codex review, 14 Dec: an outage that began before the files read
    # and ends with only a few trips has no big snapshot next to it.
    with duckdb.connect(str(open_start_db)) as con:
        gaps = con.execute(
            "select gap_from, gap_to, before_trips, after_trips"
            " from staging.stg_empty_gap order by gap_from"
        ).fetchall()
    # fct_trip_outcome then skips the trips it overlaps, as tested above
    assert gaps[0] == (at(-30), at(-10), None, 1)


def test_a_short_empty_start_is_not_an_outage(judged_db) -> None:
    # At the 180-minute default the 20 empty minutes before T1 do not
    # count, so T1 is still judged (the test above).
    with duckdb.connect(str(judged_db)) as con:
        n = con.execute("select count(*) from staging.stg_empty_gap")
        assert n.fetchall() == [(0,)]
