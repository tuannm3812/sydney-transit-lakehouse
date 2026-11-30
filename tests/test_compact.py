"""Compaction merges an hour's small files without changing rows."""

from datetime import timedelta
from pathlib import Path

from tests.test_worker import (
    T0,
    TU_FEED,
    VP_FEED,
    land,
    rows,
    tu_bytes,
    vp_bytes,
)
from transit_lakehouse.worker.compact import compact
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog, watermarks


def _files(catalog, name: str) -> int:
    return len(list(catalog.load_table(name).scan().plan_files()))


def _build(data_dir: Path):
    ts = int(T0.timestamp())
    land(
        data_dir,
        TU_FEED.name,
        [
            tu_bytes(ts + 30 * i, {"A": [0, 10 * i, 20 * i], "B": [i, i]})
            for i in range(6)
        ],
    )
    land(
        data_dir,
        VP_FEED.name,
        [vp_bytes(ts + 15 * i, {"v1": (ts + 15 * i, 5.0)}) for i in range(6)],
    )
    catalog = open_catalog(data_dir, env={})
    for _ in range(6):  # one commit, so one small file, per snapshot
        run_once(data_dir, catalog, [TU_FEED, VP_FEED], max_files=1)
    return catalog


def test_compaction_merges_closed_hours_only(tmp_path: Path) -> None:
    catalog = _build(tmp_path / "data")
    names = ("silver.stop_prediction", "silver.vehicle_position")
    before = {n: rows(catalog, n) for n in names}
    marks = {n: watermarks(catalog.load_table(n)) for n in names}
    assert _files(catalog, "silver.stop_prediction") >= 4

    # The hour is still open: nothing moves.
    open_hour = compact(catalog, now=T0 + timedelta(minutes=30))
    assert open_hour.groups == 0

    stats = compact(catalog, now=T0 + timedelta(hours=2))
    assert stats.groups >= 2 and stats.files_out == stats.groups
    for n in names:
        assert _files(catalog, n) == 1
        assert rows(catalog, n) == before[n]
        assert watermarks(catalog.load_table(n)) == marks[n]

    # A merged hour is not merged again.
    assert compact(catalog, now=T0 + timedelta(hours=2)).groups == 0


def test_compacted_file_is_sorted_by_the_table_key(tmp_path: Path) -> None:
    catalog = _build(tmp_path / "data")
    compact(catalog, now=T0 + timedelta(hours=2))
    data = catalog.load_table("silver.stop_prediction").scan().to_arrow()
    keys = list(
        zip(
            data["trip_id"].to_pylist(),
            data["stop_sequence"].to_pylist(),
            data["fetched_at"].to_pylist(),
            strict=True,
        )
    )
    assert keys == sorted(keys)


def test_expire_deletes_files_only_old_snapshots_used(tmp_path: Path) -> None:
    from transit_lakehouse.worker.runner import expire

    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    folder = data_dir / "lakehouse" / "warehouse" / "silver"
    pattern = "stop_prediction/data/**/*.parquet"
    small = len(list(folder.glob(pattern)))
    expected = rows(catalog, "silver.stop_prediction")
    compact(catalog, now=T0 + timedelta(hours=2))
    assert len(list(folder.glob(pattern))) == small + 1  # old kept for now
    expire(catalog, timedelta(seconds=0))
    assert len(list(folder.glob(pattern))) == 1
    assert rows(catalog, "silver.stop_prediction") == expected


def test_expire_deletes_old_metadata(tmp_path: Path) -> None:
    from transit_lakehouse.worker.runner import expire

    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    compact(catalog, now=T0 + timedelta(hours=2))
    expire(catalog, timedelta(seconds=0))
    meta = data_dir / "lakehouse" / "warehouse" / "silver"
    meta = meta / "stop_prediction" / "metadata"
    table = catalog.load_table("silver.stop_prediction")
    assert len(table.snapshots()) == 1
    snap = table.current_snapshot()
    live = {Path(snap.manifest_list).name} | {
        Path(m.manifest_path).name for m in snap.manifests(table.io)
    }
    avro = {p.name for p in meta.glob("*.avro")}
    assert avro == live  # only the current snapshot's manifests remain
    jsons = {p.name for p in meta.glob("*.metadata.json")}
    logged = {Path(e.metadata_file).name for e in table.metadata.metadata_log}
    assert jsons == logged | {Path(table.metadata_location).name}
    assert len(jsons) <= 21
    # A rerun, a fresh start, has nothing to expire: no new files at all.
    catalog = open_catalog(data_dir, env={})
    assert sum(expire(catalog, timedelta(seconds=0)).values()) == 0
    assert {p.name for p in meta.glob("*.metadata.json")} == jsons


