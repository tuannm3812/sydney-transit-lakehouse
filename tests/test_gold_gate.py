"""Phase 2 gate check (D-057) on small hand-made gold databases.

Each test starts from two green service days and breaks one thing, so
it shows the check that catches it. The last tests run the gate on a
real dbt build (from tests/test_gold.py) and draft the R2-02 report.
"""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import duckdb
import pytest

from tests.test_gold import gold_db  # noqa: F401  (pytest fixture)
from transit_lakehouse.gold import gate, gate_report
from transit_lakehouse.gold.__main__ import main
from transit_lakehouse.reports.render import parse

DBT_DIR = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "transit_lakehouse"
    / "gold"
    / "dbt"
)

D1, D2 = date(2026, 11, 25), date(2026, 11, 26)
MODES = ("bus", "ferry")
SNAP_INSERT = (
    "insert into bronze.snapshot (feed, mode, kind, fetched_at, entities)"
    " values"
)


def _origin(day: date) -> datetime:
    # Sydney local midnight in UTC (AEDT, UTC+11).
    return datetime(day.year, day.month, day.day, tzinfo=UTC) - timedelta(
        hours=11
    )


def make_db(path: Path, days: tuple[date, ...] = (D1, D2)) -> Path:
    """Gold, staging and bronze tables for green days of two modes.

    Each mode and day has 40 trips of operator A (covered) and 10 of
    operator Q (no realtime, so not_judged under D-038).
    """
    con = duckdb.connect(str(path))
    for schema in ("gold", "staging", "bronze"):
        con.execute(f"create schema {schema}")
    con.execute(
        """
        create table gold.fct_trip_outcome (
            service_date date, trip_id varchar, mode varchar,
            agency_id varchar, sched_start_utc timestamptz,
            sched_end_utc timestamptz, outcome varchar, seen_tu boolean,
            tu_covered boolean, operator_covered boolean,
            left_feed_at timestamptz)
        """
    )
    con.execute(
        """
        create table staging.stg_rt_trip_state (
            mode varchar, feed varchar, trip_id varchar,
            service_date date, trip_status varchar, stop_count integer,
            fetched_at timestamptz)
        """
    )
    con.execute(
        """
        create table bronze.snapshot (
            feed varchar, mode varchar, kind varchar,
            fetched_at timestamptz, entities integer,
            decode_error varchar default null)
        """
    )
    con.execute(
        """
        create table staging.stg_capture_window (
            feed varchar, mode varchar, kind varchar, stretch bigint,
            covered_from timestamptz, covered_to timestamptz)
        """
    )
    first = _origin(days[0])
    last = _origin(days[-1]) + timedelta(days=1, hours=8)
    for mode in MODES:
        feed = f"{mode}_tripupdates"
        con.execute(
            "insert into staging.stg_capture_window values"
            " (?, ?, 'trip_updates', 1, ?, ?)",
            [feed, mode, first, last],
        )
        for day in days:
            o = _origin(day)
            for i in range(50):
                agency = "A" if i < 40 else "Q"
                start = o + timedelta(hours=6, minutes=10 * i)
                end = start + timedelta(minutes=40)
                ran = agency == "A"
                left = end + timedelta(minutes=1) if ran else None
                trip = f"{mode}-{day:%d}-{i}"
                con.execute(
                    "insert into gold.fct_trip_outcome values"
                    " (?, ?, ?, ?, ?, ?, ?, ?, true, ?, ?)",
                    [
                        day,
                        trip,
                        mode,
                        agency,
                        start,
                        end,
                        "ran" if ran else "not_judged",
                        ran,
                        ran,
                        left,
                    ],
                )
                if ran:
                    con.execute(
                        "insert into staging.stg_rt_trip_state values"
                        " (?, ?, ?, ?, 'REMOVED', 0, ?)",
                        [mode, feed, trip, day, left],
                    )
                    con.execute(
                        SNAP_INSERT + " (?, ?, 'trip_updates', ?, 30)",
                        [feed, mode, left - timedelta(seconds=30)],
                    )
                    con.execute(
                        SNAP_INSERT + " (?, ?, 'trip_updates', ?, 29)",
                        [feed, mode, left],
                    )
    remart(con)
    retrip(con)
    con.execute(
        """
        create table gold.dq_trip_match as
        select service_date, mode, count(*) filter (seen_tu)
            as realtime_trips, 1.0 as match_share
        from gold.fct_trip_outcome group by all
        """
    )
    con.execute(
        """
        create table gold.dq_stop_arrival as
        select service_date, mode, 1.0 as delay_sane_share,
            0.99 as schedule_agree_share, 500 as schedule_checked,
            1.0 as before_exit_share
        from gold.dq_trip_match
        """
    )
    con.execute(
        """
        create table gold.dq_arrival_position as
        select service_date, mode, 0.95 as within_150m_share
        from gold.dq_trip_match
        """
    )
    con.execute(
        """
        create table gold.dq_position_plausibility as
        select service_date as obs_date, mode, 0.999 as plausible_share
        from gold.dq_trip_match
        """
    )
    con.execute(
        """
        create table gold.dq_results (
            run_id varchar, run_at timestamptz, service_date_from date,
            service_date_to date, node varchar, resource_type varchar,
            status varchar, failures bigint, message varchar,
            seconds double)
        """
    )
    run_at = last + timedelta(hours=1)
    models = [(m, "model", "success") for m in sorted(gate.model_names())]
    for node, kind, status in [
        *models,
        ("not_null_fct_stop_arrival_sched_arrival_utc.ab12", "test", "pass"),
        (
            "share_at_least_dq_trip_match_match_share__0_95.cd34",
            "test",
            "pass",
        ),
    ]:
        con.execute(
            "insert into gold.dq_results values"
            " ('run-1', ?, null, null, ?, ?, ?, 0, null, 1.0)",
            [run_at, node, kind, status],
        )
    con.close()
    return path


