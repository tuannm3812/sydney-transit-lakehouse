"""Generate docs/14_data_dictionary.md from the code and the dbt YAML.

Nothing in the dictionary is typed by hand twice:

- bronze and silver column names, order, types and partitions come
  from the Iceberg tables the worker itself creates (built here in a
  throwaway catalog), and sort keys from ``worker.tables.SORT_KEYS``;
- the manifest fields come from ``collector.landing.PollRecord``;
- descriptions, units, null rules and source fields come from the dbt
  YAML (``gold/dbt/models``) and ``dictionary/columns.yml``;
- gold types come from the dbt YAML ``data_type``, which
  ``tests/test_dictionary.py`` checks against a real build;
- public extract columns come from running ``gold.publish.TABLES``
  against empty gold tables.

``tests/test_dictionary.py`` fails when a column has no description or
the committed document differs from what this module renders.
"""

from __future__ import annotations

import dataclasses
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
DBT_MODELS = PACKAGE.parent / "gold" / "dbt" / "models"
COLUMNS_YML = PACKAGE / "columns.yml"
NOTES_MD = PACKAGE / "notes.md"
DOC = ROOT / "docs" / "14_data_dictionary.md"

# Gold model folders, in the order the document shows them.
GOLD_GROUPS = (
    ("marts", "Gold marts"),
    ("products", "Gold products"),
    ("quality", "Gold quality"),
)
TIMETABLE_PREFIX = "silver.timetable_"


@dataclass
class Column:
    name: str
    type: str
    description: str = ""
    unit: str = ""
    nulls: str = ""
    source: str = ""


@dataclass
class TableDoc:
    name: str
    description: str
    columns: list[Column] = field(default_factory=list)
    partition: tuple[str, ...] = ()
    sort: tuple[str, ...] = ()
    refresh: str = ""


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text()) or {}


def _meta(entry: dict) -> dict:
    return (entry.get("config") or {}).get("meta") or {}


def _clean(text: str | None) -> str:
    return " ".join((text or "").split())


# --- bronze and silver ----------------------------------------------------


def source_docs() -> dict[str, dict]:
    """``schema.table`` → its dbt source entry (description, columns)."""
    out = {}
    for src in _load(DBT_MODELS / "sources.yml")["sources"]:
        for table in src["tables"]:
            out[f"{src['schema']}.{table['name']}"] = table
    return out


def iceberg_tables() -> dict[str, tuple[list[tuple[str, str]], tuple]]:
    """Every worker table: name → ([(column, type)], partition columns).

    Built in a throwaway catalog with the worker's own code, so the
    dictionary shows exactly the schemas the live tables were made with.
    """
    from transit_lakehouse.worker.tables import ensure_tables, open_catalog
    from transit_lakehouse.worker.timetable import ensure_timetable_tables

    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        catalog = open_catalog(Path(tmp), env={})
        tables = {**ensure_tables(catalog), **ensure_timetable_tables(catalog)}
        for name, table in tables.items():
            schema = table.schema()
            cols = [(f.name, str(f.field_type)) for f in schema.fields]
            parts = tuple(
                schema.find_field(p.source_id).name
                for p in table.spec().fields
            )
            out[name] = (cols, parts)
    return out


def layer_tables() -> list[TableDoc]:
    from transit_lakehouse.worker.tables import SORT_KEYS

    docs = source_docs()
    out = []
    for name, (cols, parts) in iceberg_tables().items():
        entry = docs.get(name, {})
        described = {c["name"]: c for c in entry.get("columns") or []}
        columns = []
        for col, typ in cols:
            c = described.get(col, {})
            meta = _meta(c)
            columns.append(
                Column(
                    col,
                    typ,
                    _clean(c.get("description")),
                    meta.get("unit", ""),
                    meta.get("nulls", ""),
                    meta.get("source", ""),
                )
            )
        out.append(
            TableDoc(
                name,
                _clean(entry.get("description")),
                columns,
                parts,
                SORT_KEYS.get(name, ()),
            )
        )
    return out


# --- manifest -------------------------------------------------------------


def _json_type(annotation: str) -> str:
    base = annotation.replace(" | None", "").strip()
    return {
        "str": "string",
        "int": "integer",
        "float": "number",
        "dict[str, str]": "object",
    }.get(base, base)


def manifest_table() -> TableDoc:
    from transit_lakehouse.collector.landing import PollRecord

    spec = _load(COLUMNS_YML)["manifest"]
    described = {c["name"]: c for c in spec["columns"]}
    columns = []
    for f in dataclasses.fields(PollRecord):
        c = described.get(f.name, {})
        columns.append(
            Column(
                f.name,
                # annotations are strings (postponed evaluation)
                _json_type(str(f.type)),
                _clean(c.get("description")),
                c.get("unit", ""),
                c.get("nulls", ""),
            )
        )
    return TableDoc("manifest", _clean(spec["description"]), columns)


# --- gold -----------------------------------------------------------------


