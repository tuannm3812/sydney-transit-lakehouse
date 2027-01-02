# Sydney Transit Lakehouse

A live lakehouse built on Transport for NSW's GTFS-realtime feeds. Since 17 Nov 2026 it has polled every bus, train, metro, light rail and ferry feed in Sydney, built Apache Iceberg tables from what it heard, and turned them into two products:

- a **ghost trip tracker** for timetable honesty: scheduled trips that never showed up in the realtime feed, each with a confidence level. "Never seen" is not proof that a bus did not run, so the public wording is timetable honesty;
- a **bunching radar**: vehicles on the same route arriving in clumps, by route, stop and hour.

It runs on real live data only, never on a historical dump standing in for streaming.

**Live dashboard: <https://sydney-transit-lakehouse.pages.dev>**, rebuilt every day from the newest complete service day.

## Architecture

![Architecture: TfNSW feeds to the live collector, a light worker building bronze and silver Iceberg tables, dbt gold tables and the products](docs/img/architecture.png)

| Stage | What it does |
|---|---|
| **TfNSW Open Data** | Vehicle positions every 15 s (ferries 30 s), trip updates every 30 s, Service Alerts every 60 s, and the static timetable checked every 6 h, on 12 feeds (D-025). GTFS-realtime protobuf, under a 60,000-call daily quota. |
| **Collector** | Python on AWS EC2 in Sydney (t3.small, Docker Compose). Stamps the fetch time, skips unchanged snapshots by sha256, keeps to about 1 request a second with backoff on 429, 503 and TfNSW's 403s, and lands gzipped raw protobuf by feed, date and hour. Every attempt, failures included, goes in a manifest, which is what capture is measured against (D-007). |
| **Object storage** | Each closed feed-hour is tarred to S3 in Sydney, verified, and pruned from the host after 3 days (D-026). It is the replay source for any rebuild. |
| **Bronze and silver** | A light always-on worker (PyIceberg, about 900 MB) turns new raw files into Iceberg tables every 30 s: the snapshots, vehicle positions, stop predictions written only when they change, trip status, alerts, and one version per published timetable (D-023, D-027, D-061). It compacts closed hours, expires old snapshots, and keeps 14 days of the large realtime tables on the host (D-032, D-063, D-090). |
| **Gold** | dbt on DuckDB, built nightly one Sydney service day at a time (D-035, D-060): trip outcomes (ran, cancelled, partial or never seen, with a confidence level), ghost trips, headways and bunching, prediction error, and quality tables. Every model and test result is recorded. |
| **Products** | The public [Evidence](https://evidence.dev) dashboard on Cloudflare Pages (D-086), with ghost trips, bunching, punctuality, a daily brief and a map replay of the newest 7 days; and "ask the network", a command-line analyst that answers questions in plain English with SQL over the dashboard's own public extract (D-089). |

Redpanda and Spark Structured Streaming were run on the same feeds as a one-day benchmark. Spark built exactly the same tables, with lower latency but six to seven times the memory, so the light worker stays in production (D-083, R1-04).

How a normal day runs, from the 10:30 am gold build to the live site at about 12:25 pm, and what happens when a step fails, is in [docs/17_workflow.md](docs/17_workflow.md):

![One day of the pipeline: what runs all day, the once-a-day chain, and what happens when a step fails](docs/img/daily-workflow.png)

The data model is in [docs/7_data_model.md](docs/7_data_model.md), every table and column in [docs/14_data_dictionary.md](docs/14_data_dictionary.md), the on-disk layout in [docs/2_architecture.md](docs/2_architecture.md), and the dated reasoning behind each choice in [docs/3_decisions.md](docs/3_decisions.md).

## Status

**Launch-ready since 19 Dec 2026.** Phases 0 to 3 have passed, and the live quality gate passed on 19 Dec; it stayed green to 26 Dec, went red on 27 Dec after a TfNSW fault, and has been green again since 28 Dec (read after the 30 Dec build). The one open decision is the long-term host, due by mid-January 2027. Each phase gate has a report in [docs/reports/](docs/reports/README.md):

| Phase | Gate | Result |
|---|---|---|
| 0. Collect | 7 days at ≥ 99% capture on every feed | Passed 28 Nov: lowest feed 99.84% ([R0-02](docs/reports/phase0-gate-20261128.md)) |
| 1. Build the lakehouse | A replayed day matches the live tables; p95 fetch-to-row within 60 s | Passed 29 Nov: 672 of 672 table-hours identical, slowest p95 26.8 s ([R1-03](docs/reports/phase1-gate-pass-20261129.md)) |
| 2. Gold and quality | 7 service days with the quality checks green | Passed 7 Dec: 30 Nov to 6 Dec ([R2-02](docs/reports/phase2-gate-20261207.md)) |
| 3. Products | 20 sampled ghost trips hold up against the raw snapshots | Passed 9 Dec: 20 of 20, no pipeline miss ([R3-02](docs/reports/phase3-gate-20261209.md)) |

The final report, with the results over 30 Nov to 10 Dec and the cost to date, is [R4-01](docs/reports/final-report-20261214.md). The launch checklist is [docs/15_phase4.md](docs/15_phase4.md), the running checklist [STATUS.md](STATUS.md), and every incident with its fix [docs/10_incidents.md](docs/10_incidents.md).

## Ask the network

```bash
pip install -e ".[analyst]"
python -m transit_lakehouse.analyst ask "Which bus route had the most ghost trips last week?" \
    --data data/gold/public
```

The analyst (Claude, `claude-opus-5-5`) writes DuckDB SQL against the public extract only, loaded into a locked in-memory database: one SELECT per call, at most 200 rows and 20 s a query. Its answer always comes with the query behind it. On a 30-question eval over 30 Nov to 6 Dec 2026, graded by whether its query returns the reference result, it scored 18 of 30 on the first strict run, 28 of 30 after fixing reference bugs and the answer-query rule, and 30 of 30 after an external review's fixes ([eval reports](docs/reports/analyst-eval-20261211.md)). The questions were tuned against, so a fresh held-out set is the honest next measure.

## Quick start

```bash
cp .env.example .env               # then add your TfNSW key, see docs/5_api_token_setup.md
docker compose up -d collector     # polls, dedupes and lands snapshots in ./data
docker compose --profile worker up -d worker   # builds bronze and silver every 30 s

# Capture and freshness against the SLA (exit 1 on a breach)
docker compose run --rm checks capture --window 1h

# Gold for one Sydney service day, then its quality results
docker compose --profile gold run --rm gold build --day 2026-12-10
docker compose --profile gold run --rm gold dq
```

Without Docker, use Python 3.12 or later (macOS's `python3` is 3.9):

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
set -a; source .env; set +a
python -m transit_lakehouse.collector --check-config   # quota projection, no requests
python -m transit_lakehouse.collector
```

Deployment, the nightly gold and publish crons, and the S3 setup are in [docs/6_deployment.md](docs/6_deployment.md) and [docs/8_offload.md](docs/8_offload.md). The dashboard build is in [dashboard/README.md](dashboard/README.md).

## Repository map

- `src/transit_lakehouse/collector/`: config, backoff policy, poller and landing
- `src/transit_lakehouse/checks/`: capture and freshness checks, quota report, live alerts
- `src/transit_lakehouse/offload/`: hourly upload of closed raw hours to S3 and pruning of verified local copies
- `src/transit_lakehouse/worker/`: bronze and silver Iceberg tables, compaction, expiry, retention, replay and verify
- `src/transit_lakehouse/gold/`: the dbt project, quality gate, hand-check, public extract and map replay
- `src/transit_lakehouse/analyst/`: "ask the network" and its eval
- `src/transit_lakehouse/bench/`: the Redpanda and Spark benchmark
- `dashboard/`: the Evidence site
- `website/`: the one-page results website (D-104), from the UTS deck kit's starter; `python -m transit_lakehouse.website` writes its numbers from the committed reports
- `decks/`: the presentation, progress and tools decks, source and PDF
- `config/feeds.toml`: which feeds are polled and how often
- `docs/`: brief, architecture, workflow, decisions, phase plans, data model and dictionary, incidents, reports and reviews

## Data licence

TfNSW open data is published under CC BY 4.0. Source: Transport for NSW. Map tiles © Stadia Maps, © OpenMapTiles, © OpenStreetMap contributors.
