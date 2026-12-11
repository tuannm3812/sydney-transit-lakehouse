"""Silver retention drops whole old days and nothing else (D-090)."""

from datetime import date, timedelta
from pathlib import Path

import pytest

import transit_lakehouse.worker.compact as cp
import transit_lakehouse.worker.runner as rn
from tests.test_worker import T0, TU_FEED, VP_FEED, tu_bytes, vp_bytes
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.worker.compact import CompactStats
from transit_lakehouse.worker.retain import RETAINED, cutoff_for, retain
from transit_lakehouse.worker.runner import expire, run_once
from transit_lakehouse.worker.tables import open_catalog, watermarks

DAYS = 3  # T0's UTC day and the two after it


def _build(data_dir: Path):
    lander = Lander(data_dir)
    for d in range(DAYS):
        for i in range(2):
            when = T0 + timedelta(days=d, seconds=30 * i)
            ts = int(when.timestamp())
            lander.land(TU_FEED.name, when, tu_bytes(ts, {"A": [i, d]}))
            lander.land(VP_FEED.name, when, vp_bytes(ts, {"v": (ts, d)}))
    catalog = open_catalog(data_dir, env={})
    run_once(data_dir, catalog, [TU_FEED, VP_FEED])
    return catalog


def _dates(catalog, name: str) -> set[date]:
    table = catalog.load_table(name)
    return set(table.scan().to_arrow().column("obs_date").to_pylist())


def test_cutoff_keeps_today_and_the_days_before() -> None:
    assert cutoff_for(14, date(2026, 12, 11)) == date(2026, 11, 28)
    assert cutoff_for(1, date(2026, 12, 11)) == date(2026, 12, 11)
    with pytest.raises(ValueError):
        cutoff_for(0)


def test_retain_drops_whole_old_days_only(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    first = T0.date()
    today = first + timedelta(days=DAYS - 1)
    for name in RETAINED:
        assert _dates(catalog, name) == {
            first + timedelta(days=d) for d in range(DAYS)
        }
    marks = {n: watermarks(catalog.load_table(n)) for n in RETAINED}
    snaps = {n: len(catalog.load_table(n).snapshots()) for n in RETAINED}

    dry = retain(catalog, 2, today=today, dry_run=True)
    assert all(days == 1 and files > 0 for days, files, _ in dry.values())
    assert {
        n: len(catalog.load_table(n).snapshots()) for n in RETAINED
    } == snaps  # a dry run commits nothing

    assert retain(catalog, 2, today=today) == dry
    for name in RETAINED:
        table = catalog.load_table(name)
        assert _dates(catalog, name) == {first + timedelta(days=1), today}
        assert watermarks(table) == marks[name]
        assert table.current_snapshot().summary.get("added-data-files") in (
            None,
            "0",
        )
    # Nothing left to drop: no second commit.
    again = retain(catalog, 2, today=today)
    assert all(v == (0, 0, 0) for v in again.values())
    assert {n: len(catalog.load_table(n).snapshots()) for n in RETAINED} == {
        n: s + 1 for n, s in snaps.items()
    }


def test_expire_then_deletes_the_dropped_files(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    catalog = _build(data_dir)
    silver = data_dir / "lakehouse" / "warehouse" / "silver"
    old = f"obs_date={T0.date().isoformat()}"
    pattern = f"stop_prediction/data/{old}/**/*.parquet"
    assert list(silver.glob(pattern))
    retain(catalog, 2, today=T0.date() + timedelta(days=DAYS - 1))
    assert list(silver.glob(pattern))  # kept until the snapshot expires
    expire(catalog, timedelta(seconds=0))
    assert not list(silver.glob(pattern))
    newer = f"stop_prediction/data/obs_date={T0.date() + timedelta(days=1)}"
    assert list(silver.glob(f"{newer}/**/*.parquet"))


def _loop(monkeypatch, hours: list[int], retain_days: int) -> list[str]:
    """One pass per hour, compaction always done; the calls in order."""
    left = list(hours)
    now = {"h": hours[0]}
    calls: list[str] = []

    class Clock(rn.datetime):
        @classmethod
        def now(cls, tz=None):
            return rn.datetime(2026, 12, 11, now["h"], 5, tzinfo=tz)

    def run_once(*args, **kwargs):
        now["h"] = left.pop(0)
        return rn.RunStats()

    def fake_retain(catalog, days, today=None, dry_run=False):
        calls.append(f"retain {days} {today}")
        return {}

    def fake_expire(catalog, older_than, sweep=True):
        calls.append(f"expire {now['h']}")
        return {}

    monkeypatch.setattr(rn, "datetime", Clock)
    monkeypatch.setattr(rn, "run_once", run_once)
    monkeypatch.setattr(cp, "compact", lambda *a, **k: CompactStats())
    monkeypatch.setattr(rn, "retain", fake_retain)
    monkeypatch.setattr(rn, "expire", fake_expire)
    rn.run_loop(None, None, [], 0, lambda: not left, retain_days=retain_days)
    return calls


def test_loop_retains_once_a_day_before_expiry(monkeypatch) -> None:
    assert _loop(monkeypatch, [3, 3, 4], 14) == [
        "retain 14 2026-12-11",
        "expire 3",
        "expire 4",
    ]


def test_loop_keeps_everything_at_zero_days(monkeypatch) -> None:
    assert _loop(monkeypatch, [3, 4], 0) == ["expire 3", "expire 4"]
