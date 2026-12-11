"""The "ask the network" loop: Claude writes SQL, DuckDB runs it.

A manual tool loop over the Messages API with two tools:

- ``run_sql``: run one read-only SELECT on the public extract
  (``data.run``) and see up to 50 rows;
- ``answer``: the final answer and the one query that supports it. The
  query is run before it is accepted, so an answer always comes with
  SQL that executes; the eval grades that query's result.

The model is asked to call ``answer`` (forced tool choice is not
available on current models), and gets one reminder if it stops
without it. The system prompt is cached, so a question after the
first pays for the schema only at the cache-read rate.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import duckdb

from transit_lakehouse.analyst import data
from transit_lakehouse.analyst.schema import system_prompt

MODEL = "claude-opus-5-5"
EFFORT = "medium"
MAX_TURNS = 12
FALLBACK_BETA = "server-side-fallback-2026-07-01"

TOOLS = [
    {
        "name": "run_sql",
        "description": (
            "Run one read-only DuckDB SELECT on the transit tables and "
            "get back the column names and up to 50 rows (200 are "
            "fetched; aggregate or LIMIT for more). Errors come back as "
            "text so you can fix the query."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "sql": {"type": "string", "description": "One SELECT."},
            },
            "required": ["sql"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "answer",
        "description": (
            "Give the final answer. Call once, at the end. `answer` is "
            "a short plain-English answer for a rider or a journalist; "
            "`sql` is the single SELECT whose result shows the figures "
            "the answer states. `status` is answered, or not_in_data "
            "when these tables cannot answer the question (then `sql` "
            "shows what the data does hold)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["answered", "not_in_data"],
                },
                "answer": {"type": "string"},
                "sql": {"type": "string"},
            },
            "required": ["status", "answer", "sql"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

REMINDER = (
    "Please finish by calling the answer tool with your answer and the "
    "query that supports it."
)


@dataclass
class Step:
    sql: str
    ok: bool
    detail: str


@dataclass
class Answer:
    question: str
    text: str = ""
    status: str = ""  # answered or not_in_data, from the answer tool
    sql: str = ""
    result: data.Result | None = None
    stop: str = ""  # answer, no_answer, turn_limit, refusal
    steps: list[Step] = field(default_factory=list)
    turns: int = 0
    usage: dict[str, int] = field(default_factory=dict)


class Analyst:
    def __init__(
        self,
        con: duckdb.DuckDBPyConnection,
        client=None,
        model: str = MODEL,
        effort: str = EFFORT,
        max_turns: int = MAX_TURNS,
        fallback: bool = True,
    ) -> None:
        if client is None:
            import anthropic

            # Reads ANTHROPIC_API_KEY or an `ant auth login` profile.
            client = anthropic.Anthropic()
        self.con = con
        self.client = client
        self.model = model
        self.effort = effort
        self.max_turns = max_turns
        self.fallback = fallback
        # The fixed prompt is cached; the line on what is loaded
        # follows it, so a new extract does not reset the cache.
        self.system = [
            {
                "type": "text",
                "text": system_prompt(),
                "cache_control": {"type": "ephemeral"},
            },
            {"type": "text", "text": data.describe(con)},
        ]

    def _create(self, messages: list):
        kwargs = {
            "model": self.model,
            "max_tokens": 16000,
            "system": self.system,
            "tools": TOOLS,
            "messages": messages,
            "output_config": {"effort": self.effort},
        }
        if self.fallback:
            # On a refusal the API re-runs the request on a fallback
            # model inside the same call.
            kwargs["betas"] = [FALLBACK_BETA]
            kwargs["fallbacks"] = "default"
        return self.client.beta.messages.create(**kwargs)

    def ask(self, question: str) -> Answer:
        out = Answer(question)
        messages: list = [{"role": "user", "content": question}]
        reminded = False
        while out.turns < self.max_turns:
            out.turns += 1
            response = self._create(messages)
            _add_usage(out.usage, response.usage)
            if response.stop_reason == "refusal":
                out.stop = "refusal"
                return out
            # Pass every block back unchanged, thinking included.
            messages.append({"role": "assistant", "content": response.content})
            calls = [b for b in response.content if b.type == "tool_use"]
            if not calls:
                text = "".join(
                    b.text for b in response.content if b.type == "text"
                )
                if reminded:
                    out.text, out.stop = text.strip(), "no_answer"
                    return out
                reminded = True
                messages.append({"role": "user", "content": REMINDER})
                continue
            results = []
            for call in calls:
                content, is_error = self._tool(call, out)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": call.id,
                        "content": content,
                        "is_error": is_error,
                    }
                )
            if out.stop == "answer":
                return out
            messages.append({"role": "user", "content": results})
        out.stop = "turn_limit"
        return out

    def _tool(self, call, out: Answer) -> tuple[str, bool]:
        args = call.input if isinstance(call.input, dict) else {}
        sql = args.get("sql")
        if not isinstance(sql, str):
            return "missing `sql`", True
        try:
            result = data.run(self.con, sql)
        except data.QueryError as e:
            out.steps.append(Step(sql, False, str(e)))
            return f"Error: {e}", True
        out.steps.append(Step(sql, True, f"{len(result.rows)} rows"))
        if call.name == "answer":
            text = args.get("answer")
            if not isinstance(text, str) or not text.strip():
                return "missing `answer`", True
            status = args.get("status")
            if status not in ("answered", "not_in_data"):
                return "`status` must be answered or not_in_data", True
            out.text, out.sql, out.result = text.strip(), sql, result
            out.status, out.stop = status, "answer"
            return "Answer recorded.", False
        if call.name != "run_sql":
            return f"unknown tool {call.name}", True
        return result.as_text(), False


def _add_usage(total: dict[str, int], usage) -> None:
    for key in (
        "input_tokens",
        "output_tokens",
        "cache_creation_input_tokens",
        "cache_read_input_tokens",
    ):
        total[key] = total.get(key, 0) + (getattr(usage, key, 0) or 0)


def answer_json(a: Answer) -> str:
    return json.dumps(
        {
            "question": a.question,
            "status": a.status,
            "answer": a.text,
            "sql": a.sql,
            "stop": a.stop,
            "turns": a.turns,
            "queries": len(a.steps),
            "usage": a.usage,
        },
        indent=2,
    )
