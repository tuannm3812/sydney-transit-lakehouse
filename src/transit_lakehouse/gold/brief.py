"""The daily brief: each service day written up in a few lines (D-091).

``publish`` calls :func:`write` after it writes the public extract, so
the brief is built from exactly the numbers the site shows. It writes
``briefs.parquet``: one row per service day and item, in four sections:

- ``summary``: the share of checked trips that ran, against the days
  before, and the mode that ran least;
- ``ghosts``: the routes with the most ghost trips;
- ``bunching``: the routes with the most bunches;
- ``quality``: data-quality flags, things a reader should check before
  quoting the day.

Every sentence comes from a fixed template in this module: no language
model and no paid call. Every day the extract holds gets a brief, so
the site keeps an archive of past days, and a rebuild of an old day
rewrites its brief with the corrected numbers (D-091).
"""

# The queries are fixed text in this module:
# ruff: noqa: S608

from __future__ import annotations

import statistics
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb

# Column name and DuckDB type of briefs.parquet, in order.
COLUMNS: list[tuple[str, str]] = [
    ("service_date", "DATE"),
    ("day_label", "VARCHAR"),
    ("section", "VARCHAR"),
    ("item", "INTEGER"),
    ("headline", "VARCHAR"),
    ("body", "VARCHAR"),
    ("link", "VARCHAR"),
]

MODE_NAMES = {
    "bus": "Bus",
    "train": "Trains",
    "metro": "Metro",
    "lightrail": "Light rail",
    "ferry": "Ferries",
    "nswtrains": "NSW TrainLink",
    "coach": "Coaches",
}

# How many routes each ranked section names.
TOP = 3
# A route needs this many checked trips and ghosts to be named, so one
# ghost on a route with two trips does not lead the day.
MIN_ROUTE_JUDGED = 10
MIN_ROUTE_GHOSTS = 2
# A mode needs this many checked trips to be called the worst mode.
MIN_MODE_JUDGED = 500
# ... and to run this far below the day's share, so a mode level with
# the rest is not singled out.
WORST_GAP = 0.005
# Quality flags. The 95% match target is the dbt test's (dq_trip_match).
MATCH_TARGET = 0.95
MIN_MATCH_TRIPS = 100
# Days before the brief's day that count as "usual" (same extract).
LOOKBACK = 7
# A mode's ghost share flags when it is this many times its median over
# the lookback and at least GHOST_SPIKE_FLOOR (the CCN artefact of
# 29 Nov to 7 Dec, D-085, looked like this).
GHOST_SPIKE = 3.0
GHOST_SPIKE_FLOOR = 0.02
# Fewer checked trips than this share of the usual day of the same
# type flags a day that may be partly captured.
LOW_VOLUME = 0.8
# A comparison needs at least this many earlier days.
MIN_HISTORY = 3
# A route that leads its list this many days running is said to.
MIN_STREAK = 3


@dataclass
class Item:
    service_date: date
    section: str
    item: int
    headline: str
    body: str
    link: str
    # the route an item names, to spot a route that leads day after day
    key: tuple | None = None


def write(out: Path) -> int:
    """Write ``out/briefs.parquet`` from the extract in ``out``.

    Returns the number of rows written.
    """
    items = build(out)
    path = out / "briefs.parquet"
    tmp = path.with_suffix(".parquet.tmp")
    cols = ", ".join(f"{name} {typ}" for name, typ in COLUMNS)
    with duckdb.connect() as con:
        con.execute(f"create table briefs ({cols})")
        rows = [
            (
                i.service_date,
                day_label(i.service_date),
                i.section,
                i.item,
                i.headline,
                i.body,
                i.link,
            )
            for i in items
        ]
        if rows:  # an empty extract gets an empty brief
            con.executemany(
                "insert into briefs values (?, ?, ?, ?, ?, ?, ?)", rows
            )
        con.execute(
            "copy (select * from briefs"
            " order by service_date desc, section, item)"
            f" to {_lit(tmp)} (format parquet)"
        )
    tmp.replace(path)
    return len(items)