def _refresh(model: str, folder: str) -> str:
    sql = (DBT_MODELS / folder / f"{model}.sql").read_text()
    if "per_day('obs_date'" in sql:
        return "replaced per poll date (D-060)"
    if "per_day()" in sql:
        return "replaced per service day (D-060)"
    return "rebuilt in full each build"


def gold_tables() -> list[tuple[str, list[TableDoc]]]:
    groups = []
    for folder, title in GOLD_GROUPS:
        tables = []
        for model in _load(DBT_MODELS / folder / "schema.yml")["models"]:
            columns = [
                Column(
                    c["name"],
                    c.get("data_type", ""),
                    _clean(c.get("description")),
                    _meta(c).get("unit", ""),
                )
                for c in model.get("columns") or []
            ]
            tables.append(
                TableDoc(
                    f"gold.{model['name']}",
                    _clean(model.get("description")),
                    columns,
                    refresh=_refresh(model["name"], folder),
                )
            )
        groups.append((title, tables))
    extra = _load(COLUMNS_YML)["gold_tables"]
    for name, spec in extra.items():
        groups[-1][1].append(
            TableDoc(
                f"gold.{name}",
                _clean(spec["description"]),
                [
                    Column(
                        c["name"],
                        c["data_type"],
                        _clean(c["description"]),
                        c.get("unit", ""),
                    )
                    for c in spec["columns"]
                ],
                refresh="appended every build",
            )
        )
    return groups


def public_tables(gold: list[TableDoc]) -> list[TableDoc]:
    """The public extract, typed by running its queries on empty gold."""
    import duckdb

    from transit_lakehouse.gold.publish import TABLES, prepare

    by_name = {t.name.removeprefix("gold."): t for t in gold}
    spec = _load(COLUMNS_YML)["public"]
    con = duckdb.connect()
    con.execute("create schema gold")
    for name, table in by_name.items():
        cols = ", ".join(f'"{c.name}" {c.type}' for c in table.columns)
        con.execute(f"create table gold.{name} ({cols})")
    # The bunching tables place stops from the timetable (publish.py);
    # only the columns that query reads are needed to type them.
    con.execute("create schema silver")
    con.execute(
        "create table silver.timetable_stop (version varchar,"
        " stop_id varchar, stop_name varchar, stop_lat double,"
        " stop_lon double)"
    )
    prepare(con)
    out = []
    for name, sql in TABLES.items():
        s = spec.get(name, {})
        source = by_name.get(s.get("source", ""))
        own = s.get("columns") or {}
        described = {c.name: c for c in source.columns} if source else {}
        columns = []
        for col, typ, *_ in con.execute(f"describe ({sql})").fetchall():
            if col in own:
                columns.append(Column(col, typ, _clean(own[col])))
            elif col in described:
                d = described[col]
                columns.append(Column(col, typ, d.description, d.unit))
            else:
                columns.append(Column(col, typ))
        out.append(
            TableDoc(
                f"gold/public/{name}.parquet",
                _clean(s.get("description")),
                columns,
                refresh=f"from gold.{s.get('source', '?')}",
            )
        )
    con.close()
    # The daily brief is written in Python from the files above, not by
    # a query (gold/brief.py, D-091).
    from transit_lakehouse.gold.brief import COLUMNS

    s = spec["briefs"]
    own = s.get("columns") or {}
    out.append(
        TableDoc(
            "gold/public/briefs.parquet",
            _clean(s.get("description")),
            [Column(c, t, _clean(own.get(c))) for c, t in COLUMNS],
            refresh="from the extract (gold/brief.py)",
        )
    )
    return out


# --- rendering ------------------------------------------------------------


def _cell(text: str) -> str:
    return (text or "").replace("|", "\\|")


def _anchor(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower().replace(" ", "-"))


def _table_md(t: TableDoc, full: bool) -> list[str]:
    lines = [f"### `{t.name}`", ""]
    if t.description:
        lines += [t.description, ""]
    facts = []
    if t.partition:
        facts.append(
            "Partitioned by " + ", ".join(f"`{p}`" for p in t.partition)
        )
    if t.sort:
        facts.append("sorted by " + ", ".join(f"`{s}`" for s in t.sort))
    if t.refresh:
        facts.append(t.refresh)
    if facts:
        text = "; ".join(facts)
        lines += [text[0].upper() + text[1:] + ".", ""]
    if full:
        lines += [
            "| Column | Type | Unit | Null when | Meaning | Source field |",
            "|---|---|---|---|---|---|",
        ]
        for c in t.columns:
            lines.append(
                f"| `{c.name}` | {c.type} | {_cell(c.unit)} | "
                f"{_cell(c.nulls)} | {_cell(c.description)} | "
                f"{_cell(c.source)} |"
            )
    else:
        lines += [
            "| Column | Type | Unit | Meaning |",
            "|---|---|---|---|",
        ]
        for c in t.columns:
            lines.append(
                f"| `{c.name}` | {c.type} | {_cell(c.unit)} | "
                f"{_cell(c.description)} |"
            )
    return [*lines, ""]


