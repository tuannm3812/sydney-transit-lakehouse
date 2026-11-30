---
id: R1-03
title: Phase 1 replay, verify and latency gate rerun
subtitle: The Phase 1 gate check run again on the collector host after the memory, loop and maintenance fixes, on the same replay day as the first try.
phase: 1
status: Final
verdict: Pass
date: 2026-11-29
window: 28 Nov 2026 00:00 to 29 Nov 2026 00:00 UTC (replay and verify); 29 Nov 11:30 to 13:07 UTC (latency)
commit: d16ed73
environment: AWS EC2 t3.small in ap-southeast-2 (Sydney), Docker Compose, deployed worker image at d16ed73, 650 MB cap for the check's containers
decisions: D-023, D-027, D-061, D-063, D-064
evidence: gate-check run notes on the collector host (cleaned up after the run); R1-02 (docs/reports/phase1-gate-20261129.md) for the first try; docs/10_incidents.md (I-24, I-25)
---

# Phase 1 replay, verify and latency gate rerun

## Summary

> The gate **passed**: the full day replayed from object storage matched the live tables on all 672 table-hours, and every feed's rows were stamped within 60 s of fetch at p95, the slowest at 26.8 s. The stamp is taken just before the commits, so commit time is not in that figure (see Limits). This supersedes the verdict of R1-02.

- **The replay of 28 Nov finished inside the 650 MB cap**, peak 562 MB, in 42 min 56 s (section 3.1).
- **Verify found 672 of 672 table-hours identical** across all 11 realtime feeds (section 3.2).
- **`buses_tripupdates` p95 fell from 62.0 s to 22.3 s** at the 30 s loop (section 3.3).
- **Hourly maintenance no longer stops loading**: the longest gap between passes was 42 s, against about 6 minutes before D-063 (section 3.4).

## Scope and method

The same three checks as R1-02, at the deployed commit d16ed73, with the live collector and worker running alongside and never stopped.

```flow
store | Hour tars | object storage, 28 Nov UTC
silver | Scratch lakehouse | worker replay, 650 MB cap
check | Verify | 11 feeds against the live tables
bronze | bronze.snapshot | live worker, worker latency
```

| Check | Command | Ran (UTC) |
|---|---|---|
| Replay | `worker replay --bucket … --exclude-feed static_gtfs --start 2026-11-28T00 --end 2026-11-29T00` | 12:14:08 to 12:57:04 |
| Verify | `worker verify --other /data`, one `--feed` per realtime feed, 28 Nov 00 to 24 | 12:57:30 to 13:07:19 |
| Latency | `worker latency --start 2026-11-29T11:30 --end 2026-11-29T13:07` | 13:07 |

The worker was deployed at d16ed73 at 11:22:56 UTC. The latency window starts after its one-off catch-up expiry at 11:26. The static timetable is out of scope, as in R1-02.

## Results

### Replay

At d16ed73 (D-061, D-063), 11 realtime feeds, one CPU, memory sampled every 5 s.

| Measure | Value |
|---|---:|
| Feed-hours replayed | 250 |
| Raw files | 37,361 |
| Stop predictions written | 40,004,787 |
| Maintenance passes | 42 |
| **Peak memory** | **562 MB** |
| Host memory available, lowest | 560 MB |
| Run time | 42 min 56 s |

The 14 feed-hours with no tar are the frozen overnight hours found in R1-02: `buses_*` hours 15 and 16, `metro_*` hours 14 and 17 to 20 UTC. So 11 × 24 − 14 = 250.

### Verify

At d16ed73, both lakehouses read-only, 650 MB cap.

| Feeds | Table-hours | Differ | Result |
|---|---:|---:|---|
| All 11 realtime feeds | 672 | 0 | Identical |

It ran for 589 s, with a peak of 185 MB.

### Latency

At d16ed73 with `run --loop 30`, 29 Nov 11:30 to 13:07 UTC, `worker latency` exit 0.

