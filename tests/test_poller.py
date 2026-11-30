from __future__ import annotations

import gzip
from datetime import UTC, datetime

import httpx
import respx

from tests.conftest import make_feed_bytes
from transit_lakehouse.collector.config import Feed, Settings
from transit_lakehouse.collector.poller import Collector

NOW = datetime(2026, 11, 16, 3, 0, 5, tzinfo=UTC)


def _collector(settings: Settings) -> Collector:
    client = httpx.AsyncClient(
        headers={"Authorization": f"apikey {settings.api_key}"}
    )
    return Collector(settings, client=client, clock=lambda: NOW)


@respx.mock
async def test_new_then_unchanged(settings: Settings, feed: Feed) -> None:
    body = make_feed_bytes(int(NOW.timestamp()) - 5)
    route = respx.get(feed.url).mock(
        return_value=httpx.Response(200, content=body)
    )
    c = _collector(settings)
    rec1, backoff1 = await c.poll_once(feed)
    rec2, _ = await c.poll_once(feed)
    assert route.calls[0].request.headers["authorization"] == (
        "apikey test-key"
    )
    assert (rec1.outcome, rec2.outcome) == ("new", "unchanged")
    assert backoff1 == 0
    assert rec1.entity_count == 2
    assert rec1.fetched_at == NOW.isoformat()
    landed = list((settings.data_dir / "raw").rglob("*.pb.gz"))
    assert len(landed) == 1
    assert gzip.decompress(landed[0].read_bytes()) == body
    assert rec1.stored_bytes > 0


@respx.mock
async def test_rate_limit_backs_off_without_landing(
    settings: Settings, feed: Feed
) -> None:
    respx.get(feed.url).mock(
        return_value=httpx.Response(
            403, headers={"X-Error-Detail": "Account Over Rate Limit"}
        )
    )
    rec, backoff = await _collector(settings).poll_once(feed)
    assert rec.outcome == "http_error"
    assert rec.headers["x-error-detail"] == "Account Over Rate Limit"
    assert backoff > 0
    assert not (settings.data_dir / "raw").exists()


@respx.mock
async def test_network_error_is_recorded(
    settings: Settings, feed: Feed
) -> None:
    respx.get(feed.url).mock(side_effect=httpx.ConnectTimeout("boom"))
    rec, backoff = await _collector(settings).poll_once(feed)
    assert rec.outcome == "network_error"
    assert rec.status is None
    assert backoff > 0


@respx.mock
async def test_schedule_keeps_cadence_and_stops(settings: Settings) -> None:
    import asyncio

    fast = Feed(
        "fast", "vehicle_positions", "https://api.example.test/f", 0.05
    )
    respx.get(fast.url).mock(
        return_value=httpx.Response(200, content=make_feed_bytes(1))
    )
    c = _collector(settings)
    task = asyncio.create_task(c.run_feed(fast, offset_s=0))
    await asyncio.sleep(0.32)
    c.stop()
    await asyncio.wait_for(task, timeout=1)
    calls = len(respx.calls)
    assert 5 <= calls <= 8  # ~0.32 / 0.05, no bursts


@respx.mock
async def test_static_gtfs_lands_zip_without_parsing(
    settings: Settings,
) -> None:
    static = Feed(
        "static_gtfs", "static_gtfs", "https://example.test/gtfs", 21600
    )
    body = b"PK\x03\x04 not a protobuf"
    respx.get(static.url).mock(return_value=httpx.Response(200, content=body))
    rec, _ = await _collector(settings).poll_once(static)
    assert rec.outcome == "new"
    assert rec.error is None  # no decode_error: zips are not parsed
    assert rec.path and rec.path.endswith(".zip")
    assert (settings.data_dir / rec.path).read_bytes() == body


def _ld(field_no: int, body: bytes) -> bytes:
    """Encode a length-delimited protobuf field (short bodies only)."""
    assert len(body) < 128
    return bytes([field_no << 3 | 2, len(body)]) + body


def test_parse_header_survives_tfnsw_string_in_trip_field_7() -> None:
    from transit_lakehouse.collector.poller import parse_header

    good = make_feed_bytes(1_763_000_000, n_entities=3)
    # FeedEntity{id, alert{informed_entity{trip{field 7 as a string}}}}
    trip = _ld(1, b"t1") + _ld(7, b"135N.817.160")
    bad_entity = _ld(1, b"a1") + _ld(5, _ld(5, _ld(4, trip)))
    payload = good + _ld(2, bad_entity)

    ts, n, err = parse_header(payload)
    assert (ts, n) == (1_763_000_000, 4)
    assert err.startswith("partial_decode")


def test_parse_header_reports_garbage() -> None:
    from transit_lakehouse.collector.poller import parse_header

    ts, n, err = parse_header(b"\xff\xff\xff")
    assert (ts, n) == (None, None)
    assert err.startswith("decode_error")


