"""Keep only the newest days of the large realtime silver tables (D-090).

Bus stop predictions alone add about 0.7 GB of silver a weekday, so the
collector's disk would fill around late December 2026. Gold is built one
service day at a time from that day's and the day before's silver
(D-060, I-21) and keeps its own history, so old silver days are read
only by a rebuild or a hand-check of an old day; the raw hour tars in
object storage (D-026) rebuild any day with ``worker replay``.

Whole ``obs_date`` partitions are dropped, never parts of files: the
files of each day older than the cutoff leave the table in one Iceberg
commit, and ``expire`` deletes them from disk once that snapshot is
older than ``EXPIRE_AFTER`` (D-032, D-063). Nothing is read but the
manifests, so memory stays flat however many days go. Watermarks are
table properties, so they are untouched.
"""

from __future__ import annotations

import logging
from datetime import UTC, date, datetime, timedelta

from pyiceberg.catalog import Catalog
from pyiceberg.expressions import LessThan
from pyiceberg.manifest import DataFile
from pyiceberg.table import Table

from transit_lakehouse.worker.tables import ensure_tables

log = logging.getLogger(__name__)

RETAIN_DAYS = 14
# The three tables that grow with every poll. The alert tables are small
# and a type-2 history read in full (gold/views.py UNPRUNED); bronze
# holds a row per file; the timetable tables are versioned, not dated.
RETAINED = (
    "silver.stop_prediction",
    "silver.trip_status",
    "silver.vehicle_position",
)
EPOCH = date(1970, 1, 1)


def cutoff_for(days: int, today: date | None = None) -> date:
    """The oldest ``obs_date`` kept: ``days`` UTC days up to today."""
    if days < 1:
        raise ValueError("keep at least one day")
    today = today or datetime.now(UTC).date()
    return today - timedelta(days=days - 1)


def _obs_date(table: Table, f: DataFile) -> date:
    names = [p.name for p in table.spec().fields]
    value = f.partition[names.index("obs_date")]
    return value if isinstance(value, date) else EPOCH + timedelta(value)


def old_files(table: Table, cutoff: date) -> list[DataFile]:
    """Data files whose ``obs_date`` partition is before ``cutoff``."""
    tasks = table.scan(
        row_filter=LessThan("obs_date", cutoff.isoformat())
    ).plan_files()
    return [t.file for t in tasks if _obs_date(table, t.file) < cutoff]


def retain(
    catalog: Catalog,
    days: int = RETAIN_DAYS,
    *,
    today: date | None = None,
    dry_run: bool = False,
) -> dict[str, tuple[int, int, int]]:
    """Drop the ``RETAINED`` tables' days older than the newest ``days``.

    Returns, per table, the days, files and rows dropped (or that would
    be, with ``dry_run``). A table with nothing to drop gets no commit.
    """
    cutoff = cutoff_for(days, today)
    tables = ensure_tables(catalog)
    out: dict[str, tuple[int, int, int]] = {}
    for name in RETAINED:
        table = tables[name]
        files = old_files(table, cutoff)
        dates = {_obs_date(table, f) for f in files}
        rows = sum(f.record_count for f in files)
        out[name] = (len(dates), len(files), rows)
        if not files or dry_run:
            continue
        with (
            table.transaction() as tx,
            tx.update_snapshot().overwrite() as ow,
        ):
            for f in files:
                ow.delete_data_file(f)
        log.info(
            "retain %s: dropped %d days before %s (%d files, %d rows)",
            name,
            len(dates),
            cutoff,
            len(files),
            rows,
        )
    return out


def summary(result: dict[str, tuple[int, int, int]]) -> str:
    return ", ".join(
        f"{name.removeprefix('silver.')} {d} days {f} files {r:,} rows"
        for name, (d, f, r) in result.items()
    )