def build(out: Path) -> list[Item]:
    """Every service day's brief items, newest day first."""
    with duckdb.connect() as con:
        for name in (
            "service_days",
            "route_honesty",
            "bunching_events",
            "trip_match",
        ):
            con.execute(
                f"create view {name} as select * from"
                f" read_parquet({_lit(out / f'{name}.parquet')})"
            )
        days = [
            r[0]
            for r in con.execute(
                "select service_date from service_days"
                " order by service_date desc"
            ).fetchall()
        ]
        items: list[Item] = []
        for day in days:
            items += summary(con, day)
            items += ghosts(con, day)
            items += bunching(con, day)
            items += quality(con, day)
    note_streaks(items)
    return items


def note_streaks(items: list[Item]) -> None:
    """Say when a ranked section's leader also led the days before.

    Counts back over consecutive service days in the extract; a gap in
    the days ends the streak.
    """
    leaders = {
        (i.section, i.service_date): i
        for i in items
        if i.item == 1 and i.key is not None
    }
    for (section, day), lead in leaders.items():
        n, start = 1, day
        while True:
            d = date.fromordinal(start.toordinal() - 1)
            before = leaders.get((section, d))
            if before is None or before.key != lead.key:
                break
            n, start = n + 1, d
        if n >= MIN_STREAK:
            since = day_label(start, year=False)
            lead.body += f" It has led this list every day since {since}."


# --- sections --------------------------------------------------------------


def summary(con: duckdb.DuckDBPyConnection, day: date) -> list[Item]:
    [(judged, ran, cancelled, missing, vanished)] = con.execute(
        "select trips_judged, trips_ran, trips_cancelled, trips_missing,"
        " trips_vanished from service_days where service_date = ?",
        [day],
    ).fetchall()
    share = ran / judged
    ghosts_n = missing + vanished
    body = (
        f"Of {num(judged)} trips checked on {day_label(day, year=False)},"
        f" {num(ran)} ran, {num(cancelled)} were cancelled and"
        f" {num(ghosts_n)} were flagged as ghosts ({num(missing)} never"
        f" seen, {num(vanished)} vanished part-way)."
    )
    before = con.execute(
        "select sum(trips_ran) / sum(trips_judged), count(*)"
        " from service_days"
        " where service_date < ? and service_date >= ? - ?::integer",
        [day, day, LOOKBACK],
    ).fetchone()
    if before and before[1] >= MIN_HISTORY:
        diff = round(100 * (share - before[0]), 1)
        if diff == 0:
            body += f" That matches the {before[1]} days before."
        else:
            word = "better" if diff > 0 else "worse"
            body += (
                f" That is {abs(diff):.1f} points {word} than the"
                f" {before[1]} days before ({pct(before[0])})."
            )
    worst = con.execute(
        "select mode, sum(trips_ran) / sum(trips_judged) as s"
        " from route_honesty where service_date = ?"
        " group by mode having sum(trips_judged) >= ?"
        " order by s, mode limit 1",
        [day, MIN_MODE_JUDGED],
    ).fetchone()
    if worst and worst[1] <= share - WORST_GAP:
        body += (
            f" {mode_name(worst[0])} ran least: {pct(worst[1])} of its"
            " checked trips ran."
        )
    return [
        Item(
            day,
            "summary",
            1,
            f"{pct(share)} of checked trips ran",
            body,
            "/",
        )
    ]


def ghosts(con: duckdb.DuckDBPyConnection, day: date) -> list[Item]:
    # One row per route_id: a short name such as 63CN is shared by
    # several operators' routes, so grouping by name would add their
    # ghosts together and name one operator for all of them.
    rows = con.execute(
        "select mode, coalesce(any_value(route_short_name), route_id),"
        " any_value(agency_name), sum(trips_judged),"
        " sum(trips_missing), sum(trips_vanished),"
        " sum(trips_missing + trips_vanished) as g, route_id"
        " from route_honesty where service_date = ?"
        " group by mode, route_id"
        " having sum(trips_judged) >= ? and g >= ?"
        " order by g desc, g / sum(trips_judged) desc, 1, 2, route_id"
        " limit ?",
        [day, MIN_ROUTE_JUDGED, MIN_ROUTE_GHOSTS, TOP],
    ).fetchall()
    shared = shared_names(con, "route_honesty", day)
    if not rows:
        return [
            Item(
                day,
                "ghosts",
                1,
                "No route stood out for ghost trips",
                f"No route with {MIN_ROUTE_JUDGED} or more checked trips"
                f" had {MIN_ROUTE_GHOSTS} or more ghosts.",
                "/ghosts",
            )
        ]
    out = []
    for n, row in enumerate(rows, 1):
        mode, route, agency, judged, missing, vanished, g, route_id = row
        parts = []
        if missing:
            parts.append(f"{num(missing)} never seen")
        if vanished:
            parts.append(f"{num(vanished)} vanished part-way")
        body = (
            f"{num(g)} of {num(judged)} checked trips ({pct(g / judged)})"
            f" were ghosts: {' and '.join(parts)}."
        )
        if agency:
            body += f" Operator: {agency}."
        op = agency if (mode, route) in shared else None
        out.append(
            Item(
                day,
                "ghosts",
                n,
                f"{route_label(mode, route, op)}: {plural(g, 'ghost trip')}",
                body,
                "/ghosts",
                (mode, route_id),
            )
        )
    return out


