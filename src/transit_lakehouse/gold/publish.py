"""The public extract the dashboard reads (Phase 3, D-045).

``python -m transit_lakehouse.gold publish`` writes one Parquet file
per dashboard table to ``DATA_DIR/gold/public/``. The dashboard
(``dashboard/``, Evidence) reads only these files, so:

- only what is listed here is ever public: no trip-level silver, no
  manifest, no capture internals beyond the quality results;
- the dashboard does not depend on the gold database's DuckDB storage
  version, which Evidence's bundled DuckDB may not read.

Each query is the whole definition of a public table; the dashboard
pages only filter and aggregate them.
"""

# The queries are fixed text in this module:
# ruff: noqa: S608

from __future__ import annotations

from datetime import date
from pathlib import Path

import duckdb

from transit_lakehouse.gold import brief

TABLES: dict[str, str] = {
    # One row per service day with judged trips, newest first.
    "service_days": """
        select
            service_date,
            day_type,
            sum(trips_scheduled) as trips_scheduled,
            sum(trips_judged) as trips_judged,
            sum(trips_ran) as trips_ran,
            sum(trips_missing) as trips_missing,
            sum(trips_vanished) as trips_vanished,
            sum(trips_cancelled) as trips_cancelled
        from gold.mart_route_honesty
        group by all
        having sum(trips_judged) > 0
        order by service_date desc
    """,
    # Route x service day, judged trips only (D-038).
    "route_honesty": """
        select * from gold.mart_route_honesty where trips_judged > 0
    """,
    # Ghost candidates: missing or vanished.
    "ghost_trips": """
        select
            service_date, trip_id, mode, region, route_id,
            route_short_name, agency_name, trip_headsign, ghost_kind,
            confidence,
            strftime(sched_start_local, '%H:%M') as sched_start,
            local_hour, day_type, stop_count, stops_done, share_done,
            route_trips_seen
        from gold.fct_ghost_trip
    """,
    # Route x service day x local hour (Phase 2 mart).
    "route_hour": """
        select
            service_date, mode, region, route_id, route_short_name,
            agency_name, local_hour, trips_scheduled, trips_judged,
            trips_ran, trips_never_seen, trips_partial, on_time_share,
            mean_delay_s, p90_delay_s, headways, bunched_share
        from gold.mart_route_reliability
        where trips_judged > 0 or headways > 0
    """,
    # Hot spots with enough gaps to judge (the map only).
    "bunching_hotspots": """
        select * from public_hotspot
        where headways >= 3 and stop_lat is not null
    """,
    # Every gap, for the by-hour chart: the map's filter would drop
    # quiet stop-hours and bias the share (D-051).
    "bunching_by_hour": """
        select
            mode, day_type, local_hour,
            sum(headways) as headways,
            sum(bunched) as bunched,
            sum(overtaken) as overtaken
        from public_hotspot
        group by all
    """,
    "bunching_events": """
        select
            service_date, mode, region, route_id, route_short_name,
            direction_id, lead_trip_id, follow_trip_id, stops_paired,
            stops_bunched, stops_overtaken, share_of_stops, min_gap_s,
            scheduled_gap_s,
            strftime(first_bunched_local, '%H:%M') as first_bunched,
            local_hour, day_type
        from gold.fct_bunching_event
    """,
    # The latest build's models and tests (the quality page).
    "quality": """
        select run_id, run_at, resource_type, node, status, failures,
            seconds
        from gold.dq_results
        where run_id = (select arg_max(run_id, run_at) from gold.dq_results)
    """,
    "trip_match": "select * from gold.dq_trip_match",
}