def remart(con: duckdb.DuckDBPyConnection) -> None:
    """The route mart's day totals, as the dbt model counts them."""
    con.execute(
        """
        create or replace table gold.mart_route_reliability as
        select service_date, mode,
            count(*) filter (tu_covered and operator_covered)
                as trips_covered,
            count(*) filter (outcome = 'never_seen') as trips_never_seen
        from gold.fct_trip_outcome group by all
        """
    )


@pytest.fixture
def db(tmp_path: Path) -> Path:
    return make_db(tmp_path / "transit.duckdb")


def render_model(path: Path) -> str:
    """A dbt model's SQL with its Jinja filled in as dbt would, for the
    hand-made tables here: the test runs the production model, not a
    copy of it (review 2026-11-29, #13)."""
    import jinja2
    import yaml

    project = DBT_DIR / "dbt_project.yml"
    variables = yaml.safe_load(project.read_text())["vars"]

    def var(name: str):
        return variables[name]

    def mode_list(name: str) -> str:
        return "(" + ", ".join(f"'{m}'" for m in variables[name]) + ")"

    def ref(name: str) -> str:
        return f"staging.{name}" if name.startswith("stg_") else f"gold.{name}"

    env = jinja2.Environment(autoescape=False)  # noqa: S701 (SQL)
    return env.from_string(path.read_text()).render(
        var=var,
        mode_list=mode_list,
        ref=ref,
        source=lambda schema, table: f"{schema}.{table}",
        per_day=lambda *a, **k: "",
        window_rows=lambda *a, **k: "",
    )


def retrip(con: duckdb.DuckDBPyConnection) -> None:
    """gold.dq_trip_left from the staging and bronze rows, by the model."""
    sql = render_model(DBT_DIR / "models" / "quality" / "dq_trip_left.sql")
    con.execute(f"create or replace table gold.dq_trip_left as {sql}")


def run(db: Path, **kw) -> dict:
    with duckdb.connect(str(db)) as con:
        retrip(con)
    with duckdb.connect(str(db), read_only=True) as con:
        return gate.run_gate(con, **kw)


def failed(result: dict) -> set[tuple[str, str, str | None]]:
    return {
        (d["service_date"], c["check"], c["mode"])
        for d in result["days"]
        for c in d["checks"]
        if c["status"] == "fail"
    }


def sql(db: Path, *statements: str) -> None:
    with duckdb.connect(str(db)) as con:
        for s in statements:
            con.execute(s)


def test_bars_come_from_the_quality_schema() -> None:
    bars = {(b.model, b.column): b.threshold for b in gate.quality_bars()}
    assert bars[("dq_trip_match", "match_share")] == 0.95
    assert bars[("dq_arrival_position", "within_150m_share")] == 0.9
    assert len(bars) == 6


def test_two_green_days_are_a_run_of_two(db: Path) -> None:
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "green"]
    assert failed(res) == set()
    assert res["modes"] == ["bus", "ferry"]
    assert res["streak_days"] == 2 and res["streak_start"] == "2026-11-25"
    assert not res["passed"]
    assert res["earliest_pass_day"] == "2026-12-01"
    assert run(db, days_needed=2)["passed"]