def bunching(con: duckdb.DuckDBPyConnection, day: date) -> list[Item]:
    # by route_id, as in ghosts(): short names are not unique
    rows = con.execute(
        "select mode, coalesce(any_value(route_short_name), route_id),"
        " count(*) as bunches, sum(stops_bunched),"
        " arg_max(stops_bunched, (stops_bunched, first_bunched)),"
        " arg_max(first_bunched, (stops_bunched, first_bunched)),"
        " route_id"
        " from bunching_events where service_date = ?"
        " group by mode, route_id"
        " order by bunches desc, sum(stops_bunched) desc, 1, 2, route_id"
        " limit ?",
        [day, TOP],
    ).fetchall()
    shared = shared_names(con, "route_honesty", day)
    operators = dict(
        con.execute(
            "select route_id, any_value(agency_name) from route_honesty"
            " where service_date = ? group by route_id",
            [day],
        ).fetchall()
    )
    if not rows:
        return [
            Item(
                day,
                "bunching",
                1,
                "No bunches recorded",
                "No two vehicles of a route ran together at 3 or more stops.",
                "/bunching",
            )
        ]
    out = []
    for n, row in enumerate(rows, 1):
        mode, route, bunches, stops, longest, at, route_id = row
        op = operators.get(route_id) if (mode, route) in shared else None
        body = (
            f"Two vehicles ran together {times(bunches)}, at"
            f" {num(stops)} stops in all. The longest bunch lasted"
            f" {num(longest)} stops"
        )
        body += f" from {clock(at)}." if at else "."
        out.append(
            Item(
                day,
                "bunching",
                n,
                f"{route_label(mode, route, op)}: {plural(bunches, 'bunch')}",
                body,
                "/bunching",
                (mode, route_id),
            )
        )
    return out