# The two bunching tables read ``public_hotspot``: the hot-spot mart
# as built, or, for a windowed publish, the same aggregate over the
# window's days only (the mart sums every day built, and I-21 makes a
# build start a day early). Keep it in step with
# models/staging/stg_headway_cell.sql, stg_headway_cell_median.sql and
# models/products/mart_bunching_hotspot.sql. The medians are the middle
# rows of a sort, not median(), which cannot spill to disk and ran out
# of the build's 300 MB on two live days (I-28, D-071, D-076).
WINDOWED_HOTSPOT = """
    with h as (
        select
            dense_rank() over (
                order by mode, region, route_id, direction_id, stop_id,
                    day_type, local_hour
            )::integer as cell,
            *
        from (
            select
                h.mode,
                h.region,
                h.route_id,
                h.route_short_name,
                h.direction_id,
                h.stop_id,
                h.service_date,
                h.bunched,
                h.overtaken,
                case when isodow(h.service_date) >= 6 then 'weekend'
                    else 'weekday' end as day_type,
                hour(timezone('Australia/Sydney', h.observed_arrival_utc))
                    as local_hour,
                d.version,
                (h.observed_headway_s / abs(h.scheduled_headway_s))::float
                    as gap_ratio,
                abs(h.scheduled_headway_s)::integer as scheduled_s,
                h.observed_headway_s::integer as observed_s
            from gold.fct_headway h
            join (
                select service_date, any_value(timetable_version) as version
                from gold.fct_trip_outcome
                group by 1
            ) d on d.service_date = h.service_date
            where h.scheduled_headway_s <> 0{window}
        )
    ),
    {medians},
    agg as (
        select
            cell,
            any_value(mode) as mode,
            any_value(region) as region,
            any_value(route_id) as route_id,
            any_value(route_short_name) as route_short_name,
            any_value(direction_id) as direction_id,
            any_value(stop_id) as stop_id,
            any_value(day_type) as day_type,
            any_value(local_hour) as local_hour,
            -- the stop as the newest timetable in the window had it, as
            -- mart_bunching_hotspot does for every day built
            arg_max(version, service_date) as version,
            count(distinct service_date) as service_days,
            max(service_date) as last_day,
            count(*) as headways,
            count(*) filter (bunched) as bunched,
            count(*) filter (overtaken) as overtaken,
            round(avg(bunched::int), 4) as bunched_share
        from h
        group by cell
    )
    select
        a.* exclude (cell, version),
        round(g.m, 3)::float as median_gap_ratio,
        round(s.m) as median_scheduled_s,
        round(o.m) as median_observed_s,
        t.stop_name,
        t.stop_lat,
        t.stop_lon
    from agg a
    left join gap_ratio_median g using (cell)
    left join scheduled_s_median s using (cell)
    left join observed_s_median o using (cell)
    left join silver.timetable_stop t
        on t.version = a.version and t.stop_id = a.stop_id
"""

# One median per cell, as stg_headway_cell_median takes it: the mean of
# the middle one or two values of a sort, which spills to disk.
MEDIAN = """
    {col}_median as (
        select cell, avg(v) as m
        from (
            select
                cell,
                {col} as v,
                row_number() over (partition by cell order by {col}) as rn,
                count(*) over (partition by cell) as n
            from h
            where {col} is not null
        )
        where rn in ((n + 1) // 2, (n + 2) // 2)
        group by cell
    )"""

# Tables with one row per service day or finer; ``date_from`` and
# ``date_to`` keep only those days. ``quality`` is the build's own test
# run and is published whole.
DATED = {
    "service_days",
    "route_honesty",
    "ghost_trips",
    "route_hour",
    "bunching_events",
    "trip_match",
}


def publish(
    con: duckdb.DuckDBPyConnection,
    out: Path,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict[str, int]:
    """Write every public table and the daily brief; rows per table.

    ``date_from`` and ``date_to`` (inclusive Sydney service days) drop
    the partly captured days at the edges of a build from the dated
    tables, so the site never reports a half-collected day.
    """
    out.mkdir(parents=True, exist_ok=True)
    window = _window(date_from, date_to)
    prepare(con, date_from, date_to)
    rows = {}
    for name, sql in TABLES.items():
        if name in DATED and window:
            sql = f"select * from ({sql}) where true{window}"
        path = out / f"{name}.parquet"
        tmp = path.with_suffix(".parquet.tmp")
        con.execute(f"copy ({sql}) to {_lit(tmp)} (format parquet)")
        tmp.replace(path)
        [(n,)] = con.execute(
            f"select count(*) from read_parquet({_lit(path)})"
        ).fetchall()
        rows[name] = n
    # the written summary of each day, from the files just written
    rows["briefs"] = brief.write(out)
    return rows


def prepare(
    con: duckdb.DuckDBPyConnection,
    date_from: date | None = None,
    date_to: date | None = None,
) -> None:
    """Create ``public_hotspot``, which the bunching tables read."""
    window = _window(date_from, date_to)
    if not window:
        # every day built: the mart itself, whose medians spill (D-076)
        hotspot = "select * from gold.mart_bunching_hotspot"
    else:
        hotspot = WINDOWED_HOTSPOT.format(
            window=window.replace("service_date", "h.service_date"),
            medians=",".join(
                MEDIAN.format(col=c)
                for c in ("gap_ratio", "scheduled_s", "observed_s")
            ),
        )
    con.execute(f"create or replace temp view public_hotspot as {hotspot}")


def _window(date_from: date | None, date_to: date | None) -> str:
    out = ""
    if date_from:
        out += f" and service_date >= date '{date_from.isoformat()}'"
    if date_to:
        out += f" and service_date <= date '{date_to.isoformat()}'"
    return out


def _lit(path: Path) -> str:
    return "'" + path.as_posix().replace("'", "''") + "'"