def test_a_mode_missing_from_the_window_is_still_required(db: Path) -> None:
    # bronze.snapshot holds only the last build's window (D-060): the
    # ferry feed absent from it all must not drop ferry from the gate,
    # whose history says it ran (review 2026-11-29, #4)
    sql(
        db,
        "delete from bronze.snapshot where mode = 'ferry'",
        "delete from gold.dq_trip_match"
        " where mode = 'ferry' and service_date = date '2026-11-26'",
    )
    res = run(db)
    assert res["modes"] == ["bus", "ferry"]
    assert ("2026-11-26", "modes", "ferry") in failed(res)


def test_a_day_whose_grace_has_not_passed_is_open(db: Path) -> None:
    sql(
        db,
        "update staging.stg_capture_window"
        " set covered_to = timestamptz '2026-11-26 00:00:00+00'",
    )
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "open"]
    assert res["streak_days"] == 1


def test_a_rebuilt_older_day_does_not_reopen_later_days(db: Path) -> None:
    # Rebuilding 25 Nov moves the staging window back to 25 Nov; 26 Nov
    # was built after it closed and keeps that capture (7 Dec 2026)
    sql(
        db,
        "update staging.stg_capture_window"
        " set covered_to = timestamptz '2026-11-26 00:00:00+00'",
    )
    sql(
        db,
        "create table gold.dq_day_capture as select * from (values"
        " (date '2026-11-25', timestamptz '2026-11-26 00:00:00+00'),"
        " (date '2026-11-26', timestamptz '2026-11-26 21:00:00+00'))"
        " as t(service_date, tu_captured_to)",
    )
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "green"]
    assert res["streak_days"] == 2


def test_a_later_days_capture_closes_a_day_with_no_row(db: Path) -> None:
    # 25 Nov was built before dq_day_capture existed; a rebuild of an
    # older day moved staging back, and only 26 Nov has a row (I-40)
    sql(
        db,
        "update staging.stg_capture_window"
        " set covered_to = timestamptz '2026-11-24 00:00:00+00'",
        "create table gold.dq_day_capture as select * from (values"
        " (date '2026-11-26', timestamptz '2026-11-26 21:00:00+00'))"
        " as t(service_date, tu_captured_to)",
    )
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "green"]


def test_a_red_day_restarts_the_run(tmp_path: Path) -> None:
    db = make_db(tmp_path / "transit.duckdb", (D1, D2, D2 + timedelta(days=1)))
    sql(
        db,
        "update gold.dq_trip_match set match_share = 0.9"
        " where service_date = '2026-11-26' and mode = 'ferry'",
    )
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "red", "green"]
    assert failed(res) == {
        ("2026-11-26", "bar:dq_trip_match.match_share", "ferry")
    }
    assert res["streak_days"] == 1 and res["streak_start"] == "2026-11-27"


def test_a_failing_share_test_does_not_fail_the_build(db: Path) -> None:
    # The whole-build test fails when any day breaks the bar; the gate
    # judges that bar per day instead, so only a structural test counts.
    sql(
        db,
        "update gold.dq_results set status = 'fail'"
        " where node like 'share_at_least%'",
    )
    assert failed(run(db)) == set()
    sql(
        db,
        "update gold.dq_results set status = 'fail'"
        " where node like 'not_null%'",
    )
    assert ("2026-11-25", "build", None) in failed(run(db))


def test_a_build_before_the_day_closed_does_not_count(db: Path) -> None:
    sql(
        db,
        "update gold.dq_results"
        " set run_at = timestamptz '2026-11-26 05:00:00+00'",
    )
    res = run(db)
    assert ("2026-11-26", "build", None) in failed(res)
    assert ("2026-11-25", "build", None) not in failed(res)


def test_a_windowed_build_covers_only_its_days(db: Path) -> None:
    sql(
        db,
        "update gold.dq_results set service_date_from = '2026-11-26',"
        " service_date_to = '2026-11-26'",
    )
    assert ("2026-11-25", "build", None) in failed(run(db))


def test_a_missing_mode_fails_the_day(db: Path) -> None:
    sql(
        db,
        "delete from gold.dq_trip_match"
        " where service_date = '2026-11-26' and mode = 'ferry'",
    )
    assert ("2026-11-26", "modes", "ferry") in failed(run(db))
    # Asked for a mode the lakehouse never had: every day fails.
    res = run(db, modes=["bus", "ferry", "metro"])
    assert ("2026-11-25", "modes", "metro") in failed(res)


