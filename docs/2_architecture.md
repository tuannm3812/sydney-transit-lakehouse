# 2. Architecture

*As built, 2026-12-28. The daily schedule, what happens when a step fails and how a change is deployed are in [17_workflow.md](17_workflow.md).*

![Architecture: TfNSW feeds to the live collector, a light worker building bronze and silver Iceberg tables, dbt gold tables and the products](img/architecture.png)

## Phase 0: collector

```
            ┌──────────────── collector (one asyncio process) ───────────────┐
TfNSW  ───► │ per-feed schedule (15 s VP / 30 s TU, 1.5 s stagger)            │
Open Data   │   → global limiter (≤ 1 req/s, D-013)                           │
Hub         │   → GET with "Authorization: apikey …"                          │
            │   → classify: ok | backoff (429/5xx/403 rate) | wait (403 quota)│
            │   → sha256: unchanged? → manifest only                          │
            │             new?       → atomic write .pb + manifest            │
            └─────────────────────────────────────────────────────────────────┘
                     │                                   │
     data/raw/feed=…/date=…/hour=…/*.pb.gz     data/manifest/feed=…/date=…/hour=….jsonl
                                                         │
                               checks capture (SLA, exit 1 on breach)
                               checks quota  (24 h quota + size report)
```

### On-disk layout

- `raw/feed=<feed>/date=YYYY-MM-DD/hour=HH/<YYYYMMDDTHHMMSS.ffffffZ>_<sha12>.pb.gz` holds the exact bytes TfNSW returned, gzip-compressed (D-017), only when they differ from the previous snapshot of that feed.
- `manifest/feed=<feed>/date=YYYY-MM-DD/hour=HH.jsonl` has one line per poll attempt: `fetched_at`, `status`, `outcome` (`new`, `unchanged`, `http_error`, `network_error`), `latency_ms`, `size_bytes`, `sha256`, the feed header timestamp, entity count, the landed path, the error, and the limit-related response headers.
- `_heartbeat` holds the last successful poll time and drives the container healthcheck.

Every manifest field, with its type and unit, is in [14_data_dictionary.md](14_data_dictionary.md). The UTC partitioning is explained in D-006, the dedupe rule in D-009 and the capture definition in D-007.

### Why files first, not a message queue

See D-005. The Phase 0 gate was about the source: can we capture it at 99% within quota? Landed raw files are replayable, so every later layer, the Spark benchmark included, was built and rebuilt from them.

### Archive

Each closed feed-hour is tarred to S3 at 20 past the hour, read back, and pruned from the server after 3 days (D-026, docs/8_offload.md). S3 is the replay source for any rebuild.

## Phase 1: light worker (D-023, D-027)

`python -m transit_lakehouse.worker run --loop 30` (D-061) reads new raw files since each table's watermark, diffs each against the snapshot before it, and commits `bronze.snapshot` and the silver tables to Iceberg (SQLite catalog, warehouse under `data/lakehouse/`). It also compacts closed hours, expires old snapshots and drops days older than 14 from the large silver tables (D-032, D-090). The plan and work items are in docs/9_phase1.md.

## Phase 2: gold marts (D-035)

`python -m transit_lakehouse.gold build` points DuckDB views at each silver table's live Parquet files (listed by PyIceberg), runs dbt into `data/gold/transit.duckdb` and records every test in `gold.dq_results`. The plan and work items are in docs/11_phase2.md.

## Phase 3: products (D-045, D-086)

`python -m transit_lakehouse.gold publish` writes a small public Parquet extract and the daily brief, `gold replay` the map replay (the newest 7 days are kept), and `offload public` copies them to S3. GitHub Actions builds the Evidence site from that copy and deploys it to Cloudflare Pages, so readers never reach the server. The plan is in docs/12_phase3.md and the site setup in dashboard/README.md.

## Phase 4: "ask the network" (D-089)

`python -m transit_lakehouse.analyst` answers plain-English questions with read-only SQL over the same public extract. It is a command-line tool with no public endpoint (docs/15_phase4.md).

## Not in production: Redpanda and Spark (D-023, D-083)

The first plan was collector to Redpanda to Spark Structured Streaming. Both ran once, as a benchmark on 2 Dec's data: the same tables on 672 of 672 table-hours, lower latency, about six times the memory. The light worker stays (docs/13_spark_benchmark.md, R1-04).
