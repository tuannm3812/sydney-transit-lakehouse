"""Gold layer CLI: refresh the silver views, run dbt, record results.

    python -m transit_lakehouse.gold build             # views + dbt build
    python -m transit_lakehouse.gold build --since 2026-11-17 \\
        --vars '{"outcome_grace_minutes": 20}'
    python -m transit_lakehouse.gold build --day 2026-11-29   # nightly
    python -m transit_lakehouse.gold build --day 2026-11-17 2026-11-18
    python -m transit_lakehouse.gold views             # views only
    python -m transit_lakehouse.gold dq                # last run's results
    python -m transit_lakehouse.gold handcheck --service-date 2026-11-24
    python -m transit_lakehouse.gold publish           # dashboard extract
    python -m transit_lakehouse.gold replay --day 2026-11-24 \\
        --out dashboard/static/replay-map/data
    python -m transit_lakehouse.gold gate --since 2026-11-29 \\
        --json docs/reports/gold-gate.json   # Phase 2 gate (D-057)
    python -m transit_lakehouse.gold gate-report \\
        --gate-json docs/reports/gold-gate.json --commit abc1234 \\
        --out docs/reports/phase2-gate-20261209.md

Reads the lakehouse under ``DATA_DIR`` (as the worker writes it) and
writes ``DATA_DIR/gold/transit.duckdb``. dbt's target and logs go under
``DATA_DIR/gold/`` too, so the package folder stays read-only. Needs no
TfNSW key and no network.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import duckdb

from transit_lakehouse.gold import (
    dq,
    gate,
    gate_report,
    handcheck,
    publish,
    replay,
    upstream,
)
from transit_lakehouse.gold.views import refresh_views
from transit_lakehouse.worker.tables import open_catalog

PROJECT_DIR = Path(__file__).with_name("dbt")
log = logging.getLogger("transit_lakehouse.gold")


def gold_paths(data_dir: Path) -> dict[str, Path]:
    # Absolute, because dbt resolves a relative target path against the
    # project folder, not the working directory.
    root = data_dir.resolve() / "gold"
    return {
        "root": root,
        "db": root / "transit.duckdb",
        "target": root / "target",
        "logs": root / "logs",
    }


def build_views(
    data_dir: Path, since: date | None, until: date | None = None
) -> list:
    paths = gold_paths(data_dir)
    paths["root"].mkdir(parents=True, exist_ok=True)
    catalog = open_catalog(data_dir)
    with duckdb.connect(str(paths["db"])) as con:
        return refresh_views(con, catalog, since, until)


def dbt_args(
    command: str,
    data_dir: Path,
    variables: dict,
    select: list[str] | None = None,
) -> list[str]:
    paths = gold_paths(data_dir)
    args = [
        command,
        "--project-dir",
        str(PROJECT_DIR),
        "--profiles-dir",
        str(PROJECT_DIR),
        "--target-path",
        str(paths["target"]),
        "--log-path",
        str(paths["logs"]),
    ]
    if variables:
        args += ["--vars", json.dumps(variables)]
    if select:
        args += ["--select", *select]
    return args


def run_dbt(args: list[str], db: Path) -> bool:
    from dbt.cli.main import dbtRunner  # deferred: heavy import

    os.environ["GOLD_DUCKDB_PATH"] = str(db)
    res = dbtRunner().invoke(args)
    return bool(res.success)


def build(
    data_dir: Path,
    since: date | None,
    variables: dict,
    select: list[str] | None,
    until: date | None = None,
) -> int:
    paths = gold_paths(data_dir)
    views = build_views(data_dir, since, until)
    for v in views:
        log.info("view %s over %d files", v.name, v.files)
    # Short TfNSW outages within D-037 (D-081) and stretches of unchanged
    # polls (D-084) do not break capture.
    gaps, quiet = upstream.bridged_gaps(
        data_dir,
        since,
        until,
        float(variables.get("coverage_max_gap_s", 120)),
    )
    with duckdb.connect(str(paths["db"])) as con:
        upstream.write_gaps(con, gaps)
        upstream.write_gaps(con, quiet, upstream.QUIET_TABLE)
    log.info("%d upstream gaps within the D-037 allowance", len(gaps))
    log.info("%d quiet gaps of unchanged polls", len(quiet))
    results = paths["target"] / "run_results.json"
    # A dbt run that fails before it writes its results (a parse error)
    # must not leave the last run's file to be recorded as this one's
    # (review 2026-11-29, #5).
    results.unlink(missing_ok=True)
    ok = run_dbt(dbt_args("build", data_dir, variables, select), paths["db"])
    if not results.exists():
        log.error("dbt wrote no run_results.json; nothing recorded")
    else:
        window = (
            variables.get("service_date_from"),
            variables.get("service_date_to"),
        )
        with duckdb.connect(str(paths["db"])) as con:
            n = dq.record(con, results, window)
        log.info("recorded %d results in %s", n, dq.DQ_TABLE)
    return 0 if ok else 1


def build_days(
    data_dir: Path,
    days: list[date],
    variables: dict,
    select: list[str] | None,
) -> int:
    """Build each Sydney service day on its own, oldest first (D-060).

    A day's trips run from its local midnight (13:00 or 14:00 UTC the
    day before) to the 3-hour grace after its last trip (about 20:00
    UTC on the day), so the silver files of the UTC date before it and
    of the day itself cover it, and only those are read: a backfill of
    an early day must not read the weeks after it. The per-day models
    replace that day only; the rest of the history stays.
    """
    worst = 0
    for day in sorted(days):
        day_vars = {
            **variables,
            "service_date_from": day.isoformat(),
            "service_date_to": day.isoformat(),
        }
        log.info("building service day %s", day)
        rc = build(
            data_dir, day - timedelta(days=1), day_vars, select, until=day
        )
        worst = max(worst, rc)
    return worst


def last_results(data_dir: Path) -> str:
    db = gold_paths(data_dir)["db"]
    if not db.exists():
        return "no gold database yet"
    with duckdb.connect(str(db), read_only=True) as con:
        rows = con.execute(
            f"SELECT resource_type, node, status, failures FROM {dq.DQ_TABLE}"  # noqa: S608
            f" WHERE run_id = (SELECT arg_max(run_id, run_at)"
            f" FROM {dq.DQ_TABLE}) ORDER BY resource_type, node"
        ).fetchall()
    lines = []
    for kind, node, status, fails in rows:
        shown = "" if fails is None else fails
        lines.append(f"{kind:<6} {status:<5} {shown:>8}  {node}")
    return "\n".join(lines)


def views_for_day(data_dir: Path, day: date) -> None:
    """Point the bronze and silver views at one service day's files.

    The views follow the last build's window (D-060), so a tool that
    reads silver for an earlier day re-points them first.
    """
    build_views(data_dir, day - timedelta(days=1), day)


def run_handcheck(args: argparse.Namespace) -> int:
    """Write the hand-check sheet for one or more service days (D-045)."""
    db = gold_paths(args.data_dir)["db"]
    days = sorted(set(args.service_date))
    # the views follow one window (D-060): from the UTC day before the
    # first service day to the last one
    build_views(args.data_dir, days[0] - timedelta(days=1), days[-1])
    source = None
    if args.bucket:
        import boto3  # the offload extra; credentials from the role

        from transit_lakehouse.worker.replay import S3Tars

        source = S3Tars(boto3.client("s3"), args.bucket)
    raw = handcheck.RawFiles(args.data_dir, source, args.scratch)
    picked = days if len(days) > 1 else days[0]
    try:
        with duckdb.connect(str(db), read_only=True) as con:
            trips = handcheck.sample(con, picked, args.n, args.seed)
            evidence = handcheck.gather(con, args.data_dir, trips, raw=raw)
    finally:
        raw.close()
    if source is not None:
        log.info(
            "read %d hour tars from s3://%s", raw.tars_fetched, args.bucket
        )
    if not evidence:
        log.warning("no ghost trips on %s", ", ".join(map(str, days)))
        return 1
    if len(evidence) < args.n:
        log.warning(
            "only %d ghost trips on %s, fewer than %d",
            len(evidence),
            ", ".join(map(str, days)),
            args.n,
        )
    name = str(days[0]) if len(days) == 1 else f"{days[0]}_{days[-1]}"
    out = args.out or (args.data_dir / "gold" / f"handcheck-{name}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(handcheck.to_markdown(evidence, picked))
    out.with_suffix(".json").write_text(handcheck.to_json(evidence))
    print(f"{len(evidence)} trips -> {out}")
    return 0


def run_publish(args: argparse.Namespace) -> int:
    """Write the dashboard's public Parquet extract (D-045)."""
    db = gold_paths(args.data_dir)["db"]
    out = args.out or gold_paths(args.data_dir)["root"] / "public"
    with duckdb.connect(str(db), read_only=True) as con:
        rows = publish.publish(con, out, args.date_from, args.date_to)
        for name, n in rows.items():
            print(f"{name}: {n} rows")
    return 0