def test_mode_option_leaves_other_modes_out(db: Path) -> None:
    sql(
        db,
        "update gold.dq_trip_match set match_share = 0.5 where mode = 'ferry'",
    )
    assert failed(run(db))
    res = run(db, modes=["bus"])
    assert failed(res) == set()
    modes = {c["mode"] for d in res["days"] for c in d["checks"]}
    assert modes == {None, "bus"}


def test_a_share_from_no_rows_warns(db: Path) -> None:
    # a train day with only delay predictions checks no schedule at all:
    # the share is null, which is a small sample, not a missing row
    # (D-059; review 2026-11-29, PR #3)
    sql(
        db,
        "update gold.dq_stop_arrival set schedule_agree_share = null,"
        " schedule_checked = 0 where mode = 'ferry'",
    )
    res = run(db)
    assert failed(res) == set()
    [check] = [
        c
        for c in res["days"][0]["checks"]
        if c["check"] == "bar:dq_stop_arrival.schedule_agree_share"
        and c["mode"] == "ferry"
    ]
    assert check["status"] == "warn" and check["value"] is None
    # a mode with no row at all still fails
    sql(db, "delete from gold.dq_stop_arrival where mode = 'ferry'")
    assert (
        "2026-11-25",
        "bar:dq_stop_arrival.schedule_agree_share",
        "ferry",
    ) in failed(run(db))


def test_a_share_from_few_rows_warns(db: Path) -> None:
    sql(
        db,
        "update gold.dq_stop_arrival set schedule_agree_share = 0.6,"
        " schedule_checked = 14 where mode = 'ferry'",
    )
    res = run(db)
    assert failed(res) == set()
    warns = {
        (c["check"], c["mode"])
        for c in res["days"][0]["checks"]
        if c["status"] == "warn"
    }
    assert warns == {("bar:dq_stop_arrival.schedule_agree_share", "ferry")}
    sql(db, "update gold.dq_stop_arrival set schedule_checked = 100")
    assert (
        "2026-11-25",
        "bar:dq_stop_arrival.schedule_agree_share",
        "ferry",
    ) in failed(run(db))


def test_a_day_missing_from_gold_breaks_the_run(tmp_path: Path) -> None:
    db = make_db(tmp_path / "transit.duckdb", (D1, D2 + timedelta(days=1)))
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "green"]
    assert res["streak_days"] == 1 and res["streak_start"] == "2026-11-27"


def test_a_missing_bar_row_fails_and_light_rail_warns(db: Path) -> None:
    sql(
        db,
        "delete from gold.dq_arrival_position"
        " where service_date = '2026-11-26' and mode = 'ferry'",
        "update gold.dq_stop_arrival set delay_sane_share = null"
        " where service_date = '2026-11-25' and mode = 'bus'",
    )
    assert failed(run(db)) == {
        ("2026-11-26", "bar:dq_arrival_position.within_150m_share", "ferry"),
        ("2026-11-25", "bar:dq_stop_arrival.delay_sane_share", "bus"),
    }
    sql(
        db,
        "update gold.fct_trip_outcome set mode = 'lightrail'"
        " where mode = 'ferry'",
        "update staging.stg_rt_trip_state set mode = 'lightrail'"
        " where mode = 'ferry'",
        "update bronze.snapshot set mode = 'lightrail' where mode = 'ferry'",
        "update gold.dq_trip_match set mode = 'lightrail'"
        " where mode = 'ferry'",
        "delete from gold.dq_arrival_position where mode = 'ferry'",
    )
    with duckdb.connect(str(db)) as con:
        remart(con)
    res = run(db)
    warns = {
        (c["check"], c["mode"])
        for d in res["days"]
        for c in d["checks"]
        if c["status"] == "warn"
    }
    # No light rail arrivals yet (O-04): every arrival bar warns.
    assert warns == {
        ("bar:dq_arrival_position.within_150m_share", "lightrail"),
        ("bar:dq_stop_arrival.delay_sane_share", "lightrail"),
        ("bar:dq_stop_arrival.schedule_agree_share", "lightrail"),
        ("bar:dq_stop_arrival.before_exit_share", "lightrail"),
    }
    assert failed(res) == {
        ("2026-11-25", "bar:dq_stop_arrival.delay_sane_share", "bus")
    }