def quality(con: duckdb.DuckDBPyConnection, day: date) -> list[Item]:
    flags: list[tuple[str, str]] = []

    # Realtime trips that do not match the day's timetable.
    for mode, share, trips in con.execute(
        "select mode, match_share, realtime_trips from trip_match"
        " where service_date = ? and realtime_trips >= ?"
        " and match_share < ? order by match_share, mode",
        [day, MIN_MATCH_TRIPS, MATCH_TARGET],
    ).fetchall():
        flags.append(
            (
                f"{mode_name(mode)} trips did not match the timetable",
                f"Only {pct(share)} of {num(trips)} realtime"
                f" {mode_name(mode)} trips matched the day's timetable"
                f" (target {pct(MATCH_TARGET, 0)}). Its ghost and"
                " on-time figures are less certain than usual.",
            )
        )

    per_mode = con.execute(
        "select mode, service_date, sum(trips_judged),"
        " sum(trips_missing + trips_vanished) / sum(trips_judged)"
        " from route_honesty"
        " where service_date <= ? and service_date >= ? - ?::integer"
        " group by all",
        [day, day, LOOKBACK],
    ).fetchall()
    history: dict[str, dict[date, tuple[int, float]]] = {}
    for mode, d, judged, share in per_mode:
        history.setdefault(mode, {})[d] = (judged, share)
    for mode in sorted(history):
        days = history[mode]
        before = [v for d, v in days.items() if d < day]
        if len(before) < MIN_HISTORY:
            continue
        if day not in days:
            usual = statistics.median(j for j, _ in before)
            if usual >= MIN_MATCH_TRIPS:
                flags.append(
                    (
                        f"No {mode_name(mode)} trips were checked",
                        f"{mode_name(mode)} usually has about"
                        f" {num(round(usual))} checked trips a day, but"
                        " none on this day. Its feed or its timetable"
                        " may be missing.",
                    )
                )
            continue
        judged, share = days[day]
        usual = statistics.median(s for _, s in before)
        if (
            judged >= MIN_MODE_JUDGED
            and share >= GHOST_SPIKE_FLOOR
            and share >= GHOST_SPIKE * usual
        ):
            ratio = f"{share / usual:.1f} times" if usual else "far above"
            flags.append(
                (
                    f"{mode_name(mode)} ghosts jumped",
                    f"{pct(share)} of {mode_name(mode)} trips were"
                    f" ghosts, {ratio} its usual {pct(usual)}. A jump"
                    " this size is more often a feed problem than missing"
                    " services: check the trips before quoting them.",
                )
            )

    [(judged, day_type)] = con.execute(
        "select trips_judged, day_type from service_days"
        " where service_date = ?",
        [day],
    ).fetchall()
    same = [
        r[0]
        for r in con.execute(
            "select trips_judged from service_days"
            " where service_date < ? and service_date >= ? - ?::integer"
            " and day_type = ?",
            [day, day, LOOKBACK, day_type],
        ).fetchall()
    ]
    if len(same) >= 2:
        usual = statistics.median(same)
        if judged < LOW_VOLUME * usual:
            short = pct(1 - judged / usual, 0)
            flags.append(
                (
                    "Fewer trips checked than usual",
                    f"{num(judged)} trips were checked, {short} fewer"
                    f" than a usual {day_type} ({num(round(usual))})."
                    " Part of the day may not have been captured.",
                )
            )

    if not flags:
        return [
            Item(
                day,
                "quality",
                1,
                "No data-quality flags",
                "Every mode's realtime trips matched the timetable, and"
                " no mode looked out of line with the days before.",
                "/quality",
            )
        ]
    return [
        Item(day, "quality", n, head, body, "/quality")
        for n, (head, body) in enumerate(flags, 1)
    ]


# --- wording ---------------------------------------------------------------


def day_label(d: date, year: bool = True) -> str:
    out = f"{d:%A} {d.day} {d:%B}"
    return f"{out} {d.year}" if year else out


def mode_name(mode: str) -> str:
    return MODE_NAMES.get(mode, mode)


def shared_names(
    con: duckdb.DuckDBPyConnection, table: str, day: date
) -> set[tuple[str, str]]:
    """(mode, short name) pairs that more than one route_id uses on
    ``day``: their labels also name the operator."""
    return {
        (m, r)
        for m, r in con.execute(
            f"select mode, route_short_name from {table}"
            " where service_date = ? and route_short_name is not null"
            " group by all having count(distinct route_id) > 1",
            [day],
        ).fetchall()
    }


def route_label(mode: str, route: str, operator: str | None = None) -> str:
    """``Route 333 (Bus)``; with ``operator`` when the name is shared,
    ``Route 63CN (Bus, Transdev John Holland)``."""
    what = mode_name(mode) + (f", {operator}" if operator else "")
    if mode in ("bus", "coach"):
        return f"Route {route} ({what})"
    return f"{route} ({what})"


def num(n: float) -> str:
    return f"{int(n):,}"


def pct(share: float, places: int = 1) -> str:
    return f"{100 * share:.{places}f}%"


def plural(n: int, word: str) -> str:
    if n == 1:
        return f"1 {word}"
    tail = "es" if word.endswith(("ch", "sh", "s")) else "s"
    return f"{num(n)} {word}{tail}"


def times(n: int) -> str:
    return {1: "once", 2: "twice"}.get(n, f"{num(n)} times")


def clock(hhmm: str) -> str:
    """'07:42' -> '7:42 am', '13:05' -> '1:05 pm' (24:00+ wraps)."""
    h, m = (int(x) for x in hhmm.split(":"))
    h %= 24
    half = "am" if h < 12 else "pm"
    return f"{(h - 1) % 12 + 1}:{m:02d} {half}"


def _lit(path: Path) -> str:
    return "'" + path.as_posix().replace("'", "''") + "'"
