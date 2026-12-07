---
id: R1-04
title: Redpanda and Spark benchmark day
subtitle: Spark Structured Streaming replayed one real weekday from object storage at real time and flat out, against the light worker on the same instance.
phase: 1
status: Final
verdict: Info
date: 2026-12-07
window: 2 Dec 2026, 00:00 to 24:00 UTC (11:00 2 Dec to 11:00 3 Dec Sydney)
commit: a6144ee with the bench image pins of PR 73 applied by hand
environment: on-demand EC2 m7i-flex.large (2 vCPU, 8 GB), Ubuntu 24.04, Docker Compose; Spark 4.1.4, Iceberg 1.12.0, Redpanda 25.2.10, Java 21, protobuf 6.33.6, gtfs-realtime-bindings 2.2.0
decisions: D-015, D-023, D-041, D-062, D-083
evidence: data-bench/ from the benchmark instance (report-paced.md, report-flat.md, run_day.log, stats-*.jsonl, flat-attempts-diag.md), copied to Mike's Mac; the instance's lakehouse folders were not kept
---

# Redpanda and Spark benchmark day

## Summary

> Spark builds **exactly the same tables** as the light worker on a full real day (672 of 672 table-hours identical, twice), and halves commit latency, but it needs about 6 times the memory and catches up a backlog 4.7 times slower. The light worker stays the production path (D-023, D-083).

- **Spark kept up with the live feed for 24 hours.** p95 broker-to-commit was 8.2 to 19.4 s per feed against the 60 s SLA (section 3.1).
- **Its hourly compaction stalls commits.** Every feed's maximum, 125 to 146 s, falls on an hourly compaction, which took 75 s on average (section 3.1).
- **Flat out, Spark replayed the day in 3.7 hours.** That is 6.5 times real time, but only with batches of 50 snapshots: at 400 and 100 the stream was killed at its 6 GiB limit (section 3.2).
- **The light worker replayed the same day in 47 minutes.** It peaked at 789 MiB under its 900 MiB cap, on one core (section 3.3).
- **Both Spark runs equal the worker's tables.** `worker verify` found 672 of 672 table-hours identical against each (section 3.4).

## Scope and method

The runbook in `docs/13_spark_benchmark.md` ran on a fresh on-demand instance with a read-only role for the raw bucket. It never called TfNSW and never touched the collector host. The day was Tuesday 2 Dec 2026 UTC. All 264 feed-hours and the seed hour were present in object storage (`produce --check`).

```flow
store | Hour tars | 2 Dec, 11 realtime feeds
raw | Redpanda | bench produce, paced or flat out
bronze | bronze.snapshot | Spark Structured Streaming
silver | silver tables | worker's FeedDiffer in Spark state
check | Verify | against worker replay of the same day
```

- **A, paced:** `scripts/bench/run_day.sh` at speed 1, 15 s trigger, 400 snapshots per batch at most.
- **B, flat out:** the same day sent as fast as possible. The first two tries failed (section 3.2). B and C were then run from a copy of `run_day.sh` without run A and with `--max-offsets` passed through, as PR 73 now does.
- **C, worker:** `worker replay` of the same day under the worker's 900 MiB Compose cap, then `worker verify` against A and B.

Two fixes were applied on the instance before run A and are now in PR 73. The bench image pins `gtfs-realtime-bindings` to the worker's 2.2.0, because 3.0.0 needs protobuf 7 and broke the build. `data-bench/` is created before `--check`, which otherwise leaves it owned by root.

Out of scope: the static timetable (the worker keeps it), a multi-node Spark cluster, and the gold layer.

## Results

### Paced run at real time

At a6144ee (D-062). 24.00 h window, 41,245 snapshots in 5,674 micro-batches, 82,724,219 rows (957 rows/s). Batch time p50 / p95 / max: 4.1 s / 6.7 s / 21.4 s. Hourly compaction and expiry: 23 runs, mean 75.1 s, max 126.9 s. The producer's worst lag behind real time was 4.4 s.

| Feed | p50 commit | p95 commit | max commit |
|---|---:|---:|---:|
| `buses_tripupdates` | 10.6 s | 12.4 s | 140.9 s |
| `buses_vehiclepos` | 11.4 s | 14.2 s | 142.8 s |
| `ferries_tripupdates` | 9.0 s | 9.8 s | 125.5 s |
| `ferries_vehiclepos` | 10.0 s | 10.9 s | 126.8 s |
| `lightrail_innerwest_tripupdates` | 12.5 s | 13.4 s | 129.3 s |
| `lightrail_innerwest_vehiclepos` | 14.4 s | 17.2 s | 145.8 s |
| `metro_tripupdates` | 18.5 s | **19.4 s** | 135.3 s |
| `metro_vehiclepos` | 5.4 s | 8.2 s | 136.8 s |
| `service_alerts` | 17.5 s | 18.0 s | 130.2 s |
| `sydneytrains_tripupdates` | 7.9 s | 9.9 s | 138.2 s |
| `sydneytrains_vehiclepos` | 8.4 s | 11.2 s | 139.8 s |

