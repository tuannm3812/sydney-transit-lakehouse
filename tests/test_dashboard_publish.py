"""The nightly public copy for the dashboard site (Phase 3 item 8)."""

from __future__ import annotations

import json
from pathlib import Path

from tests.test_offload import FakeS3
from transit_lakehouse.gold import replay
from transit_lakehouse.offload import core


def _public(root: Path) -> Path:
    pub = root / "gold" / "public"
    (pub / "replay" / "2026-12-07").mkdir(parents=True)
    (pub / "ghost_trips.parquet").write_bytes(b"PAR1 ghosts")
    (pub / "service_days.parquet.tmp").write_bytes(b"half written")
    (pub / "replay" / "index.json").write_text('{"days": []}')
    (pub / "replay" / "2026-12-07" / "08.json").write_text("{}")
    return pub


def test_public_copy_sends_changed_files_once(tmp_path: Path) -> None:
    pub = _public(tmp_path)
    s3 = FakeS3()
    res = core.upload_public(tmp_path, s3, "b", log=lambda _: None)
    assert res.uploaded == 3 and res.failed == 0
    assert set(s3.objects) == {
        "public/ghost_trips.parquet",
        "public/replay/index.json",
        "public/replay/2026-12-07/08.json",
    }
    again = core.upload_public(tmp_path, s3, "b", log=lambda _: None)
    assert again.uploaded == 0 and again.skipped == 3
    (pub / "ghost_trips.parquet").write_bytes(b"PAR1 ghosts, a day more")
    third = core.upload_public(tmp_path, s3, "b", log=lambda _: None)
    assert third.uploaded == 1 and s3.puts == 4


def test_public_copy_reports_a_bad_upload(tmp_path: Path) -> None:
    _public(tmp_path)
    s3 = FakeS3()
    s3.corrupt = True
    res = core.upload_public(tmp_path, s3, "b", log=lambda _: None)
    assert res.failed == 3 and res.uploaded == 0


def test_dry_run_sends_nothing(tmp_path: Path) -> None:
    _public(tmp_path)
    s3 = FakeS3()
    res = core.upload_public(
        tmp_path, s3, "b", dry_run=True, log=lambda _: None
    )
    assert res.uploaded == 3 and s3.puts == 0


def test_replay_keeps_the_newest_days(tmp_path: Path) -> None:
    for d in ["2026-12-05", "2026-12-06", "2026-12-07"]:
        (tmp_path / d).mkdir()
        (tmp_path / d / "08.json").write_text("{}")
        replay.write_index(tmp_path, {"day": d, "hours": [], "bunches": 0})
    assert replay.keep_days(tmp_path, 2) == ["2026-12-05"]
    index = json.loads((tmp_path / "index.json").read_text())
    assert [d["day"] for d in index["days"]] == ["2026-12-07", "2026-12-06"]
    assert not (tmp_path / "2026-12-05").exists()
    assert (tmp_path / "2026-12-06" / "08.json").exists()
    assert replay.keep_days(tmp_path, 0) == []
