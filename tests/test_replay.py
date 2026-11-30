from __future__ import annotations

import logging
import random
import shutil
from datetime import timedelta
from pathlib import Path

from tests.test_worker import (
    AL_FEED,
    T0,
    TU_FEED,
    VP_FEED,
    alert_entity,
    alerts_bytes,
    tfnsw_bad_entity,
    tu_bytes,
    vp_bytes,
)
from transit_lakehouse.collector.landing import Lander
from transit_lakehouse.offload import core
from transit_lakehouse.worker import replay as rp
from transit_lakehouse.worker.runner import run_once
from transit_lakehouse.worker.tables import open_catalog

FEEDS = [TU_FEED, VP_FEED, AL_FEED]


def _live(root: Path) -> Path:
    """Three hours of three feeds, landed and built like the server."""
    rng = random.Random(11)
    data = root / "live"
    lander = Lander(data)
    delays = {f"T{i}": [0] * 5 for i in range(6)}
    base = int(T0.timestamp())
    for step in range(3 * 12):  # every 5 minutes for 3 hours
        at = T0 + timedelta(minutes=5 * step)
        ts = base + 300 * step
        for trip, ds in delays.items():
            if rng.random() < 0.5:
                delays[trip] = [d + rng.choice([30, -15, 60]) for d in ds]
        lander.land(TU_FEED.name, at, tu_bytes(ts, delays))
        lander.land(
            VP_FEED.name,
            at,
            vp_bytes(ts, {f"v{i}": (ts - i, 10.0) for i in range(4)}),
        )
        ents = [alert_entity("A1", f"v{step // 10}", "R1")]
        if step % 7:
            ents.append(tfnsw_bad_entity("A9"))
        lander.land(AL_FEED.name, at, alerts_bytes(ts, ents))
    run_once(data, open_catalog(data, env={}), FEEDS)
    return data


def _bucket(live: Path, root: Path) -> Path:
    """Tar every hour the way the offload job does."""
    bucket = root / "bucket"
    for part in core.partitions(live):
        if part.kind != "raw":
            continue
        out = bucket / part.key
        out.parent.mkdir(parents=True, exist_ok=True)
        core.build_tar(part, out)
    return bucket


def test_replay_from_tars_matches_live(
    tmp_path: Path, monkeypatch, caplog
) -> None:
    from transit_lakehouse.worker import tables

    # Few kept versions, so a commit through a stale handle would try to
    # delete metadata files that are already gone (server rehearsal,
    # 2026-11-23).
    for props in (tables.METADATA_PROPERTIES, tables.TABLE_PROPERTIES):
        monkeypatch.setitem(props, "write.metadata.previous-versions-max", "2")
    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=3)

    replayed = tmp_path / "replay"
    replayed.mkdir()
    catalog = open_catalog(replayed, env={})
    with caplog.at_level(logging.WARNING, logger="pyiceberg"):
        stats = rp.replay(
            rp.LocalTars(bucket), FEEDS, start, end, replayed, catalog
        )
    assert "Failed to delete" not in caplog.text
    assert stats.hours == 2 * len(FEEDS) and not stats.missing_hours
    # Only the seed snapshot of each feed is left on disk.
    left = list((replayed / "raw").rglob("*.pb.gz"))
    assert len(left) == len(FEEDS)

    compared, diffs = rp.verify(
        open_catalog(live, env={}), catalog, FEEDS, start, end
    )
    assert compared > 0 and diffs == []


def test_verify_catches_a_difference(tmp_path: Path) -> None:
    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=2)
    replayed = tmp_path / "replay"
    replayed.mkdir()
    catalog = open_catalog(replayed, env={})
    # No seed hour: the first file's rows are all written as new, which
    # the live tables (seeded from the hour before) never did.
    later = start + timedelta(hours=-1)
    for feed in FEEDS:
        (
            bucket / f"raw/feed={feed.name}/date={later:%Y-%m-%d}/"
            f"hour={later:%H}.tar"
        ).unlink()
    rp.replay(rp.LocalTars(bucket), FEEDS, start, end, replayed, catalog)
    _, diffs = rp.verify(
        open_catalog(live, env={}), catalog, FEEDS, start, end
    )
    assert {d.table for d in diffs} >= {"silver.stop_prediction"}


def test_replay_seeds_past_a_failed_last_file(tmp_path: Path) -> None:
    """The hour before the window ends in an unreadable file. Replay
    keeps the last readable one as its seed, so it still matches the
    live build, which looks back the same way (D-049)."""
    live = _live(tmp_path)
    hour0 = live / f"raw/feed={TU_FEED.name}/date={T0:%Y-%m-%d}/hour={T0:%H}"
    (hour0 / f"{T0:%Y%m%dT%H}5900.000000Z_badbadbadbad.pb.gz").write_bytes(
        b"not gzip"
    )
    # The live tables were built before the bad file landed; rebuild them
    # with it in place, as the server would have.
    rebuilt = tmp_path / "rebuilt"
    shutil.copytree(live / "raw", rebuilt / "raw")
    run_once(rebuilt, open_catalog(rebuilt, env={}), FEEDS)
    bucket = _bucket(rebuilt, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=2)
    replayed = tmp_path / "replay"
    replayed.mkdir()
    catalog = open_catalog(replayed, env={})
    rp.replay(rp.LocalTars(bucket), FEEDS, start, end, replayed, catalog)
    _, diffs = rp.verify(
        open_catalog(rebuilt, env={}), catalog, FEEDS, start, end
    )
    assert diffs == []


