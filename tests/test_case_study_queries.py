"""The case-study queries in docs/queries run against a real gold build.

They are hand-run against the collector's gold database (read-only), so
a column renamed in gold would break them silently. This runs each one,
in order and in one session as their README says, on the bus day of
test_gold_per_day, whose buses run from S1 to S5.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from tests.test_gold_per_day import DAY, data_dir  # noqa: F401
from transit_lakehouse.gold.__main__ import build_days, gold_paths

QUERIES = Path(__file__).parents[1] / "docs" / "queries"

VARIABLES = (
    "set variable station_name = 'Stop';",
    f"set variable day = date '{DAY}';",
    "set variable mode = 'bus';",
    "set variable from_station_id = 'S1';",
    "set variable to_station_id = 'S5';",
    "set variable from_s = 0;",
    "set variable to_s = 30 * 3600;",
    f"set variable window_start = timestamptz '{DAY} 00:00:00+11';",
    f"set variable window_end = timestamptz '{DAY} 23:59:00+11';",
)


def test_every_query_runs(data_dir) -> None:  # noqa: F811
    build_days(data_dir, [DAY], {"outcome_grace_minutes": 20}, None)
    files = sorted(QUERIES.glob("*.sql"))
    assert [f.name[:2] for f in files] == ["00", "01", "02", "03", "04"]
    db = gold_paths(data_dir)["db"]
    # same configuration as the build's open connection (dbt-duckdb)
    with duckdb.connect(str(db)) as con:
        for v in VARIABLES:
            con.execute(v)
        for f in files:
            # drop comment lines first: they may hold a semicolon
            sql = "\n".join(
                line
                for line in f.read_text().splitlines()
                if not line.lstrip().startswith("--")
            )
            for statement in sql.split(";"):
                body = statement.strip()
                if body:
                    con.execute(body).fetchall()
        # the fixture's buses run S1 to S5: 01 finds them, and how each
        # one ended
        legs = con.execute(
            "select count(*), count(distinct result) from leg_rows"
        ).fetchone()
    assert legs[0] > 0