def test_expire_without_sweep_deletes_what_old_snapshots_used(
    tmp_path: Path,
) -> None:
    # D-063: expire reads only the expired snapshots and the oldest kept
    # one, yet leaves exactly the live files, as the full sweep would.
    from transit_lakehouse.worker.runner import expire

    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    expected = rows(catalog, "silver.stop_prediction")
    compact(catalog, now=T0 + timedelta(hours=2))
    expire(catalog, timedelta(seconds=0), sweep=False)
    base = data_dir / "lakehouse" / "warehouse" / "silver" / "stop_prediction"
    table = catalog.load_table("silver.stop_prediction")
    snap = table.current_snapshot()
    live = {Path(snap.manifest_list).name} | {
        Path(m.manifest_path).name for m in snap.manifests(table.io)
    }
    assert {p.name for p in (base / "metadata").glob("*.avro")} == live
    data = {Path(t.file.file_path).name for t in table.scan().plan_files()}
    on_disk = {p.name for p in (base / "data").glob("**/*.parquet")}
    assert on_disk == data
    assert rows(catalog, "silver.stop_prediction") == expected
    # Run twice: files an earlier run already deleted are not an error.
    expire(catalog, timedelta(seconds=0), sweep=False)


def test_old_tables_get_metadata_cleanup(tmp_path: Path) -> None:
    from transit_lakehouse.worker.tables import (
        METADATA_PROPERTIES,
        ensure_tables,
    )

    catalog = open_catalog(tmp_path / "data", env={})
    table = ensure_tables(catalog)["silver.trip_status"]
    with table.transaction() as tx:  # as a table made before D-032
        tx.remove_properties(*METADATA_PROPERTIES)
    table = ensure_tables(catalog)["silver.trip_status"]
    for key, value in METADATA_PROPERTIES.items():
        assert table.properties[key] == value


def test_compaction_duckdb_fits_the_replay_cap(tmp_path, monkeypatch):
    # D-061: 100 MB and one thread kept a 3.1M-row bus hour inside a
    # 650 MiB replay; the env var still overrides the limit.
    from transit_lakehouse.worker.compact import _connect, release_memory

    release_memory()  # no-op off glibc, never raises
    con = _connect(tmp_path)
    limit = con.execute("SELECT current_setting('memory_limit')").fetchone()
    threads = con.execute("SELECT current_setting('threads')").fetchone()
    assert limit[0] in ("95.3 MiB", "100.0 MB") and threads[0] == 1
    monkeypatch.setenv("WORKER_COMPACT_MEMORY", "50MB")
    con = _connect(tmp_path)
    limit = con.execute("SELECT current_setting('memory_limit')").fetchone()
    assert limit[0] != "95.3 MiB"


def test_large_hour_is_merged_in_row_capped_parts(
    tmp_path: Path, monkeypatch
) -> None:
    # I-26: a weekday peak hour is written as several merged files of at
    # most MAX_ROWS_PER_FILE rows, and merged files are not merged again.
    import transit_lakehouse.worker.compact as cp

    catalog = _build(tmp_path / "data")
    name = "silver.stop_prediction"
    before = rows(catalog, name)
    sizes = [
        t.file.record_count
        for t in catalog.load_table(name).scan().plan_files()
    ]
    monkeypatch.setattr(cp, "MAX_ROWS_PER_FILE", max(sizes))
    stats = compact(catalog, now=T0 + timedelta(hours=2))
    assert stats.files_out > stats.groups  # some group was split
    assert rows(catalog, name) == before
    assert compact(catalog, now=T0 + timedelta(hours=2)).groups == 0


def test_parts_keep_order_and_cap_rows() -> None:
    from types import SimpleNamespace

    from transit_lakehouse.worker.compact import parts

    files = [SimpleNamespace(record_count=n) for n in (5, 4, 3, 9, 1)]
    out = parts(files, max_rows=9)
    got = [[f.record_count for f in p] for p in out]
    assert got == [[5, 4], [3], [9], [1]]


def test_failed_part_leaves_no_orphan_files(
    tmp_path: Path, monkeypatch
) -> None:
    # If a later part fails, the parts already written are removed: no
    # snapshot points at them, so expiry would never delete them.
    import pytest

    import transit_lakehouse.worker.compact as cp

    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    name = "silver.stop_prediction"
    sizes = [
        t.file.record_count
        for t in catalog.load_table(name).scan().plan_files()
    ]
    monkeypatch.setattr(cp, "MAX_ROWS_PER_FILE", max(sizes))
    real, calls = cp._rewrite, []

    def flaky(con, table_name, table, part):
        calls.append(1)
        if len(calls) == 2:
            raise OSError("Out of Memory Error")
        return real(con, table_name, table, part)

    monkeypatch.setattr(cp, "_rewrite", flaky)
    with pytest.raises(OSError):
        compact(catalog, now=T0 + timedelta(hours=2))
    folder = data_dir / "lakehouse" / "warehouse" / "silver"
    assert not list(folder.glob("**/compact-*.parquet"))


def test_a_spent_budget_still_merges_one_group(tmp_path: Path) -> None:
    # Planning can take longer than the budget; each pass must still
    # merge a group, or compaction never finishes and expiry never runs
    # (review 2026-11-29, PR #6).
    catalog = _build(tmp_path / "data")
    later = T0 + timedelta(hours=2)
    first = compact(catalog, now=later, budget_s=0)
    assert first.groups == 1 and not first.done
    passes = 1
    while not compact(catalog, now=later, budget_s=0).done:
        passes += 1
        assert passes < 20
    assert _files(catalog, "silver.stop_prediction") == 1