def test_plausibility_is_expected_where_positions_land(db: Path) -> None:
    sql(
        db,
        "insert into bronze.snapshot (feed, mode, kind, fetched_at, entities)"
        " values ('bus_vehiclepos', 'bus', 'vehicle_positions',"
        " timestamptz '2026-11-25 01:00:00+00', 10)",
        "delete from gold.dq_position_plausibility where mode = 'bus'"
        " and obs_date = '2026-11-26'",
    )
    assert failed(run(db)) == {
        ("2026-11-26", "bar:dq_position_plausibility.plausible_share", "bus")
    }


def test_a_partial_select_run_does_not_hide_a_failed_build(db: Path) -> None:
    sql(
        db,
        "update gold.dq_results set status = 'error'"
        " where node = 'fct_trip_outcome'",
        "insert into gold.dq_results values ('run-2',"
        " timestamptz '2026-11-28 00:00:00+00', null, null,"
        " 'fct_trip_outcome', 'model', 'success', 0, null, 1.0)",
    )
    res = run(db)
    assert ("2026-11-25", "build", None) in failed(res)
    build = next(c for c in res["days"][0]["checks"] if c["check"] == "build")
    assert "run run-1" in build["detail"]


def test_a_model_added_later_keeps_earlier_builds_full(db: Path) -> None:
    # run-1 predates dq_day_capture; run-2, a later nightly build of
    # another day, is the first to hold it (8 Dec 2026, I-38)
    sql(
        db,
        "delete from gold.dq_results where node = 'dq_day_capture'",
        "insert into gold.dq_results select 'run-2',"
        " timestamptz '2026-11-28 00:00:00+00', date '2026-11-27',"
        " date '2026-11-27', node, resource_type, status, failures,"
        " message, seconds from gold.dq_results where run_id = 'run-1'",
        "insert into gold.dq_results values ('run-2',"
        " timestamptz '2026-11-28 00:00:00+00', date '2026-11-27',"
        " date '2026-11-27', 'dq_day_capture', 'model', 'success', 0,"
        " null, 1.0)",
    )
    res = run(db)
    assert [d["status"] for d in res["days"]] == ["green", "green"]
    # a partial run after it still does not count as full
    sql(
        db,
        "delete from gold.dq_results where run_id = 'run-2'",
        "insert into gold.dq_results values ('run-2',"
        " timestamptz '2026-11-28 00:00:00+00', null, null,"
        " 'dq_day_capture', 'model', 'success', 0, null, 1.0)",
        "update gold.dq_results set status = 'error'"
        " where run_id = 'run-1' and node = 'fct_trip_outcome'",
    )
    assert ("2026-11-25", "build", None) in failed(run(db))


def test_burst_check_skips_unreadable_files(db: Path) -> None:
    # D-049: the worker keeps the last readable snapshot as its baseline,
    # so an unreadable file (0 entities) must not be the one compared.
    t = datetime(2026, 11, 25, 3, 0, tzinfo=UTC)
    with duckdb.connect(str(db)) as con:
        for i, (n, err) in enumerate([(200, None), (0, "decode_error")]):
            con.execute(
                "insert into bronze.snapshot values"
                " ('bus_tripupdates', 'bus', 'trip_updates', ?, ?, ?)",
                [t + timedelta(seconds=30 * i), n, err],
            )
        con.execute(
            "insert into bronze.snapshot values"
            " ('bus_tripupdates', 'bus', 'trip_updates', ?, 40, null)",
            [t + timedelta(seconds=60)],
        )
        for i in range(150):
            con.execute(
                "insert into staging.stg_rt_trip_state values"
                " ('bus', 'bus_tripupdates', ?, '2026-11-25',"
                " 'REMOVED', 0, ?)",
                [f"x{i}", t + timedelta(seconds=60)],
            )
    assert failed(run(db)) == {("2026-11-25", "trip_left:burst", "bus")}


def test_a_capture_gap_fails_the_capture_check(db: Path) -> None:
    sql(
        db,
        "update gold.fct_trip_outcome set tu_covered = false,"
        " outcome = 'not_judged'"
        " where service_date = '2026-11-25' and mode = 'bus'"
        " and trip_id in ('bus-25-0', 'bus-25-1', 'bus-25-2')",
    )
    with duckdb.connect(str(db)) as con:
        remart(con)
    res = run(db)
    assert failed(res) == {("2026-11-25", "capture", "bus")}
    check = next(
        c
        for c in res["days"][0]["checks"]
        if c["check"] == "capture" and c["mode"] == "bus"
    )
    assert check["value"] == pytest.approx(47 / 50)


