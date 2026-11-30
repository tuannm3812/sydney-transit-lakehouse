"""Fetch-to-table latency of the live worker, per feed (Phase 1 gate).

For every raw file the worker builds, ``bronze.snapshot`` holds the
collector's fetch time (``fetched_at``) and the time the worker stamped
the batch it was committed in (``ingested_at``, taken just before that
batch's Iceberg commits). Their difference is how long a snapshot took
to reach the tables. The gate wants its p95 within 60 s on every
realtime feed (docs/9_phase1.md).

Rows the worker built from a backlog, such as the gate-day backfill
(D-056), have a large difference by design, so pass ``start`` at or
after the worker went live.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from pyiceberg.catalog import Catalog
from pyiceberg.expressions import And, GreaterThanOrEqual, LessThan

SLA_SECONDS = 60.0


@dataclass
class FeedLatency:
    feed: str
    files: int
    p50: float
    p95: float | None
    max: float | None
    unmeasured: int = 0  # files with no ingested_at

    @property
    def ok(self) -> bool:
        # A file with no stamp is no evidence of being on time (D-067).
        return (
            self.unmeasured == 0
            and self.p95 is not None
            and self.p95 <= SLA_SECONDS
        )


def latency(
    catalog: Catalog, start: datetime, end: datetime
) -> list[FeedLatency]:
    """p50, p95 and max seconds from fetch to commit, per feed, for files
    fetched in ``[start, end)``. DuckDB reads the Parquet files itself,
    under a small memory limit (I-19)."""
    import duckdb

    table = catalog.load_table("bronze.snapshot")
    row_filter = And(
        GreaterThanOrEqual("fetched_at", start.isoformat()),
        LessThan("fetched_at", end.isoformat()),
    )
    tasks = list(table.scan(row_filter=row_filter).plan_files())
    if not tasks:
        return []
    con = duckdb.connect()
    con.execute("SET memory_limit = '200MB'")
    con.execute("SET threads = 2")
    con.execute("SET TimeZone = 'UTC'")
    rows = con.execute(
        """
        WITH lag AS (
            SELECT feed,
                   epoch(ingested_at) - epoch(fetched_at) AS seconds
            FROM read_parquet(?, union_by_name = true)
            WHERE fetched_at >= ? AND fetched_at < ?
        )
        SELECT feed, count(*),
               quantile_cont(seconds, 0.5),
               quantile_cont(seconds, 0.95),
               max(seconds),
               count(*) - count(seconds)
        FROM lag GROUP BY feed ORDER BY feed
        """,
        [[t.file.file_path for t in tasks], start, end],
    ).fetchall()
    con.close()

    def num(x) -> float | None:
        return None if x is None else float(x)

    return [
        FeedLatency(feed, int(n), num(p50), num(p95), num(mx), int(nulls))
        for feed, n, p50, p95, mx, nulls in rows
    ]


def table_text(rows: list[FeedLatency]) -> str:
    """A Markdown table for the gate report."""
    lines = [
        "| Feed | Files | p50 | p95 | Max | Within 60 s |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append(
            f"| `{r.feed}` | {r.files:,} | {_s(r.p50)} | {_s(r.p95)} "
            f"| {_s(r.max)} | {'Yes' if r.ok else 'No'} |"
        )
    return "\n".join(lines)


def _s(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f} s"
