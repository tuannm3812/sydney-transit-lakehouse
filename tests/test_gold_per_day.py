"""A windowed build replaces its own service days and keeps the rest.

The nightly build (`gold build --day`, D-060) reads one day of silver and
rebuilds only that day in the per-day models, so the history it built
on earlier nights must survive it unchanged, and building a day twice
must not double it. Uses the bus day of test_gold_capped.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import duckdb
import pytest

from tests.test_gold_capped import TU_FEED, at, gtfs, snapshot
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.gold.__main__ import build_days, gold_paths
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog
from transit_lakehouse.worker.timetable import run_timetable

DAY = date(2026, 11, 18)
PER_DAY = ("fct_trip_outcome", "fct_stop_arrival", "dq_trip_match")


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("per_day") / "data"
    lander = Lander(data_dir)
    lander.land(
        "static_gtfs",
        datetime(2026, 11, 17, 7, 45, tzinfo=UTC),
        gtfs(),
        compress=False,
    )
    t = at("07:30")
    while t <= at("08:40"):
        lander.land(TU_FEED.name, t, snapshot(t))
        t += timedelta(seconds=30)
    catalog = open_catalog(data_dir, env={})
    run_timetable(data_dir, catalog)
    run_once(data_dir, catalog, [TU_FEED])
    return data_dir


def counts(data_dir) -> dict[str, list[tuple]]:
    db = gold_paths(data_dir)["db"]
    with duckdb.connect(str(db)) as con:
        out = {
            m: con.execute(
                f"select service_date::varchar, count(*) from gold.{m}"  # noqa: S608
                " group by 1 order by 1"
            ).fetchall()
            for m in PER_DAY
        }
        # the hot spots read every day built, not the latest window
        out["mart_bunching_hotspot"] = con.execute(
            "select sum(headways), max(service_days)"
            " from gold.mart_bunching_hotspot"
        ).fetchall()
    return out


def test_a_later_day_keeps_the_earlier_one(data_dir) -> None:
    grace = {"outcome_grace_minutes": 20}
    build_days(data_dir, [DAY], grace, None)
    first = counts(data_dir)
    assert all(
        rows and rows[0][0] == "2026-11-18"
        for m, rows in first.items()
        if m in PER_DAY
    )
    assert first["mart_bunching_hotspot"][0][0] > 0
    # the next two nights: days with no data of their own (the second
    # one's window no longer reaches the first day at all)
    build_days(
        data_dir,
        [DAY + timedelta(days=1), DAY + timedelta(days=2)],
        grace,
        None,
    )
    assert counts(data_dir) == first
    # the same day again replaces it rather than adding to it
    build_days(data_dir, [DAY], grace, None)
    assert counts(data_dir) == first
    db = gold_paths(data_dir)["db"]
    with duckdb.connect(str(db)) as con:
        windows = con.execute(
            "select distinct service_date_from::varchar,"
            " service_date_to::varchar from gold.dq_results order by 1"
        ).fetchall()
    assert windows == [
        ("2026-11-18", "2026-11-18"),
        ("2026-11-19", "2026-11-19"),
        ("2026-11-20", "2026-11-20"),
    ]


def test_a_day_rebuilt_to_no_rows_is_cleared(data_dir) -> None:
    # delete+insert deletes only the keys of its new rows, so a day whose
    # rebuild produces nothing kept its old rows (review 2026-11-29, #3)
    grace = {"outcome_grace_minutes": 20}
    build_days(data_dir, [DAY], grace, None)
    later = DAY + timedelta(days=3)
    db = gold_paths(data_dir)["db"]
    with duckdb.connect(str(db)) as con:
        for m in PER_DAY:
            con.execute(
                f"insert into gold.{m} select * replace"  # noqa: S608
                f" (date '{later}' as service_date)"
                f" from gold.{m} limit 1"
            )
    build_days(data_dir, [later], grace, None)
    assert all(
        later.isoformat() not in [d for d, _ in rows]
        for m, rows in counts(data_dir).items()
        if m in PER_DAY
    )


def unique_status(data_dir, model: str) -> str:
    db = gold_paths(data_dir)["db"]
    with duckdb.connect(str(db)) as con:
        (status,) = con.execute(
            "select arg_max(status, run_at) from gold.dq_results"
            " where node like 'unique_combination_' || ? || '%'",
            [model],
        ).fetchone()
    return status


def test_duplicate_checks_read_only_the_build_window(data_dir) -> None:
    # every day ever built outgrew the build's memory (I-48): a windowed
    # build checks its own days, and one day either side for
    # fct_stop_arrival, whose key has the start date, not the day
    grace = {"outcome_grace_minutes": 20}
    build_days(data_dir, [DAY], grace, None)
    db = gold_paths(data_dir)["db"]

    def duplicate(day: date) -> None:
        with duckdb.connect(str(db)) as con:
            # the same row twice, so the day holds a duplicate key
            con.execute(
                "insert into gold.fct_stop_arrival"
                " with one as (select * replace"
                f" (date '{day}' as service_date)"
                " from gold.fct_stop_arrival"
                f" where service_date = date '{DAY}' limit 1)"
                " select * from one union all select * from one"
            )

    later = DAY + timedelta(days=10)
    # a duplicate well outside the window is not read
    duplicate(DAY - timedelta(days=5))
    build_days(data_dir, [later], grace, None)
    assert unique_status(data_dir, "fct_stop_arrival") == "pass"
    # one on the day before the window is
    duplicate(later + timedelta(days=1))
    build_days(data_dir, [later + timedelta(days=2)], grace, None)
    assert unique_status(data_dir, "fct_stop_arrival") == "fail"
