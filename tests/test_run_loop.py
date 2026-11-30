"""run --loop maintenance scheduling (D-063, D-066, D-068)."""

from __future__ import annotations

from datetime import UTC, datetime

import transit_lakehouse.worker.compact as cp
import transit_lakehouse.worker.runner as rn
from transit_lakehouse.worker.compact import CompactStats


def _loop(monkeypatch, hours: list[int], done: list[bool | None]) -> list[int]:
    """Run one pass per entry of ``hours``; compaction reports ``done``
    in turn (None: it raises). Return the hours at which expire ran."""
    left = list(hours)
    now = {"h": hours[0]}
    results = iter(done)
    expired: list[int] = []

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 30, now["h"], 5, tzinfo=UTC)

    def run_once(*args, **kwargs):
        now["h"] = left.pop(0)
        return rn.RunStats()

    def fake_compact(catalog, budget_s=None):
        result = next(results)
        if result is None:
            raise OSError("Out of Memory Error")
        stats = CompactStats()
        stats.done = result
        return stats

    def fake_expire(catalog, older_than, sweep=True):
        expired.append(now["h"])
        return {}

    monkeypatch.setattr(rn, "datetime", Clock)
    monkeypatch.setattr(rn, "run_once", run_once)
    monkeypatch.setattr(cp, "compact", fake_compact)
    monkeypatch.setattr(rn, "expire", fake_expire)
    rn.run_loop(None, None, [], 0, lambda: not left)
    return expired


def test_expire_runs_once_compaction_is_done(monkeypatch) -> None:
    # Hour 12: two slices, then done -> expire once; hour 13: done.
    assert _loop(monkeypatch, [12, 12, 12, 13], [False, True, True]) == [
        12,
        13,
    ]


def test_backlog_into_next_hour_does_not_block_expiry(monkeypatch) -> None:
    # A backlog from hour 12 still running in hours 13 and 14 expires
    # once in each of those hours, not on every pass (D-068).
    passes = [12, 12, 13, 13, 13, 14, 14]
    assert _loop(monkeypatch, passes, [False] * 7) == [13, 14]


def test_failed_compaction_expires_and_counts_as_backlog(monkeypatch) -> None:
    # Hour 12: a backlog slice, then a failure -> expire now (I-26).
    # Hour 13: the retry is still unfinished, but the backlog began in
    # hour 12, so expiry does not slip to hour 14.
    passes = [12, 12, 13]
    assert _loop(monkeypatch, passes, [False, None, False]) == [12, 13]
