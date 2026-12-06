"""The data dictionary covers every column and is current.

docs/14_data_dictionary.md is generated (transit_lakehouse.dictionary).
These tests fail when a column anywhere has no description, when the
YAML names a column that no longer exists or gives a gold column the
wrong type, and when the committed document is stale. Fix by editing
the YAML and running ``python -m transit_lakehouse.dictionary``.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import duckdb
import pytest

from tests.test_gold_products import build_products
from transit_lakehouse.collector.landing import PollRecord
from transit_lakehouse.dictionary import build as dictionary
from transit_lakehouse.gold.__main__ import gold_paths
from transit_lakehouse.gold.publish import publish


def test_every_column_has_a_description() -> None:
    assert dictionary.missing_descriptions(dictionary.all_tables()) == []


def test_source_yaml_lists_exactly_the_worker_columns() -> None:
    real = dictionary.iceberg_tables()
    # ops tables are written by the gold build itself, not the worker
    docs = {
        name: entry
        for name, entry in dictionary.source_docs().items()
        if not name.startswith("ops.")
    }
    assert set(docs) == set(real)
    for name, entry in docs.items():
        documented = [c["name"] for c in entry.get("columns") or []]
        assert documented == [c for c, _ in real[name][0]], name


def test_manifest_yaml_lists_exactly_the_poll_record() -> None:
    spec = dictionary._load(dictionary.COLUMNS_YML)["manifest"]
    assert [c["name"] for c in spec["columns"]] == [
        f.name for f in dataclasses.fields(PollRecord)
    ]


@pytest.fixture(scope="module")
def gold_db(tmp_path_factory) -> Path:
    data_dir = build_products(tmp_path_factory.mktemp("dict") / "data")
    return gold_paths(data_dir)["db"]


def _gold_docs() -> list[dictionary.TableDoc]:
    return [t for _, ts in dictionary.gold_tables() for t in ts]


def test_gold_yaml_matches_the_built_tables(gold_db: Path) -> None:
    # Not read_only: dbt-duckdb keeps its own connection open in this
    # process (tests/test_gold.py).
    with duckdb.connect(str(gold_db)) as con:
        rows = con.execute(
            "select table_name, column_name, data_type"
            " from information_schema.columns"
            " where table_schema = 'gold'"
            " order by table_name, ordinal_position"
        ).fetchall()
    built: dict[str, list[tuple[str, str]]] = {}
    for table, column, typ in rows:
        built.setdefault(f"gold.{table}", []).append((column, typ))
    documented = {
        t.name: [(c.name, c.type) for c in t.columns] for t in _gold_docs()
    }
    assert documented == built


def test_public_extract_matches_what_publish_writes(
    gold_db: Path, tmp_path: Path
) -> None:
    with duckdb.connect(str(gold_db)) as con:
        publish(con, tmp_path)
    for t in dictionary.public_tables(_gold_docs()):
        path = tmp_path / Path(t.name).name
        written = duckdb.sql(
            f"describe select * from read_parquet('{path.as_posix()}')"
        ).fetchall()
        assert [c[0] for c in written] == [c.name for c in t.columns]


def test_document_is_current() -> None:
    assert dictionary.DOC.read_text() == dictionary.render(), (
        "docs/14_data_dictionary.md is stale: run "
        "python -m transit_lakehouse.dictionary"
    )
