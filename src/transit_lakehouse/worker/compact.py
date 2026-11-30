"""Compact the realtime tables' small files, one closed hour at a time.

The worker commits about once a minute (D-027), so each table gains a
small Parquet file per partition per run: about 1,440 a day. Readers
open every file, so this module merges them: for each table, partition
(``obs_date``, ``mode``) and UTC hour of ``fetched_at`` that is closed,
the files that lie wholly inside that hour are rewritten as one file,
sorted by the table's sort key, and swapped in with a single Iceberg
overwrite commit. Rows, row order within a sort key and the watermark
properties are unchanged, so a replay and ``verify`` still match.

Memory stays flat: DuckDB reads the files and sorts with the worker's
memory limit, spilling to disk, and the result is streamed to Parquet
in batches. Old files leave the table at once and leave the disk when
``expire`` removes the snapshots that still point at them.
"""

from __future__ import annotations

import logging
import os
import tempfile
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.catalog import Catalog
from pyiceberg.conversions import from_bytes
from pyiceberg.io.pyarrow import parquet_file_to_data_file
from pyiceberg.manifest import DataFile
from pyiceberg.table import Table
from pyiceberg.types import TimestamptzType

from transit_lakehouse.worker.tables import SORT_KEYS, TABLES, ensure_tables

log = logging.getLogger(__name__)

MIN_FILES = 4  # fewer files in an hour are left alone
# One output file per this many rows at most, so DuckDB sorts a bounded
# amount whatever the hour's size: a weekday 7 am bus hour of 5.7M stop
# predictions failed at 100 MB in one piece and passes in parts of 2M
# (I-26). Merged files start with this prefix and are not merged again.
MAX_ROWS_PER_FILE = 2_000_000
PREFIX = "compact-"
# Measured on a real 3.1M-row bus stop_prediction hour (R1-02): DuckDB
# at 200 MB and 2 threads added 359 MB to the process, at 100 MB, one
# thread and 20,000-row batches 196 MB, for 7 s instead of 4 s a group.
BATCH_ROWS = 20_000
MEMORY_LIMIT = "100MB"


@dataclass
class CompactStats:
    groups: int = 0
    done: bool = True  # False: stopped at max_groups or budget_s
    files_in: int = 0
    files_out: int = 0
    rows: int = 0
    by_table: dict[str, int] = field(default_factory=dict)

    def summary(self) -> str:
        return (
            f"{self.files_in:,} files into {self.files_out:,} "
            f"({self.groups} table-hours, {self.rows:,} rows)"
        )


def _hour_of(micros: int) -> datetime:
    t = datetime.fromtimestamp(micros / 1e6, tz=UTC)
    return t.replace(minute=0, second=0, microsecond=0)


def plan(
    table: Table, before: datetime, min_files: int = MIN_FILES
) -> list[list[DataFile]]:
    """Groups of files to merge: same partition, same closed UTC hour."""
    field_id = table.schema().find_field("fetched_at").field_id
    groups: dict[tuple, list[DataFile]] = defaultdict(list)
    for task in table.scan().plan_files():
        f = task.file
        lo, hi = f.lower_bounds or {}, f.upper_bounds or {}
        if field_id not in lo or field_id not in hi:
            continue
        if f.file_path.rsplit("/", 1)[-1].startswith(PREFIX):
            continue  # already merged
        start = _hour_of(from_bytes(TimestamptzType(), lo[field_id]))
        if _hour_of(from_bytes(TimestamptzType(), hi[field_id])) != start:
            continue  # spans hours: already a merged or odd file
        if start + timedelta(hours=1) > before:
            continue  # hour still open: more files may arrive
        groups[(tuple(f.partition), start)].append(f)
    return [
        sorted(files, key=lambda f: f.file_path)
        for _, files in sorted(groups.items(), key=lambda kv: str(kv[0]))
        if len(files) >= min_files
    ]


def release_memory() -> None:
    """Hand freed heap back to the OS (glibc only; a no-op elsewhere).

    Arrow's system allocator frees into glibc's heap, which keeps it, so
    after a run a replay process holds ~90 MB it no longer uses. Trimming
    before each group lets compaction reuse it instead of adding to it.
    """
    try:
        import ctypes

        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except (OSError, AttributeError):
        pass


def _connect(spill: Path):
    import duckdb

    con = duckdb.connect()
    limit = os.environ.get("WORKER_COMPACT_MEMORY", MEMORY_LIMIT)
    con.execute(f"SET memory_limit = '{limit}'")
    con.execute(f"SET temp_directory = '{spill}'")
    con.execute("SET threads = 1")
    con.execute("SET enable_progress_bar = false")
    return con