@respx.mock
async def test_static_gtfs_uses_conditional_get(settings: Settings) -> None:
    static = Feed(
        "static_gtfs", "static_gtfs", "https://example.test/gtfs", 21600
    )
    stamp = "Sun, 16 Nov 2026 17:40:00 GMT"
    route = respx.get(static.url).mock(
        side_effect=[
            httpx.Response(
                200,
                content=b"PK zip",
                headers={"Last-Modified": stamp, "ETag": '"v1"'},
            ),
            httpx.Response(304),
        ]
    )
    c = _collector(settings)
    rec1, _ = await c.poll_once(static)
    rec2, backoff = await c.poll_once(static)
    sent = route.calls[1].request.headers
    assert sent["if-modified-since"] == stamp
    assert sent["if-none-match"] == '"v1"'
    assert (rec1.outcome, rec2.outcome, backoff) == ("new", "unchanged", 0)
    assert rec2.sha256 == rec1.sha256
    assert len(list((settings.data_dir / "raw").rglob("*.zip"))) == 1


@respx.mock
async def test_conditional_validators_survive_restart(
    settings: Settings,
) -> None:
    static = Feed(
        "static_gtfs", "static_gtfs", "https://example.test/gtfs", 21600
    )
    route = respx.get(static.url).mock(
        side_effect=[
            httpx.Response(200, content=b"PK", headers={"ETag": '"v1"'}),
            httpx.Response(304),
        ]
    )
    await _collector(settings).poll_once(static)
    await _collector(settings).poll_once(static)  # fresh process
    assert route.calls[1].request.headers["if-none-match"] == '"v1"'


@respx.mock
async def test_realtime_feeds_send_no_validators(
    settings: Settings, feed: Feed
) -> None:
    route = respx.get(feed.url).mock(
        return_value=httpx.Response(
            200, content=make_feed_bytes(1), headers={"ETag": '"x"'}
        )
    )
    c = _collector(settings)
    await c.poll_once(feed)
    await c.poll_once(feed)
    assert "if-none-match" not in route.calls[1].request.headers


@respx.mock
async def test_not_modified_resets_failure_count(settings: Settings) -> None:
    # Review 2026-11-25 finding 5: 304s on the timetable counted as
    # failures, so the next lone 401 skipped D-031's grace and backed off
    # the full 300 s, and a 503 skipped the exponential ramp.
    from transit_lakehouse.collector.policy import AUTH_BACKOFF_S

    static = Feed(
        "static_gtfs", "static_gtfs", "https://example.test/gtfs", 21600
    )
    respx.get(static.url).mock(
        side_effect=[
            httpx.Response(200, content=b"PK", headers={"ETag": '"v1"'}),
            httpx.Response(304),
            httpx.Response(304),
            httpx.Response(304),
            httpx.Response(401, text="unauthorised"),
            httpx.Response(304),
            httpx.Response(503, text="busy"),
        ]
    )
    c = _collector(settings)
    for _ in range(4):
        await c.poll_once(static)
    rec, backoff = await c.poll_once(static)
    assert rec.status == 401
    assert backoff < AUTH_BACKOFF_S
    await c.poll_once(static)
    rec, backoff = await c.poll_once(static)
    assert rec.status == 503
    assert backoff <= 2.0  # first failure: base backoff, no ramp


@respx.mock
async def test_error_text_never_keeps_the_key(
    settings: Settings, feed: Feed
) -> None:
    # An error body or exception text that quotes the key is stored
    # with the key taken out (D-001; review 2026-11-29, #12).
    from dataclasses import replace

    secret = "CANARY-0123456789abcdef"
    settings = replace(settings, api_key=secret)
    respx.get(feed.url).mock(
        return_value=httpx.Response(401, text=f"bad key apikey {secret}")
    )
    rec, _ = await _collector(settings).poll_once(feed)
    assert secret not in (rec.error or "")
    assert "[redacted]" in rec.error
    respx.get(feed.url).mock(
        side_effect=httpx.LocalProtocolError(
            f"Illegal header value b'apikey {secret}'"
        )
    )
    rec, _ = await _collector(settings).poll_once(feed)
    assert secret not in (rec.error or "")


@respx.mock
async def test_a_key_at_the_cut_or_in_a_header_is_redacted(
    settings: Settings, feed: Feed
) -> None:
    # Second Codex review (D-067): redact before truncating, and in the
    # headers the manifest keeps.
    from dataclasses import replace

    secret = "CANARY-0123456789abcdef"
    settings = replace(settings, api_key=secret)
    body = "x" * (300 - 10) + secret
    respx.get(feed.url).mock(
        return_value=httpx.Response(
            403,
            text=body,
            headers={"X-Error-Detail": f"bad apikey {secret}"},
        )
    )
    rec, _ = await _collector(settings).poll_once(feed)
    assert secret[:10] not in (rec.error or "")
    assert secret not in rec.headers.get("x-error-detail", "")
    assert "[redacted]" in rec.headers["x-error-detail"]
