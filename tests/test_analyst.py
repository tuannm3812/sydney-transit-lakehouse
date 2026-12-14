"""The "ask the network" analyst: SQL guard, grading, loop and eval.

No model is called: a scripted client stands in for the Claude API.
The public extract is built from the data dictionary's own column list
for each public table (the same types `gold publish` writes), with a
few hand-made rows.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from types import SimpleNamespace

import duckdb
import pytest

from transit_lakehouse.analyst import agent, data, evaluate, grade
from transit_lakehouse.analyst.schema import schema_text, system_prompt
from transit_lakehouse.dictionary.build import gold_tables, public_tables
from transit_lakehouse.gold.publish import TABLES

ROWS = {
    "service_days": [
        ("2026-11-30", "weekday", 1000, 900, 880, 15, 5, 10),
        ("2026-12-05", "weekend", 800, 700, 690, 2, 3, 5),
    ],
    "route_honesty": [
        (
            "2026-11-30",
            "weekday",
            "bus",
            "sydney",
            "R333",
            "333",
            "A1",
            "Transdev",
            200,
            180,
            170,
            2,
            6,
            6,
            2,
            0.944,
            0.0444,
        ),
        (
            "2026-11-30",
            "weekday",
            "bus",
            "sydney",
            "RB1",
            "B1",
            "A2",
            "Keolis",
            300,
            290,
            280,
            5,
            3,
            1,
            2,
            0.966,
            0.0172,
        ),
    ],
}


def _public(tmp: Path) -> Path:
    gold = [t for _, ts in gold_tables() for t in ts]
    out = tmp / "public"
    out.mkdir()
    con = duckdb.connect()
    for t in public_tables(gold):
        name = t.name.removeprefix("gold/public/").removesuffix(".parquet")
        cols = ", ".join(f'"{c.name}" {c.type}' for c in t.columns)
        con.execute(f'create table "{name}" ({cols})')
        for row in ROWS.get(name, []):
            marks = ", ".join("?" for _ in row)
            con.execute(f'insert into "{name}" values ({marks})', row)
        con.execute(
            f"copy \"{name}\" to '{out / name}.parquet' (format parquet)"
        )
    con.close()
    return out


@pytest.fixture(scope="module")
def public(tmp_path_factory) -> Path:
    return _public(tmp_path_factory.mktemp("analyst"))


@pytest.fixture
def con(public: Path):
    c = data.connect(public)
    yield c
    c.close()


# --- the database and its guard --------------------------------------


@pytest.mark.parametrize(
    "sql",
    [
        "select 1",
        "with a as (select 1 as x) select x from a",
        "select 1 union all select 2;",
    ],
)
def test_select_is_allowed(sql: str) -> None:
    assert data.check_sql(sql)


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "delete from service_days",
        "create table x as select 1",
        "pragma version",
        "set enable_external_access = true",
        "select 1; select 2",
        "copy service_days to '/tmp/x.csv'",
        "attach '/tmp/x.db'",
        "install httpfs",
    ],
)
def test_anything_but_one_select_is_refused(sql: str) -> None:
    with pytest.raises(data.QueryError):
        data.check_sql(sql)


def test_the_connection_cannot_read_files(con, public: Path) -> None:
    with pytest.raises(data.QueryError):
        data.run(
            con, f"select * from read_parquet('{public}/quality.parquet')"
        )
    with pytest.raises(data.QueryError):
        data.run(con, "select * from read_csv('/etc/hostname')")


def test_every_public_table_is_loaded(con) -> None:
    for name in TABLES:
        data.run(con, f'select count(*) from "{name}"')  # noqa: S608
    r = data.run(con, "select sum(trips_scheduled) from service_days")
    assert r.rows == [(1800,)]


def test_rows_are_capped(con) -> None:
    r = data.run(con, "select * from range(500)", max_rows=200)
    assert len(r.rows) == 200 and r.truncated
    assert "more than 200 rows" in r.as_text()


def test_a_failing_query_says_why(con) -> None:
    with pytest.raises(data.QueryError, match="no_such"):
        data.run(con, "select no_such from service_days")


def test_missing_extract_is_named(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="service_days"):
        data.connect(tmp_path)


# --- the prompt ------------------------------------------------------


def test_schema_lists_every_public_table_and_column() -> None:
    text = schema_text()
    gold = [t for _, ts in gold_tables() for t in ts]
    for t in public_tables(gold):
        name = t.name.removeprefix("gold/public/").removesuffix(".parquet")
        assert f"## {name}\n" in text
        for c in t.columns:
            assert f"- {c.name} " in text
    assert system_prompt() == system_prompt()  # stable, so it caches


# --- grading ---------------------------------------------------------


def test_grade_ignores_names_order_and_extra_columns() -> None:
    ref = [("333", 6), ("B1", 3)]
    got = [(3, "B1", "Keolis"), (6, "333", "Transdev")]
    assert grade.compare(ref, got) == (True, "")


def test_grade_takes_a_share_as_a_percentage() -> None:
    assert grade.compare([(0.04444,)], [(4.4,)])[0]
    assert not grade.compare([(0.04444,)], [(5.4,)])[0]


def test_grade_counts_are_exact() -> None:
    assert not grade.compare([(1000,)], [(1009,)])[0]
    assert not grade.compare([(10,)], [(1000,)])[0]  # no x100 on counts


def test_grade_dates_match_text() -> None:
    ref = [(dt.date(2026, 11, 30), 5)]
    assert grade.compare(ref, [("2026-11-30", 5)])[0]


def test_grade_order_only_when_asked() -> None:
    ref = [("a", 3), ("b", 2)]
    got = [("b", 2), ("a", 3)]
    assert grade.compare(ref, got)[0]
    assert not grade.compare(ref, got, ordered=True)[0]


def test_grade_row_count_and_pairing() -> None:
    assert grade.compare([(1,)], [(1,), (2,)]) == (
        False,
        "2 rows, expected 1",
    )
    ok, why = grade.compare([("a", 3), ("b", 2)], [("a", 2), ("b", 3)])
    assert not ok and "row by row" in why


# --- the loop, with a scripted client --------------------------------


def _use(name: str, **args) -> SimpleNamespace:
    _use.n += 1
    return SimpleNamespace(
        type="tool_use", id=f"t{_use.n}", name=name, input=args
    )


_use.n = 0


def _text(t: str) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=t)


def _resp(*blocks, stop: str = "tool_use") -> SimpleNamespace:
    return SimpleNamespace(
        stop_reason=stop,
        content=list(blocks),
        usage=SimpleNamespace(
            input_tokens=100,
            output_tokens=50,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=3000,
        ),
    )


class Script:
    """Stands in for anthropic.Anthropic: replies in order."""

    def __init__(self, *replies) -> None:
        self.replies = list(replies)
        self.calls: list[dict] = []
        self.beta = SimpleNamespace(
            messages=SimpleNamespace(create=self._create)
        )

    def _create(self, **kwargs):
        # the loop keeps appending to the same list: keep a copy
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.replies.pop(0)


def test_ask_runs_sql_then_answers(con) -> None:
    sql = "select trips_scheduled from service_days where day_type='weekend'"
    client = Script(
        _resp(_use("run_sql", sql="select * from service_days")),
        _resp(_use("answer", status="answered", answer="800 trips.", sql=sql)),
    )
    a = agent.Analyst(con, client=client).ask("How many on Saturday?")
    assert a.stop == "answer" and a.text == "800 trips."
    assert a.result.rows == [(800,)]
    assert [s.ok for s in a.steps] == [True, True]
    assert a.usage["cache_read_input_tokens"] == 6000
    first = client.calls[0]
    assert first["model"] == agent.MODEL
    assert first["output_config"] == {"effort": "medium"}
    assert first["fallbacks"] == "default"
    assert first["system"][0]["cache_control"] == {"type": "ephemeral"}
    # the tool result went back with the same id
    sent = client.calls[1]["messages"][-1]["content"][0]
    assert sent["type"] == "tool_result" and not sent["is_error"]
    assert "2026-11-30" in sent["content"]


def test_a_broken_answer_query_goes_back_to_the_model(con) -> None:
    client = Script(
        _resp(
            _use(
                "answer",
                status="answered",
                answer="x",
                sql="select nope from quality",
            )
        ),
        _resp(
            _use("answer", status="answered", answer="1800", sql="select 1800")
        ),
    )
    a = agent.Analyst(con, client=client).ask("q")
    assert a.stop == "answer" and a.result.rows == [(1800,)]
    back = client.calls[1]["messages"][-1]["content"][0]
    assert back["is_error"] and "nope" in back["content"]


def test_a_reply_without_the_answer_tool_gets_one_reminder(con) -> None:
    client = Script(
        _resp(_text("It is 800."), stop="end_turn"),
        _resp(_text("Still 800."), stop="end_turn"),
    )
    a = agent.Analyst(con, client=client).ask("q")
    assert a.stop == "no_answer" and a.text == "Still 800."
    assert client.calls[1]["messages"][-1] == {
        "role": "user",
        "content": agent.REMINDER,
    }


def test_turns_are_capped_and_refusals_stop(con) -> None:
    client = Script(*[_resp(_use("run_sql", sql="select 1"))] * 3)
    a = agent.Analyst(con, client=client, max_turns=3).ask("q")
    assert a.stop == "turn_limit" and a.turns == 3
    a = agent.Analyst(con, client=Script(_resp(stop="refusal"))).ask("q")
    assert a.stop == "refusal"


# --- the eval --------------------------------------------------------


def test_every_reference_query_runs_on_the_public_schema(con) -> None:
    spec = evaluate.load_questions()
    assert len(spec["questions"]) == 30
    assert len({q["id"] for q in spec["questions"]}) == 30
    assert evaluate.check_references(con, spec) == []


def test_eval_grades_and_reports(con, public: Path) -> None:
    spec = {
        "window": {"from": "2026-11-30", "to": "2026-12-06"},
        "questions": [
            {
                "id": "a",
                "kind": "lookup",
                "question": "Total?",
                "sql": "select sum(trips_scheduled) from service_days",
            },
            {
                "id": "b",
                "kind": "ranking",
                "question": "Top route?",
                "sql": "select route_short_name from route_honesty "
                "order by trips_missing desc limit 1",
            },
            {
                "id": "c",
                "kind": "decline",
                "expect": "decline",
                "question": "How many passengers?",
            },
        ],
    }
    client = Script(
        _resp(
            _use(
                "answer",
                status="answered",
                answer="1,800",
                sql="select 1800 as n",
            )
        ),
        _resp(
            _use("answer", status="answered", answer="B1", sql="select 'B1'")
        ),
        _resp(
            _use(
                "answer",
                status="not_in_data",
                answer="Passenger counts are absent here.",
                sql="select 1",
            )
        ),
    )
    verdicts = evaluate.run_eval(agent.Analyst(con, client=client), spec)
    assert [v.passed for v in verdicts] == [True, False, True]
    text = evaluate.report(
        verdicts, agent.MODEL, "medium", public, spec["window"], "abc1234"
    )
    assert "**Execution match: 2 of 3**" in text
    assert "| b | ranking | **no** |" in text
    assert "about USD" in text


def test_a_window_keeps_only_its_service_days(public: Path) -> None:
    c = data.connect(public, (dt.date(2026, 12, 1), dt.date(2026, 12, 6)))
    try:
        r = data.run(c, "select service_date from service_days")
        assert r.rows == [(dt.date(2026, 12, 5),)]
        assert "1 service days, 2026-12-05 to 2026-12-05" in data.describe(c)
    finally:
        c.close()


def test_grade_takes_a_small_value_rounded() -> None:
    assert grade.compare([(0.303,)], [(0.3,)])[0]
    assert not grade.compare([(0.303,)], [(0.4,)])[0]
    assert not grade.compare([(0.04,)], [(0.0,)])[0]  # no 0-place rounding


# --- Codex review, 11 Dec 2026 ----------------------------------------


def test_only_shares_may_be_read_as_percentages() -> None:
    assert not grade.compare([(1475.5,)], [(147550.0,)])[0]  # a delay
    assert not grade.compare([(15.7,)], [(1570.0,)])[0]  # average stops
    assert grade.compare([(0.157,)], [(15.7,)])[0]  # a share


def test_near_equal_values_pair_with_their_own_labels() -> None:
    ref = [(1.001, "b"), (1.002, "a")]
    assert grade.compare(ref, [(1.0, "b"), (1.0, "a")])[0]
    assert not grade.compare(ref, [(1.0, "b"), (1.5, "a")])[0]


def _answer(status: str, text: str) -> agent.Answer:
    a = agent.Answer("q", text=text, status=status, stop="answer")
    a.result = data.Result(["n"], [(1,)])
    return a


def test_a_decline_is_the_answer_status_not_a_phrase() -> None:
    q = {"expect": "decline"}
    made_up = _answer("answered", "Ridership was 12345; this is not one.")
    assert not evaluate.judge(q, None, made_up)[0]
    plain = _answer("not_in_data", "Passenger counts are absent here.")
    assert evaluate.judge(q, None, plain)[0]
    no_answer = agent.Answer("q", text="cannot say", stop="no_answer")
    assert not evaluate.judge(q, None, no_answer)[0]


def test_a_decline_on_an_answerable_question_fails() -> None:
    ref = data.Result(["n"], [(1,)])
    a = _answer("not_in_data", "No idea.")
    assert evaluate.judge({}, ref, a) == (
        False,
        "said the data cannot answer it",
    )


def test_the_answer_tool_needs_a_status(con) -> None:
    client = Script(
        _resp(_use("answer", answer="800", sql="select 800")),
        _resp(
            _use("answer", status="answered", answer="800", sql="select 800")
        ),
    )
    a = agent.Analyst(con, client=client).ask("q")
    assert a.status == "answered" and a.turns == 2
    back = client.calls[1]["messages"][-1]["content"][0]
    assert back["is_error"] and "status" in back["content"]


def test_window_questions_use_only_dated_tables() -> None:
    from transit_lakehouse.gold.publish import DATED

    undated = set(TABLES) - DATED - {"quality"}
    for q in evaluate.load_questions()["questions"]:
        sql = q.get("sql", "")
        assert not any(t in sql for t in undated), q["id"]


def test_an_oversized_result_is_refused(con) -> None:
    with pytest.raises(data.QueryError, match="characters"):
        data.run(con, "select repeat('x', 20000) from range(100)")


def test_near_tied_values_still_pair_up() -> None:
    # Codex review, 14 Dec: 20 routes whose values are all within 1% of
    # each other, rounded so their order is reversed. Each row matches
    # its own route, but the quick pass looks only 8 places away.
    ref = [(100.0 + i * 0.01, f"r{i:02d}") for i in range(20)]
    got = [(100.0 + (19 - i) * 0.01 + 0.004, f"r{i:02d}") for i in range(20)]
    assert grade.compare(ref, got) == (True, "")
    # ... while a real difference still fails
    got[0] = (150.0, "r00")
    assert grade.compare(ref, got)[0] is False
