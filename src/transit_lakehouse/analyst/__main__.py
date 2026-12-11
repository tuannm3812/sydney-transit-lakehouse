"""Ask the network: a text-to-SQL analyst over the public extract.

    python -m transit_lakehouse.analyst ask "Which route had most ghosts?"
    python -m transit_lakehouse.analyst eval \\
        --out docs/reports/analyst-eval-20261216.md
    python -m transit_lakehouse.analyst eval --only q06 q10
    python -m transit_lakehouse.analyst check   # reference SQL, no model
    python -m transit_lakehouse.analyst schema  # print the system prompt

Reads the dashboard's public Parquet files (``--data``, default
``DATA_DIR/gold/public``), the same files the site serves, so it can
never show more than the site does. ``ask`` and ``eval`` call the Claude
API: sign in with ``ant auth login`` or set ``ANTHROPIC_API_KEY``. Needs
no TfNSW key. Launch scope: a command-line tool and its eval, no public
endpoint (Mike, 10 Dec 2026).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from transit_lakehouse.analyst import agent, data, evaluate
from transit_lakehouse.analyst.schema import system_prompt


def _commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],  # noqa: S607
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m transit_lakehouse.analyst")
    p.add_argument(
        "--data",
        type=Path,
        help="folder of the public Parquet files "
        "(default DATA_DIR/gold/public)",
    )
    p.add_argument("--model", default=agent.MODEL)
    p.add_argument(
        "--effort",
        default=agent.EFFORT,
        choices=["low", "medium", "high", "xhigh", "max"],
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    ask = sub.add_parser("ask", help="answer one question")
    ask.add_argument("question")
    ask.add_argument("--json", action="store_true", help="print JSON")
    ask.add_argument(
        "--show-sql", action="store_true", help="print every query run"
    )
    ev = sub.add_parser("eval", help="run the 30-question eval")
    ev.add_argument("--questions", type=Path, help="default: built in")
    ev.add_argument("--only", nargs="+", help="question ids to run")
    ev.add_argument("--out", type=Path, help="Markdown report")
    ev.add_argument("--json-out", type=Path, help="per-question JSON")
    ch = sub.add_parser("check", help="run the reference queries only")
    ch.add_argument("--questions", type=Path)
    sub.add_parser("schema", help="print the system prompt")
    args = p.parse_args(argv)

    if args.cmd == "schema":
        print(system_prompt())
        return 0

    public = args.data or (
        Path(os.environ.get("DATA_DIR", "data")) / "gold" / "public"
    )
    window, spec = None, None
    if args.cmd in ("eval", "check"):
        spec = evaluate.load_questions(args.questions)
        w = spec.get("window") or {}
        if w:
            window = (w["from"], w["to"])
    try:
        con = data.connect(public, window)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 2

    if args.cmd == "check":
        problems = evaluate.check_references(con, spec)
        for qid, problem in problems:
            print(f"{qid}: {problem}")
        n = len(spec["questions"])
        print(f"{n - len(problems)} of {n} reference queries run")
        print(data.describe(con))
        return 1 if problems else 0

    try:
        return _ask_or_eval(args, con, public, spec)
    except Exception as e:  # the SDK's errors, shown without a trace
        if type(e).__module__.startswith("anthropic"):
            print(
                f"Claude API error: {e}\nSign in with `ant auth login` or "
                "set ANTHROPIC_API_KEY.",
                file=sys.stderr,
            )
            return 2
        raise


def _ask_or_eval(args, con, public: Path, spec: dict | None) -> int:
    analyst = agent.Analyst(con, model=args.model, effort=args.effort)

    if args.cmd == "ask":
        a = analyst.ask(args.question)
        if args.json:
            print(agent.answer_json(a))
            return 0 if a.stop == "answer" else 1
        if args.show_sql:
            for s in a.steps:
                mark = "ok" if s.ok else "error"
                print(f"-- {mark}: {s.detail}\n{s.sql.strip()}\n")
        print(a.text or f"(no answer: {a.stop})")
        if a.sql:
            print(f"\nSQL:\n{a.sql.strip()}")
        if a.result is not None:
            print(f"\n{a.result.as_text(limit=20)}")
        return 0 if a.stop == "answer" else 1

    only = set(args.only) if args.only else None

    def progress(v: evaluate.Verdict) -> None:
        mark = "pass" if v.passed else f"FAIL ({v.reason})"
        print(f"{v.id} {mark}", flush=True)

    verdicts = evaluate.run_eval(analyst, spec, only, progress)
    text = evaluate.report(
        verdicts,
        args.model,
        args.effort,
        public,
        spec.get("window", {}),
        _commit(),
    )
    if args.out:
        args.out.write_text(text)
    else:
        print(text)
    if args.json_out:
        evaluate.write_json(verdicts, args.json_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