p95 to `ingested_at` ran about 1 s below p95 commit on every feed. Every maximum lines up with an hourly compaction.

### Flat out

| Try | Batch cap | Result | Batches | Snapshots done | Stream peak |
|---|---:|---|---:|---:|---:|
| 1 | 400 | Fail | 8 | 3,176 | 5,989 MiB |
| 2 | 100 | Fail | 79 | 7,694 | 6,138 MiB |
| 3 | 50 | Pass | 864 | 41,245 | 5,751 MiB |

Try 3 ran 3.71 h (21:56 to 01:39 UTC, 6 to 7 Dec), 82,724,219 rows (6,188 rows/s, 6.5 times real time). Batch time p50 / p95 / max: 8.3 s / 14.0 s / 32.2 s. Compaction: 23 runs, mean 31.9 s, max 43.3 s. Row counts per table equal run A's. Its commit latency only measures the backlog and is not compared with the SLA. Tries 1 and 2 were killed by the kernel at the stream's 6 GiB limit. In try 2, memory rose from 3.2 to 4.4 GiB over 60 batches, then jumped to 6.1 GiB while batch time rose from 13 s to 28 s. In flat mode no snapshot expires, since expiry waits 24 h of wall time, but run A also kept every snapshot and held at 4.8 GB, so the batch size is what tipped it over (`flat-attempts-diag.md`).

### Light worker on the same day

`worker replay`: 264 feed-hours, 41,245 files, 44 compactions, the same row counts as both Spark runs. Wall time 2,827 s (47.1 min, about 30 times real time) on one core (mean CPU 94%).

### Same tables

| Comparison | Table-hours | Result |
|---|---:|---|
| Worker replay vs Spark paced | 672 | Identical |
| Worker replay vs Spark flat out | 672 | Identical |

Peak memory by run, from `docker stats` every 30 s:

| Run | *Peak memory* | Mean CPU |
|---|---:|---:|
| Spark stream, paced | 4,809 MB | 40% |
| Spark stream, flat out | 6,030 MB | 80% |
| Redpanda, paced | 916 MB | – |
| **Light worker replay** | **827 MB** | 94% |

```chart
title: Peak memory by run
unit: MB
limit: 900 | worker cap
Spark paced: 4809
Spark flat out: 6030
Worker replay: 827
```

## Findings

- **Spark is correct.** It builds the same rows as the worker on a full real day, at real time and flat out (section 3.4), which confirms the design of D-062: the worker's own `FeedDiffer` runs in Spark's state.
- **Spark buys about half the latency.** Its p95 is 8 to 19 s; the live worker's was within 26.8 s on every feed at its gate (R1-03, D-064). Both meet the 60 s SLA, so the gain is not needed for any product.
- **It costs memory and moving parts.** Spark plus Redpanda need about 5.7 GB against the worker's 0.8 GB, on a box with no room for the collector, and a third service to run. That rules it out on the current collector host (D-023).
- **Catch-up is slower, not faster.** The worker replays a day in 47 minutes; Spark took 3.7 hours, and only after the batch was cut to 50. A backfill such as D-056's stays with the worker.
- **Hourly compaction blocks the stream.** For about a minute an hour nothing commits, so the maximum latency is 2 to 2.5 minutes. A Spark deployment would need compaction outside the stream.

## Limits

- One weekday, one instance size; a weekend or a 16 GB box was not measured.
- The paced run replays recorded files at their fetch times. It does not include the collector's own fetch time, and the worker's latency figure comes from the live host, not this box.
- Peak memory is from 30 s samples, so short spikes may be missed.
- B and C ran from a box-only copy of `run_day.sh` (section 2); PR 73 makes the same changes in the repo.
- Cost: the instance ran about 37 hours at US$0.12 an hour (estimated from launch and finish times), about US$4.50 from the credits.

## Next steps

- Merge PR 73 (bindings pin, flat batch cap of 50, runbook fix).
- Mike terminates the instance and can delete its role, security group and key pair.
- D-015 (long-term host, due before early March 2027) takes this report as its Spark input.