def test_an_uncovered_operator_judged_a_ghost_fails(db: Path) -> None:
    # D-038: an operator with no realtime that day is never a ghost.
    sql(
        db,
        "update gold.fct_trip_outcome set outcome = 'never_seen'"
        " where trip_id = 'bus-25-45'",
        "update gold.mart_route_reliability set trips_never_seen = 1"
        " where service_date = '2026-11-25' and mode = 'bus'",
    )
    assert failed(run(db)) == {("2026-11-25", "operators:rule", "bus")}


def test_the_mart_must_agree_with_the_outcomes(db: Path) -> None:
    sql(
        db,
        "update gold.mart_route_reliability set trips_covered = 50"
        " where service_date = '2026-11-26' and mode = 'ferry'",
    )
    assert failed(run(db)) == {("2026-11-26", "operators:mart", "ferry")}


def test_a_mode_with_no_covered_operator_fails(db: Path) -> None:
    sql(
        db,
        "update gold.fct_trip_outcome set operator_covered = false,"
        " outcome = 'not_judged'"
        " where service_date = '2026-11-26' and mode = 'ferry'",
        "update gold.mart_route_reliability set trips_covered = 0"
        " where service_date = '2026-11-26' and mode = 'ferry'",
    )
    res = run(db)
    assert ("2026-11-26", "operators:covered", "ferry") in failed(res)


def test_an_operator_that_drops_out_is_a_warning(db: Path) -> None:
    # Operator B runs 25 bus trips a day; on the 26th it is not in the
    # feed, so D-038 leaves its trips not_judged. The day stays green
    # but says so.
    first_25 = "cast(split_part(trip_id, '-', 3) as int) < 25"
    sql(
        db,
        f"update gold.fct_trip_outcome set agency_id = 'B'"
        f" where mode = 'bus' and {first_25}",
        f"update gold.fct_trip_outcome set operator_covered = false,"
        f" outcome = 'not_judged', seen_tu = false"
        f" where mode = 'bus' and service_date = '2026-11-26'"
        f" and {first_25}",
        "update gold.mart_route_reliability set trips_covered = 15"
        " where mode = 'bus' and service_date = '2026-11-26'",
    )
    res = run(db)
    day2 = res["days"][1]
    warns = [c for c in day2["checks"] if c["status"] == "warn"]
    assert [(c["check"], c["mode"], c["value"]) for c in warns] == [
        ("operators:dropped", "bus", 25)
    ]
    assert "operator B" in warns[0]["detail"]
    assert day2["status"] == "green"  # a warning does not fail the day


def test_trip_left_rows_must_exist_and_be_empty(db: Path) -> None:
    sql(
        db,
        "update staging.stg_rt_trip_state set stop_count = 2"
        " where trip_id = 'bus-25-3'",
    )
    assert failed(run(db)) == {("2026-11-25", "trip_left:rows", "bus")}
    sql(
        db,
        "delete from staging.stg_rt_trip_state"
        " where service_date = '2026-11-26' and mode = 'ferry'",
    )
    assert ("2026-11-26", "trip_left:rows", "ferry") in failed(run(db))


def test_trips_that_never_left_fail_the_share(db: Path) -> None:
    sql(
        db,
        "update gold.fct_trip_outcome set left_feed_at = null"
        " where service_date = '2026-11-25' and mode = 'ferry'"
        " and trip_id < 'ferry-25-2'",
    )
    res = run(db)
    # 12 of 40 trips seen to run never left: 70% < 90%.
    assert failed(res) == {("2026-11-25", "trip_left:share", "ferry")}


@pytest.mark.parametrize("entities_after", [50, 0])
def test_one_snapshot_ending_most_trips_fails(
    db: Path, entities_after: int
) -> None:
    # A bad file that ends every trip (what D-036 and D-049 prevent).
    t = datetime(2026, 11, 25, 3, 0, tzinfo=UTC)
    with duckdb.connect(str(db)) as con:
        con.execute(
            SNAP_INSERT
            + " ('bus_tripupdates', 'bus', 'trip_updates', ?, 200)",
            [t],
        )
        con.execute(
            SNAP_INSERT + " ('bus_tripupdates', 'bus', 'trip_updates', ?, ?)",
            [t + timedelta(seconds=30), entities_after],
        )
        for i in range(150):
            con.execute(
                "insert into staging.stg_rt_trip_state values"
                " ('bus', 'bus_tripupdates', ?, '2026-11-25',"
                " 'REMOVED', 0, ?)",
                [f"x{i}", t + timedelta(seconds=30)],
            )
    # An empty but readable snapshot is a bad ending too, for buses: only
    # Sydney Trains' nightly empty feed is let through (D-059).
    assert failed(run(db)) == {("2026-11-25", "trip_left:burst", "bus")}