| Feed | Files | p50 | *p95* | Max | Within 60 s |
|---|---:|---:|---:|---:|---|
| `lightrail_innerwest_vehiclepos` | 388 | 25.1 s | **26.8 s** | 40.4 s | Yes |
| `buses_vehiclepos` | 388 | 22.2 s | 23.8 s | 37.4 s | Yes |
| `buses_tripupdates` | 194 | 22.1 s | 22.3 s | 35.9 s | Yes |
| `sydneytrains_vehiclepos` | 388 | 19.3 s | 20.8 s | 34.3 s | Yes |
| `sydneytrains_tripupdates` | 194 | 19.1 s | 19.3 s | 32.9 s | Yes |
| `metro_vehiclepos` | 388 | 16.2 s | 17.8 s | 31.4 s | Yes |
| `metro_tripupdates` | 194 | 16.2 s | 16.4 s | 29.9 s | Yes |
| `service_alerts` | 63 | 14.6 s | 14.8 s | 28.3 s | Yes |
| `lightrail_innerwest_tripupdates` | 194 | 10.2 s | 10.4 s | 23.9 s | Yes |
| `ferries_vehiclepos` | 194 | 7.7 s | 7.9 s | 21.4 s | Yes |
| `ferries_tripupdates` | 194 | 6.6 s | 6.8 s | 20.3 s | Yes |

p50 and p95 sit close together, because each feed's polls land at a steady offset from the worker's 30 s passes. The worst case is now one loop plus a pass, not an hour's maintenance.

```chart
title: Bus trip updates p95 fetch to row
unit: s
limit: 60 | SLA
Bus, loop 60 s (R1-02): 62.0
Bus, loop 30 s: 22.3
```

### Worker maintenance

The live worker over the latency window, from its own log.

| Hour (UTC) | Compaction slices | Files merged | Expired snapshots | Done at |
|---|---:|---:|---:|---|
| 12:00 | 5 | 1,875 | 173 | 12:02:12 |
| 13:00 | 7 | 2,251 | 502 | 13:03:44 |
| All | 12 | 4,126 | 675 | |

There were 195 passes in the window. The longest gap between two passes was 42 s, around the 13:03 expiry, and no other gap was over 40 s. After ffe93ea the same step stopped loading for about 6 minutes (I-25).

## Findings

- **The replay is deterministic and fits the host.** 672 of 672 table-hours matched, and the replay peaked at 562 MB under a 650 MB cap next to the live worker. R1-02 was killed at 605 MB (sections 3.1 and 3.2, D-061).
- **The loop sets the latency, and 30 s leaves wide headroom.** The slowest feed's p95 was 26.8 s against a 60 s SLA (section 3.3, D-061).
- **Maintenance now fits between passes.** Compaction ran as slices on consecutive passes, and expiry read only what it expired (section 3.4, D-063).
- **The check did not disturb live capture.** The collector logged no non-200 responses on any realtime feed from 12:13 to 13:08 UTC. Its longest gaps were the normal cadence: 15 s, 30 s and 60 s.

## Limits

- **The latency window is short and off-peak.** It covers 1.6 hours on a Sunday night in Sydney, not a weekday morning peak, when bus trip-update passes are largest.
- **The latency is measured to `ingested_at`, not to the committed row.** `ingested_at` is stamped just before each pass's commits, so the time to a committed row is the figure above plus that pass's commit time, which this run did not record. Passes start every 30 s and no gap between them was over 42 s, so commits did not take the 33 s of headroom on most passes, but that is an inference, not a measurement (external review 2026-11-29). The worker now logs each pass's stamp-to-last-commit time; the weekday peak run reports it.
- **The replay day is the one R1-02 used.** A second day was not replayed.

## Next steps

- **Gate recorded** as D-064 and ticked in STATUS.md; R1-02 is marked Superseded.
- **Measure a weekday peak, to the committed row.** Run `worker latency` over 29 Nov 20:00 to 23:00 UTC (Monday 30 Nov, 7 to 10 am Sydney), and add each pass's duration from the worker log (`run: … in N s`), an upper bound on its stamp-to-commit time; report p95 plus the longest pass. It is read-only, but it still needs Mike's SSH approval naming the commit.
- **Phase 2 gate** (D-039, D-057): the gold build and its 7-day quality clock start on the live worker, once Mike turns the nightly gold build on.