def _raw_md() -> list[str]:
    spec = _load(COLUMNS_YML)["raw_path"]
    lines = [
        "### Raw snapshot files",
        "",
        _clean(spec["description"]),
        "",
        f"`{spec['pattern']}`",
        "",
        "| Path part | Unit | Meaning |",
        "|---|---|---|",
    ]
    for p in spec["parts"]:
        lines.append(
            f"| `{p['name']}` | {_cell(p['unit'])} | "
            f"{_cell(_clean(p['description']))} |"
        )
    return [*lines, ""]


def _overview(sections: list[tuple[str, list[TableDoc]]]) -> list[str]:
    lines = [
        "## Tables at a glance",
        "",
        "| Layer | Table | Columns | Grain and use |",
        "|---|---|---|---|",
    ]
    for title, tables in sections:
        for t in tables:
            first = t.description.split(". ")[0].rstrip(".")
            lines.append(
                f"| {title} | `{t.name}` | {len(t.columns)} | {_cell(first)} |"
            )
    return [*lines, ""]


def render() -> str:
    layer = layer_tables()
    bronze = [t for t in layer if t.name.startswith("bronze.")]
    realtime = [
        t
        for t in layer
        if t.name.startswith("silver.")
        and not t.name.startswith(TIMETABLE_PREFIX)
    ]
    timetable = [t for t in layer if t.name.startswith(TIMETABLE_PREFIX)]
    gold = gold_tables()
    public = public_tables([t for _, ts in gold for t in ts])
    manifest = manifest_table()

    sections: list[tuple[str, list[TableDoc]]] = [
        ("Landing", [manifest]),
        ("Bronze", bronze),
        ("Silver realtime", realtime),
        ("Silver timetable", timetable),
        *gold,
        ("Public extract", public),
    ]
    total = sum(len(t.columns) for _, ts in sections for t in ts)
    out = [
        "# 14. Data dictionary",
        "",
        "*Generated by `python -m transit_lakehouse.dictionary` from the "
        "worker's table schemas, the poll manifest record, the dbt YAML "
        "and `src/transit_lakehouse/dictionary/`. Do not edit by hand: "
        "change the YAML or the code and regenerate. "
        "`tests/test_dictionary.py` fails when a column has no "
        "description or this file is stale.*",
        "",
        f"{sum(len(ts) for _, ts in sections)} tables and files, "
        f"{total} columns. The layers and storage plan are in "
        "[7_data_model.md](7_data_model.md); the on-disk layout is in "
        "[2_architecture.md](2_architecture.md).",
        "",
        "**How to read a column row.** *Type* is the Iceberg type for "
        "bronze and silver (every Iceberg column is optional, so a "
        "schema can grow without rewriting history), the DuckDB type "
        "for gold and the public extract, and the JSON type for the "
        "manifest. *Null when* lists the cases in which the worker "
        "writes a null; blank means it always writes a value, except "
        "in the timetable tables, where a column missing from TfNSW's "
        "file, or a value that does not parse as its type, is null. "
        "*Source field* is the GTFS-realtime message path, or the GTFS "
        "file and column, a value is read from.",
        "",
        *_overview(sections),
        NOTES_MD.read_text().rstrip(),
        "",
        "## Landing: raw files and the poll manifest",
        "",
        *_raw_md(),
        *_table_md(manifest, full=True),
        "## Bronze",
        "",
    ]
    for t in bronze:
        out += _table_md(t, full=True)
    out += ["## Silver realtime", ""]
    for t in realtime:
        out += _table_md(t, full=True)
    out += ["## Silver timetable", ""]
    for t in timetable:
        out += _table_md(t, full=True)
    for title, tables in gold:
        out += [f"## {title}", ""]
        for t in tables:
            out += _table_md(t, full=False)
    out += [
        "## Public extract",
        "",
        "What the dashboard reads (`gold publish`, D-045): one Parquet "
        "file per table under `DATA_DIR/gold/public/`. Nothing else "
        "is public. A column with the same name as a column of its "
        "source table means the same thing.",
        "",
    ]
    for t in public:
        out += _table_md(t, full=False)
    out += [
        "## Not covered",
        "",
        "The `staging` schema of the gold database holds dbt's "
        "intermediate models (`stg_*`) and the `network_region` seed. "
        "They are build steps, not tables to query, and their SQL "
        "comments describe them.",
        "",
    ]
    return "\n".join(out)


def missing_descriptions(text_tables: list[TableDoc]) -> list[str]:
    return [
        f"{t.name}.{c.name}"
        for t in text_tables
        for c in t.columns
        if not c.description
    ]


def all_tables() -> list[TableDoc]:
    gold = [t for _, ts in gold_tables() for t in ts]
    return [
        manifest_table(),
        *layer_tables(),
        *gold,
        *public_tables(gold),
    ]