def test_a_burst_split_across_two_service_days_still_fails(db: Path) -> None:
    # One snapshot ends all 120 trips, 60 of the 25th (after midnight)
    # and 60 of the 26th: each day's half is exactly 50%, not over it,
    # but the snapshot ended 100% (review 2026-11-29, #6).
    t = datetime(2026, 11, 25, 14, 30, tzinfo=UTC)
    with duckdb.connect(str(db)) as con:
        con.execute(
            SNAP_INSERT
            + " ('bus_tripupdates', 'bus', 'trip_updates', ?, 120)",
            [t],
        )
        con.execute(
            SNAP_INSERT + " ('bus_tripupdates', 'bus', 'trip_updates', ?, 0)",
            [t + timedelta(seconds=30)],
        )
        for i in range(120):
            con.execute(
                "insert into staging.stg_rt_trip_state values"
                " ('bus', 'bus_tripupdates', ?, ?, 'REMOVED', 0, ?)",
                [
                    f"x{i}",
                    "2026-11-25" if i < 60 else "2026-11-26",
                    t + timedelta(seconds=30),
                ],
            )
    assert {f for f in failed(run(db)) if f[1] == "trip_left:burst"} == {
        ("2026-11-25", "trip_left:burst", "bus"),
        ("2026-11-26", "trip_left:burst", "bus"),
    }


def test_an_empty_train_feed_only_warns(db: Path) -> None:
    # Sydney Trains empties for about 90 s at 1 am Sydney (D-059).
    t = datetime(2026, 11, 25, 14, 0, tzinfo=UTC)
    sql(
        db,
        "update gold.fct_trip_outcome set mode = 'train' where mode = 'ferry'",
        "update staging.stg_rt_trip_state set mode = 'train'"
        " where mode = 'ferry'",
        "update bronze.snapshot set mode = 'train' where mode = 'ferry'",
    )
    with duckdb.connect(str(db)) as con:
        remart(con)
        con.execute(
            SNAP_INSERT
            + " ('ferry_tripupdates', 'train', 'trip_updates', ?, 200)",
            [t],
        )
        con.execute(
            SNAP_INSERT
            + " ('ferry_tripupdates', 'train', 'trip_updates', ?, 0)",
            [t + timedelta(seconds=30)],
        )
        for i in range(150):
            con.execute(
                "insert into staging.stg_rt_trip_state values"
                " ('train', 'ferry_tripupdates', ?, '2026-11-25',"
                " 'REMOVED', 0, ?)",
                [f"x{i}", t + timedelta(seconds=30)],
            )
    res = run(db, modes=["train"])
    # the other quality tables still name the mode ferry; only the
    # trip-left checks matter here
    assert not {f for f in failed(res) if f[1].startswith("trip_left")}
    warns = [
        c["check"] for c in res["days"][0]["checks"] if c["status"] == "warn"
    ]
    assert "trip_left:empty" in warns


def test_since_and_until_limit_the_days(db: Path) -> None:
    res = run(db, since=D2)
    assert [d["service_date"] for d in res["days"]] == ["2026-11-26"]
    res = run(db, until=D1)
    assert [d["service_date"] for d in res["days"]] == ["2026-11-25"]


def test_cli_exit_code_and_json(tmp_path: Path) -> None:
    data = tmp_path / "data"
    (data / "gold").mkdir(parents=True)
    make_db(data / "gold" / "transit.duckdb")
    out = tmp_path / "gate.json"
    feeds = tmp_path / "no-feeds.toml"
    feeds.write_text(  # no trip-update feed: no extra modes required
        "[[feeds]]\nname = 'buses_vehiclepos'\n"
        "kind = 'vehicle_positions'\npath = '/b'\n"
    )
    args = [
        "--data-dir",
        str(data),
        "gate",
        "--json",
        str(out),
        "--feeds",
        str(feeds),
    ]
    assert main(args) == 1  # 2 of 7 days
    assert json.loads(out.read_text())["streak_days"] == 2
    assert main([*args, "--days", "2"]) == 0