def run_replay(args: argparse.Namespace) -> int:
    """Export map replay files for each Sydney day asked (D-045)."""
    db = gold_paths(args.data_dir)["db"]
    args.out.mkdir(parents=True, exist_ok=True)
    for day in args.day:
        views_for_day(args.data_dir, day)
        with duckdb.connect(str(db), read_only=True) as con:
            entry = replay.export_day(
                con, day, args.out, args.step, args.mode or None
            )
            replay.write_index(args.out, entry)
            print(
                f"{day}: {len(entry['hours'])} hours,"
                f" {entry['bunches']} bunches -> {args.out}"
            )
    if args.keep:
        for day in replay.keep_days(args.out, args.keep):
            print(f"{day}: dropped (keeping the newest {args.keep} days)")
    return 0


def run_gate(args: argparse.Namespace) -> int:
    """Phase 2 gate: 7 green service days in a row (D-039, D-057)."""
    db = gold_paths(args.data_dir)["db"]
    if not db.exists():
        print("no gold database yet")
        return 2
    with duckdb.connect(str(db), read_only=True) as con:
        result = gate.run_gate(
            con,
            since=args.since,
            until=args.until,
            days_needed=args.days,
            grace_minutes=args.grace_minutes,
            modes=args.mode or None,
            expected_modes=gate.configured_modes(args.feeds),
        )
    if args.json:
        gate.write_json(result, args.json)
    print(gate.summary(result))
    return 0 if result["passed"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="transit_lakehouse.gold")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.environ.get("DATA_DIR", "data")),
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("build", "views"):
        p = sub.add_parser(name)
        p.add_argument(
            "--since",
            type=date.fromisoformat,
            help="only read silver files from this UTC poll date on",
        )
    b = sub.choices["build"]
    b.add_argument("--vars", default="{}", help="dbt vars, as JSON")
    b.add_argument("--select", nargs="+", help="dbt node selection")
    b.add_argument(
        "--day",
        type=date.fromisoformat,
        nargs="+",
        help="build these Sydney service days, one at a time (D-060)",
    )
    sub.add_parser("dq", help="results of the last build")
    h = sub.add_parser("handcheck", help="ghost trip hand-check sheet")
    h.add_argument(
        "--service-date",
        type=date.fromisoformat,
        nargs="+",
        required=True,
        help="one or more service days, sampled as one pool",
    )
    h.add_argument("-n", type=int, default=20)
    h.add_argument("--seed", default="phase3")
    h.add_argument("--out", type=Path)
    h.add_argument(
        "--bucket",
        default=os.environ.get("OFFLOAD_BUCKET"),
        help="read pruned raw files from this bucket's hour tars (D-026)",
    )
    h.add_argument(
        "--scratch",
        type=Path,
        help="folder for the fetched tars (default: a temporary folder)",
    )
    pub = sub.add_parser("publish", help="the dashboard's public extract")
    pub.add_argument("--out", type=Path, help="default DATA_DIR/gold/public")
    pub.add_argument(
        "--from",
        dest="date_from",
        type=date.fromisoformat,
        help="first service day to publish (dated tables)",
    )
    pub.add_argument(
        "--to",
        dest="date_to",
        type=date.fromisoformat,
        help="last service day to publish (dated tables)",
    )
    r = sub.add_parser("replay", help="map replay files for the dashboard")
    r.add_argument(
        "--day",
        type=date.fromisoformat,
        nargs="+",
        required=True,
        help="Sydney local dates",
    )
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--step", type=int, default=30, help="seconds")
    r.add_argument("--mode", action="append", help="repeat; default all")
    r.add_argument(
        "--keep",
        type=int,
        default=0,
        help="keep only the newest N days in the index (0 = all)",
    )
    g = sub.add_parser("gate", help="Phase 2 gate: green days in a row")
    g.add_argument(
        "--since",
        type=date.fromisoformat,
        help="first service day of the clock (the worker go-live, D-039)",
    )
    g.add_argument("--until", type=date.fromisoformat)
    g.add_argument("--days", type=int, default=gate.GATE_DAYS)
    g.add_argument(
        "--grace-minutes",
        type=int,
        default=180,
        help="as the build's outcome_grace_minutes",
    )
    g.add_argument("--mode", action="append", help="repeat; default all")
    g.add_argument(
        "--feeds",
        type=Path,
        default=Path(os.environ.get("FEEDS_CONFIG", "config/feeds.toml")),
        help="collector config: its trip-update modes are always expected",
    )
    g.add_argument("--json", type=Path, help="write the result here")
    gr = sub.add_parser("gate-report", help="draft the R2-02 gate report")
    gate_report.add_arguments(gr)
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if args.cmd == "views":
        for v in build_views(args.data_dir, args.since):
            print(f"{v.name}: {v.files} files, {v.columns} columns")
        return 0
    if args.cmd == "dq":
        print(last_results(args.data_dir))
        return 0
    if args.cmd == "handcheck":
        return run_handcheck(args)
    if args.cmd == "publish":
        return run_publish(args)
    if args.cmd == "replay":
        return run_replay(args)
    if args.cmd == "gate":
        return run_gate(args)
    if args.cmd == "gate-report":
        return gate_report.run(args)
    variables = json.loads(args.vars)
    if args.day:
        if args.since:
            parser.error("--day sets the files read; drop --since")
        return build_days(args.data_dir, args.day, variables, args.select)
    return build(args.data_dir, args.since, variables, args.select)


if __name__ == "__main__":
    sys.exit(main())
