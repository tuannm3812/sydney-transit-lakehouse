"""The analyst's database: the public extract, loaded read-only.

The analyst queries only what the dashboard already publishes
(``gold.publish.TABLES``), so it can never show a row the site does not
(see D-045 for what is public). The Parquet files are copied into an
in-memory DuckDB, then the connection is locked down before any
model-written SQL runs:

- ``enable_external_access = false``: no file, URL, extension or
  attach, so ``read_csv('/etc/...')`` and ``copy ... to`` fail;
- ``lock_configuration = true``: the SQL cannot turn that back on;
- one statement, and only a ``SELECT`` (``WITH`` and set operations are
  ``SELECT`` statements to DuckDB);
- at most ``max_rows`` rows and ``MAX_RESULT_CHARS`` characters come
  back, and a query is interrupted after ``timeout_s``.

These limits fit a command-line tool its owner runs (D-089). They do
not bound memory: a query can still build huge values before the row
cap applies, and DuckDB's memory limit does not cover query results
(Codex review, 11 Dec 2026). A public endpoint would need each query in
a separate process with a hard memory limit.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb

from transit_lakehouse.gold.publish import DATED, TABLES

MAX_ROWS = 200
TIMEOUT_S = 20.0
MAX_RESULT_CHARS = 1_000_000


class QueryError(Exception):
    """The SQL was refused or failed; the message goes back to the model."""


@dataclass
class Result:
    columns: list[str]
    rows: list[tuple]
    truncated: bool = False

    def as_text(self, limit: int = 50) -> str:
        """A compact table for the model to read."""
        lines = [" | ".join(self.columns)]
        for row in self.rows[:limit]:
            lines.append(" | ".join(_fmt(v) for v in row))
        shown = min(limit, len(self.rows))
        if self.truncated:
            lines.append(
                f"(more than {len(self.rows)} rows, first {shown} shown;"
                " aggregate or add a LIMIT)"
            )
        elif len(self.rows) > shown:
            lines.append(f"({len(self.rows)} rows, first {shown} shown)")
        elif not self.rows:
            lines.append("(no rows)")
        return "\n".join(lines)


def _fmt(v: object) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


def connect(
    public_dir: Path,
    window: tuple[date, date] | None = None,
    memory_limit: str = "1GB",
) -> duckdb.DuckDBPyConnection:
    """Load every public table into memory and lock the connection.

    ``window`` keeps only those service days in the tables with one
    row per day or finer (``publish.DATED``), so an eval asked about a
    fixed week can run on a later extract. The other tables (bunching
    hot spots and by-hour, quality) stay as published.
    """
    missing = [n for n in TABLES if not (public_dir / f"{n}.parquet").exists()]
    if missing:
        raise FileNotFoundError(
            f"{public_dir} lacks {', '.join(missing)}.parquet; run "
            "`python -m transit_lakehouse.gold publish` or copy the "
            "public extract here"
        )
    con = duckdb.connect(":memory:")
    con.execute(f"set memory_limit = '{memory_limit}'")
    con.execute("set threads = 2")
    for name in TABLES:
        path = str(public_dir / f"{name}.parquet").replace("'", "''")
        where = ""
        if window and name in DATED:
            where = (
                f" where service_date between date '{window[0]}'"
                f" and date '{window[1]}'"
            )
        con.execute(
            f'create table "{name}" as select * '  # noqa: S608
            f"from read_parquet('{path}'){where}"
        )
    lock(con)
    return con


def describe(con: duckdb.DuckDBPyConnection) -> str:
    """One line on what is loaded, for the model and the reader."""
    lo, hi, n = con.execute(
        "select min(service_date), max(service_date), count(*)"
        " from service_days"
    ).fetchone()
    if not n:
        return "The loaded data has no service days."
    return (
        f"The loaded data covers {n} service days, {lo} to {hi}. Tables "
        "without a service_date column (bunching_hotspots, "
        "bunching_by_hour, quality) cover the whole published extract."
    )


def lock(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("set enable_external_access = false")
    con.execute("set lock_configuration = true")


def check_sql(sql: str) -> str:
    """Return the single SELECT statement in ``sql``, or raise."""
    text = sql.strip().rstrip(";").strip()
    if not text:
        raise QueryError("empty query")
    try:
        statements = duckdb.extract_statements(text)
    except duckdb.Error as e:
        raise QueryError(f"does not parse: {e}") from None
    if len(statements) != 1:
        raise QueryError("send exactly one statement")
    if statements[0].type != duckdb.StatementType.SELECT:
        raise QueryError(
            "only SELECT queries are allowed (WITH ... SELECT is fine)"
        )
    return text


def run(
    con: duckdb.DuckDBPyConnection,
    sql: str,
    max_rows: int = MAX_ROWS,
    timeout_s: float = TIMEOUT_S,
) -> Result:
    """Run one checked SELECT; raise QueryError with DuckDB's message."""
    text = check_sql(sql)
    cur = con.cursor()
    timer = threading.Timer(timeout_s, cur.interrupt)
    timer.start()
    try:
        cur.execute(text)
        columns = [d[0] for d in cur.description or []]
        rows = cur.fetchmany(max_rows + 1)
    except duckdb.InterruptException:
        raise QueryError(
            f"query took longer than {timeout_s:.0f} s and was stopped"
        ) from None
    except duckdb.Error as e:
        raise QueryError(str(e).strip()) from None
    finally:
        timer.cancel()
        cur.close()
    size = sum(len(_fmt(v)) for row in rows for v in row)
    if size > MAX_RESULT_CHARS:
        raise QueryError(
            f"result is over {MAX_RESULT_CHARS:,} characters; select "
            "fewer or shorter columns"
        )
    return Result(columns, rows[:max_rows], len(rows) > max_rows)