def test_gate_report_follows_the_report_standard(db: Path) -> None:
    sql(
        db,
        "update gold.dq_trip_match set match_share = 0.9"
        " where service_date = '2026-11-25' and mode = 'ferry'",
    )
    res = json.loads(json.dumps(run(db), default=str))
    text = gate_report.build(res, "abc1234", "2026-12-09", "CI")
    rep = parse(text)  # enforces the report standard
    assert rep.meta["id"] == "R2-02"
    assert rep.meta["verdict"] == "Fail"
    assert rep.meta["status"] == "Draft"
    assert "| Wed 25 Nov | " in text and "| Fail |" in text
    assert "| `dq_trip_match.match_share` | Ferries | 95% | 90.00%" in text
    assert "1 of 7 green service days" in text

    passing = json.loads(json.dumps(run(db, days_needed=1), default=str))
    rep = parse(gate_report.build(passing, "abc1234", "2026-12-09", "CI"))
    assert rep.meta["verdict"] == "Pass"

    # A mode with no covered operator shows as Fail in section 3.4.
    sql(
        db,
        "update gold.fct_trip_outcome set operator_covered = false,"
        " outcome = 'not_judged' where mode = 'ferry'",
    )
    with duckdb.connect(str(db)) as con:
        remart(con)
    res = json.loads(json.dumps(run(db), default=str))
    text = gate_report.build(res, "abc1234", "2026-12-09", "CI")
    assert "| Ferries | 0 of 2 | 0 | 0 | 0 | Fail |" in text


def test_gate_on_a_real_dbt_build(gold_db: Path) -> None:  # noqa: F811
    # dbt-duckdb keeps a connection open in this process, so no
    # read_only connection here (see tests/test_gold.py).
    with duckdb.connect(str(gold_db)) as con:
        res = gate.run_gate(con, grace_minutes=20)
    days = {d["service_date"]: d for d in res["days"]}
    # Tuesday 17 Nov closes inside the capture (its after-midnight trip
    # T4); Wednesday's T4 runs on Thursday, outside it, so it is open.
    assert days["2026-11-18"]["status"] == "open"
    checks = {(c["check"], c["mode"]): c for c in days["2026-11-17"]["checks"]}
    assert checks[("build", None)]["status"] == "pass"
    assert checks[("modes", "bus")]["status"] == "pass"
    assert checks[("operators:rule", "bus")]["status"] == "pass"
    assert checks[("operators:mart", "bus")]["status"] == "pass"


def test_a_configured_mode_that_never_arrived_fails(db: Path) -> None:
    # No train row anywhere in the lakehouse: still expected (D-067).
    res = run(db, expected_modes=["train"])
    assert "train" in res["modes"]
    assert ("2026-11-25", "modes", "train") in failed(res)


def test_configured_modes_read_the_trip_update_feeds(tmp_path: Path) -> None:
    path = tmp_path / "feeds.toml"
    path.write_text(
        "[[feeds]]\nname = 'buses_tripupdates'\nkind = 'trip_updates'\n"
        "path = '/a'\n"
        "[[feeds]]\nname = 'buses_vehiclepos'\nkind = 'vehicle_positions'\n"
        "path = '/b'\n"
        "[[feeds]]\nname = 'ferries_tripupdates'\nkind = 'trip_updates'\n"
        "path = '/c'\nenabled = false\n"
    )
    assert gate.configured_modes(path) == ["bus"]
    assert gate.configured_modes(None) == []
    with pytest.raises(FileNotFoundError):
        gate.configured_modes(tmp_path / "missing.toml")


def test_dbt_share_sample_matches_the_gate() -> None:
    # The dbt bar skips small samples exactly where the gate warns
    # instead of judging, so a 4-arrival train day fails neither.
    import yaml

    from transit_lakehouse.gold.__main__ import PROJECT_DIR

    project = yaml.safe_load((PROJECT_DIR / "dbt_project.yml").read_text())
    assert project["vars"]["share_min_sample"] == gate.MIN_SAMPLE
    schema = yaml.safe_load(gate.QUALITY_SCHEMA.read_text())
    samples = {
        (m["name"], c["name"]): t["share_at_least"]["arguments"].get(
            "sample_column"
        )
        for m in schema["models"]
        for c in m["columns"]
        for t in c.get("tests") or []
        if isinstance(t, dict) and "share_at_least" in t
    }
    assert {k: v for k, v in samples.items() if v} == gate.SAMPLE_COLUMN
