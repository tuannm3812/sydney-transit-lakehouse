"""Run the 30-question eval (questions.yml) and write its report.

Each question is asked fresh. A question passes when the analyst's
answer query returns the reference result (grade.compare), or, for a
``decline`` question, when the analyst says the data cannot answer it.
The report is generated evidence (docs/reports/README.md): per question
the verdict, the reason, turns, queries and the analyst's own answer,
then accuracy by kind and the token bill.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path

import duckdb
import yaml

from transit_lakehouse.analyst import data, grade
from transit_lakehouse.analyst.agent import Analyst, Answer

REF_MAX_ROWS = 1000

# USD per million tokens for the default model (claude-api skill table,
# cached 2026-11-03); cache writes cost 1.25x input, reads 0.05x.
PRICES = {
    "claude-opus-5-5": {"input": 4.0, "output": 20.0},
}


@dataclass
class Verdict:
    id: str
    kind: str
    question: str
    passed: bool
    reason: str
    stop: str = ""
    turns: int = 0
    queries: int = 0
    status: str = ""
    answer: str = ""
    sql: str = ""
    result: str = ""
    usage: dict[str, int] = field(default_factory=dict)


def load_questions(path: Path | None = None) -> dict:
    if path is None:
        text = (
            resources.files("transit_lakehouse.analyst")
            .joinpath("questions.yml")
            .read_text()
        )
    else:
        text = path.read_text()
    return yaml.safe_load(text)


def reference(con: duckdb.DuckDBPyConnection, q: dict) -> data.Result | None:
    if q.get("expect") == "decline":
        return None
    return data.run(con, q["sql"], max_rows=REF_MAX_ROWS)


def check_references(
    con: duckdb.DuckDBPyConnection, spec: dict
) -> list[tuple[str, str]]:
    """Run every reference query; (id, problem) for each that fails."""
    problems = []
    for q in spec["questions"]:
        try:
            r = reference(con, q)
        except data.QueryError as e:
            problems.append((q["id"], str(e)))
            continue
        if r is not None and r.truncated:
            problems.append((q["id"], "over 1,000 rows"))
    return problems


def judge(q: dict, ref: data.Result | None, a: Answer) -> tuple[bool, str]:
    if a.stop != "answer" or a.result is None:
        return False, f"no answer ({a.stop})"
    # A decline is the answer tool's own status, never a phrase in the
    # text (Codex review, 11 Dec).
    if q.get("expect") == "decline":
        if a.status == "not_in_data":
            return True, ""
        return False, "gave an answer where the data has none"
    if a.status != "answered":
        return False, "said the data cannot answer it"
    if a.result.truncated:
        return False, "answer query returned over 200 rows"
    return grade.compare(
        ref.rows, a.result.rows, ordered=bool(q.get("ordered"))
    )


def run_eval(
    analyst: Analyst,
    spec: dict,
    only: set[str] | None = None,
    progress=None,
) -> list[Verdict]:
    out = []
    for q in spec["questions"]:
        if only and q["id"] not in only:
            continue
        ref = reference(analyst.con, q)
        a = analyst.ask(q["question"].strip())
        passed, reason = judge(q, ref, a)
        v = Verdict(
            q["id"],
            q["kind"],
            q["question"].strip(),
            passed,
            reason,
            a.stop,
            a.turns,
            len(a.steps),
            a.status,
            a.text,
            a.sql,
            a.result.as_text(limit=10) if a.result else "",
            a.usage,
        )
        out.append(v)
        if progress:
            progress(v)
    return out


def cost_usd(model: str, usage: dict[str, int]) -> float | None:
    p = PRICES.get(model)
    if p is None:
        return None
    return (
        usage.get("input_tokens", 0) * p["input"]
        + usage.get("cache_creation_input_tokens", 0) * p["input"] * 1.25
        + usage.get("cache_read_input_tokens", 0) * p["input"] * 0.05
        + usage.get("output_tokens", 0) * p["output"]
    ) / 1e6


def report(
    verdicts: list[Verdict],
    model: str,
    effort: str,
    data_dir: Path,
    window: dict,
    commit: str = "",
) -> str:
    total: Counter = Counter()
    for v in verdicts:
        total.update(v.usage)
    passed = sum(v.passed for v in verdicts)
    by_kind: dict[str, list[Verdict]] = {}
    for v in verdicts:
        by_kind.setdefault(v.kind, []).append(v)
    cost = cost_usd(model, dict(total))
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Analyst eval",
        "",
        f"Generated {now} by `python -m transit_lakehouse.analyst eval`"
        + (f" at {commit}" if commit else "")
        + ".",
        "",
        f"- Model: `{model}`, effort `{effort}`",
        f"- Data: `{data_dir}`, service days {window.get('from')} to "
        f"{window.get('to')}",
        f"- **Execution match: {passed} of {len(verdicts)}**"
        + (f" ({passed / len(verdicts):.0%})" if verdicts else ""),
        f"- Tokens: {total['input_tokens']:,} input, "
        f"{total['cache_read_input_tokens']:,} cache read, "
        f"{total['cache_creation_input_tokens']:,} cache write, "
        f"{total['output_tokens']:,} output"
        + (f"; about USD {cost:.2f}" if cost is not None else ""),
        "",
        "",
        "A question passes when the analyst's answer query returns the "
        "reference query's result (`analyst/grade.py`), or, for a "
        "decline question, when the analyst answers with status "
        "`not_in_data`. The prose answer is shown but not graded.",
        "",
        "## By kind",
        "",
        "| Kind | Passed | Questions |",
        "|---|---:|---:|",
    ]
    for kind in sorted(by_kind):
        vs = by_kind[kind]
        lines.append(f"| {kind} | {sum(v.passed for v in vs)} | {len(vs)} |")
    lines += [
        "",
        "## Questions",
        "",
        "| Id | Kind | Pass | Why not | Turns | Queries | Answer |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for v in verdicts:
        answer = " ".join(v.answer.split()).replace("|", "\\|")
        reason = v.reason.replace("|", "\\|")
        lines.append(
            f"| {v.id} | {v.kind} | {'yes' if v.passed else '**no**'} "
            f"| {reason} | {v.turns} | {v.queries} | {answer} |"
        )
    lines += ["", "## Answer queries and results", ""]
    for v in verdicts:
        lines += [
            f"### {v.id}: {v.question}",
            "",
            f"Status `{v.status or v.stop}`. {' '.join(v.answer.split())}",
            "",
            "```sql",
            v.sql.strip() or "-- none",
            "```",
            "",
            "```",
            v.result or "(no result)",
            "```",
            "",
        ]
    return "\n".join(lines)


def write_json(verdicts: list[Verdict], path: Path) -> None:
    path.write_text(
        json.dumps([asdict(v) for v in verdicts], indent=2, default=str) + "\n"
    )