def test_a_missing_hour_stops_the_feed_there(tmp_path: Path) -> None:
    # An hour whose tar is not there (an upload still to come) used to
    # be skipped, and the next hour moved the watermark past it for
    # good (review 2026-11-29, #10).
    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=3)
    gap = start
    (
        bucket / f"raw/feed={TU_FEED.name}/date={gap:%Y-%m-%d}/"
        f"hour={gap:%H}.tar"
    ).unlink()
    replayed = tmp_path / "replay"
    replayed.mkdir()
    catalog = open_catalog(replayed, env={})
    stats = rp.replay(
        rp.LocalTars(bucket), [TU_FEED], start, end, replayed, catalog
    )
    assert stats.missing_hours == [rp._key(TU_FEED.name, gap)]
    assert stats.hours == 0  # the hour after the gap was not built
    # once the tar is there, a rerun fills the gap and matches live
    shutil.rmtree(bucket)
    bucket = _bucket(live, tmp_path)
    stats = rp.replay(
        rp.LocalTars(bucket), [TU_FEED], start, end, replayed, catalog
    )
    assert not stats.missing_hours
    _, diffs = rp.verify(
        open_catalog(live, env={}), catalog, [TU_FEED], start, end
    )
    assert diffs == []


def test_allow_missing_skips_the_hour(tmp_path: Path) -> None:
    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=3)
    (
        bucket / f"raw/feed={TU_FEED.name}/date={start:%Y-%m-%d}/"
        f"hour={start:%H}.tar"
    ).unlink()
    replayed = tmp_path / "replay"
    replayed.mkdir()
    stats = rp.replay(
        rp.LocalTars(bucket),
        [TU_FEED],
        start,
        end,
        replayed,
        open_catalog(replayed, env={}),
        allow_missing=True,
    )
    assert len(stats.missing_hours) == 1 and stats.hours == 1


def test_an_hour_where_nothing_landed_is_skipped(tmp_path: Path) -> None:
    # a frozen feed lands nothing for an hour (I-22): no tar, but the
    # manifest shows the collector polled, so the replay goes on
    import json

    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=1), T0 + timedelta(hours=3)
    gap = f"date={start:%Y-%m-%d}/hour={start:%H}"
    (bucket / f"raw/feed={TU_FEED.name}/{gap}.tar").unlink()
    manifest = bucket / f"manifest/feed={TU_FEED.name}/{gap}.jsonl"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        json.dumps({"feed": TU_FEED.name, "outcome": "unchanged"}) + "\n"
    )
    replayed = tmp_path / "replay"
    replayed.mkdir()
    stats = rp.replay(
        rp.LocalTars(bucket),
        [TU_FEED],
        start,
        end,
        replayed,
        open_catalog(replayed, env={}),
    )
    assert not stats.missing_hours and stats.hours == 1
    assert stats.empty_hours == [rp._key(TU_FEED.name, start)]
    # a manifest that did land a file means the tar is missing: stop
    manifest.write_text(
        json.dumps({"outcome": "new", "path": "raw/x.pb.gz"}) + "\n"
    )
    replayed2 = tmp_path / "replay2"
    replayed2.mkdir()
    stats = rp.replay(
        rp.LocalTars(bucket),
        [TU_FEED],
        start,
        end,
        replayed2,
        open_catalog(replayed2, env={}),
    )
    assert stats.missing_hours and stats.hours == 0


def test_the_seed_is_found_past_a_frozen_hour(
    tmp_path: Path, monkeypatch
) -> None:
    """The hour before the start landed nothing (I-22): the seed comes
    from the hour before that, not from nothing (D-067)."""
    import json

    live = _live(tmp_path)
    bucket = _bucket(live, tmp_path)
    start, end = T0 + timedelta(hours=2), T0 + timedelta(hours=3)
    frozen = T0 + timedelta(hours=1)
    gap = f"date={frozen:%Y-%m-%d}/hour={frozen:%H}"
    (bucket / f"raw/feed={TU_FEED.name}/{gap}.tar").unlink()
    manifest = bucket / f"manifest/feed={TU_FEED.name}/{gap}.jsonl"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({"outcome": "unchanged"}) + "\n")

    def first_emitted(lookback: int) -> int:
        monkeypatch.setattr(rp, "SEED_LOOKBACK_HOURS", lookback)
        out = tmp_path / f"replay-{lookback}"
        out.mkdir()
        catalog = open_catalog(out, env={})
        rp.replay(rp.LocalTars(bucket), [TU_FEED], start, end, out, catalog)
        snap = catalog.load_table("bronze.snapshot").scan().to_arrow()
        first = min(snap.column("fetched_at").to_pylist())
        return next(
            r["rows_emitted"]
            for r in snap.to_pylist()
            if r["fetched_at"] == first
        )

    unseeded = first_emitted(1)
    seeded = first_emitted(24)
    assert seeded < unseeded