def _discard(table: Table, path: str) -> None:
    try:
        table.io.delete(path)
    except OSError:
        log.warning("could not remove unused part %s", path)


def parts(
    files: list[DataFile], max_rows: int = MAX_ROWS_PER_FILE
) -> list[list[DataFile]]:
    """Split one group into runs of files of at most ``max_rows`` rows
    (a single larger file stays whole)."""
    out: list[list[DataFile]] = []
    rows = 0
    for f in files:
        if out and rows + f.record_count <= max_rows:
            out[-1].append(f)
            rows += f.record_count
        else:
            out.append([f])
            rows = f.record_count
    return out


def _rewrite(con, name: str, table: Table, files: list[DataFile]) -> DataFile:
    """Write one sorted file from ``files``; return its DataFile."""
    schema = pq.read_schema(files[0].file_path)  # keeps Iceberg field ids
    keys = ", ".join(f'"{k}"' for k in SORT_KEYS[name])
    folder = files[0].file_path.rsplit("/", 1)[0]
    out_path = f"{folder}/{PREFIX}{uuid.uuid4().hex}.parquet"
    cur = con.cursor()
    rel = cur.read_parquet([f.file_path for f in files]).order(keys)
    # DuckDB 2.x renamed the relation's fetch_arrow_reader.
    reader = (
        rel.to_arrow_reader(BATCH_ROWS)
        if hasattr(rel, "to_arrow_reader")
        else rel.fetch_arrow_reader(BATCH_ROWS)
    )
    output = table.io.new_output(out_path)
    with (
        output.create() as stream,
        pq.ParquetWriter(stream, schema, compression="zstd") as writer,
    ):
        for batch in reader:
            writer.write_table(
                pa.Table.from_batches([batch])
                .select(schema.names)
                .cast(schema)
            )
    cur.close()
    return parquet_file_to_data_file(table.io, table.metadata, out_path)


def compact(
    catalog: Catalog,
    now: datetime | None = None,
    min_files: int = MIN_FILES,
    max_groups: int | None = None,
    budget_s: float | None = None,
) -> CompactStats:
    """Merge small files in every closed hour of the realtime tables.

    With ``budget_s``, no new group starts after that many seconds, so
    ``run --loop`` can spread an hour's compaction over several passes
    and new data keeps landing in between (D-063). The first group
    always runs, so every pass makes progress. ``done`` says whether
    every group was merged."""
    now = now or datetime.now(UTC)
    deadline = None if budget_s is None else time.monotonic() + budget_s
    before = now.replace(minute=0, second=0, microsecond=0)
    stats = CompactStats()
    tables = ensure_tables(catalog)
    with tempfile.TemporaryDirectory(prefix="compact-") as tmp:
        con = _connect(Path(tmp))
        try:
            for name in TABLES:
                table = tables[name]
                for files in plan(table, before, min_files):
                    n = stats.groups
                    full = max_groups is not None and n >= max_groups
                    # One group always runs: when planning alone used
                    # the budget, every pass stopped before its first
                    # group, compaction never finished and expiry never
                    # ran (review 2026-11-29, PR #6).
                    late = (
                        deadline is not None
                        and n > 0
                        and time.monotonic() > deadline
                    )
                    if full or late:
                        stats.done = False
                        return stats
                    new = []
                    try:
                        for part in parts(files, MAX_ROWS_PER_FILE):
                            release_memory()
                            new.append(_rewrite(con, name, table, part))
                        rows = sum(f.record_count for f in new)
                        if rows != sum(f.record_count for f in files):
                            raise RuntimeError(f"{name}: row count changed")
                        with (
                            table.transaction() as tx,
                            tx.update_snapshot().overwrite() as ow,
                        ):
                            for old in files:
                                ow.delete_data_file(old)
                            for f in new:
                                ow.append_data_file(f)
                    except BaseException:
                        # No snapshot points at the parts already written,
                        # so expiry would never find them: remove them.
                        for f in new:
                            _discard(table, f.file_path)
                        raise
                    stats.groups += 1
                    stats.files_in += len(files)
                    stats.files_out += len(new)
                    stats.rows += rows
                    stats.by_table[name] = stats.by_table.get(name, 0) + len(
                        files
                    )
                    log.info(
                        "%s: %d files -> %d (%d rows)",
                        name,
                        len(files),
                        len(new),
                        rows,
                    )
        finally:
            con.close()
    return stats
