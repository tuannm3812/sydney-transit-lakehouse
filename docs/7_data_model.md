# 7. Data model and storage plan

*First drafted 2026-11-18; brought up to date 2026-11-29 for main 835b881. Every table and column, with its type, unit, null rule and source field, is in the generated [data dictionary](14_data_dictionary.md). This page explains how the layers fit together.*

## The question the data answers

TfNSW publishes two things about every trip. The **static timetable** says a trip will run and when it is due at each stop: that is the promise. The **realtime feeds** say where the vehicle is and when it is now expected: that is what happened. Every product here is a comparison of the two.

| Product | Question | Built from |
|---|---|---|
| Timetable honesty (ghost buses) | Did each scheduled trip show up in the live feed? | `fct_trip_outcome` → `fct_ghost_trip`, `mart_route_honesty` |
| Bunching radar | Are vehicles on a route arriving in clumps instead of evenly spaced? | `fct_stop_arrival` → `fct_headway` → `fct_bunching_event`, `mart_bunching_hotspot` |
| Route reliability | How often is a route on time, and how late is it? | `mart_route_reliability` |
| Ask the network | Plain-English questions over the gold tables | gold tables, with the dbt docs as the SQL agent's catalogue |

## Sources (what the collector lands)

12 feeds are enabled in `config/feeds.toml` (D-019, D-025). NSW TrainLink is configured but off.

| Mode | Vehicle positions | Trip updates |
|---|---|---|
| Bus (statewide, regional operators included) | 15 s | 30 s |
| Sydney Trains | 15 s | 30 s |
| Metro | 15 s | 30 s |
| Light rail, Inner West line only | 15 s | 30 s |
| Sydney Ferries | 30 s | 30 s |

Plus **service alerts** for every mode every 60 s, and the **static GTFS** timetable every 6 hours as a conditional request, landed only when it changes (D-021; TfNSW publishes about three a day). The 24-hour volume and quota figures are in [docs/reports/quota-24h.md](reports/quota-24h.md) and D-024.

**The join key** between static and realtime is `(trip_id, service day)`. `trip_id` alone repeats every service day. Realtime gives the day as `start_date`, the calendar day the trip runs on, which gold moves back one day for trips timetabled after 24:00. Sydney Trains sends no `start_date`, so gold dates each train run from the timetable (D-059). Vehicles join through the trip descriptor in each position.

## Layers

| Layer | Where | Tables | Written by |
|---|---|---|---|
| Landing | `data/raw/`, `data/manifest/` on the collector host, hourly tars on S3 (D-026) | raw snapshots, poll manifest | collector |
| Bronze | Iceberg, `data/lakehouse/` | `bronze.snapshot` | light worker (D-027) |
| Silver | Iceberg, `data/lakehouse/` | `stop_prediction`, `trip_status`, `vehicle_position`, `alert`, `alert_scope`, nine `timetable_*` tables | light worker (D-027, D-029, D-030) |
| Gold | DuckDB, `data/gold/transit.duckdb` | marts, products, quality tables, `dq_results` | `gold build`, dbt (D-035, D-060) |
| Public | Parquet, `data/gold/public/` | nine dashboard tables | `gold publish` (D-045) |

### Landing: raw, immutable

One gzipped protobuf per changed snapshot under `raw/feed=/date=/hour=` (UTC), plus one manifest line per poll attempt. Raw is the replay source for every later fix, and nothing is parsed or filtered at ingest.

### Bronze: one row per raw file

`bronze.snapshot` records every raw file the worker read, readable or not, with its entity counts, decode errors and the rows it produced. It is the lineage and latency table.

### Silver: one row per fact, changes only

| Table | One row per | Key |
|---|---|---|
| `trip_status` | trip × change, plus a `REMOVED` row when the trip leaves the feed (D-036) | mode, trip_id, start_date |
| `stop_prediction` | trip × stop × change, stored against the trip delay (D-028) | mode, trip_id, start_date, stop_sequence, stop_id |
| `vehicle_position` | vehicle report; implausible ones kept and flagged `quarantined` | mode, vehicle_id, event_ts |
| `alert` | alert version: `new`, `changed`, `removed` (type 2) | alert_id, content_hash |
| `alert_scope` | alert version × affected agency, route, stop or trip | alert_id, content_hash |
| `timetable_version` | landed static zip | version |
| `timetable_agency`, `_route`, `_stop`, `_calendar`, `_calendar_date`, `_trip` | GTFS row × version | version + the GTFS key |
| `timetable_pattern`, `timetable_pattern_stop` | distinct stop pattern (and its stops), stored once (D-029) | pattern_id (+ stop_sequence) |

Realtime tables are partitioned by `obs_date` (the UTC poll date) and `mode`, sorted within each write by mode, trip and stop (or vehicle), zstd Parquet, every column optional. Timetable tables are partitioned by `version`, and the pattern tables by `first_version`. Small files are compacted by closed hour (D-032).

Three encodings need care when reading silver directly, and the dictionary explains each: a stop's prediction at a later moment is its latest row shifted by the trip-delay change since (D-028); `REMOVED` is not a GTFS status (D-036); and a file that failed to decode writes only its bronze row (D-049).

### Gold: small answer tables

| Table | Grain | Holds |
|---|---|---|
| `fct_stop_arrival` | realtime trip × passed stop | scheduled and observed arrival, delay, and whether the time is real (`time_known`, D-054, D-059) |
| `fct_trip_outcome` | scheduled trip × service day | `ran`, `partial`, `cancelled`, `never_seen` or `not_judged`, with confidence and coverage flags (D-038, D-047) |
| `fct_headway` | consecutive vehicles × stop | observed against timetabled gap; bunched under ⅓, overtakes included (D-051) |
| `mart_route_reliability` | route × service day × local hour | outcome counts, on-time share, delay, bunched share |
| `fct_ghost_trip` | judged trip that went `missing` or `vanished` | the honesty tracker's rows (D-045) |
| `mart_route_honesty` | route × service day | ran share and ghost share of judged trips |
| `fct_bunching_event` | pair of vehicles bunched at 3+ stops | the bunching radar's events |
| `mart_bunching_hotspot` | route × direction × stop × day type × hour | bunched share, over every day built |
| `dq_*`, `dq_results` | service day (or poll date) × mode; dbt node × build | the Phase 2 quality bars and every test result |

The per-day tables are replaced one Sydney service day at a time (D-060). The `staging` schema holds dbt's intermediate models and is not for queries.

**"Never seen" is not "did not run".** A vehicle's tracker can fail. A trip is judged only when capture covered it from 10 minutes before its start to 3 hours after its end and its operator had realtime that day, and the confidence level uses the evidence available: other trips on the route reporting, and vehicle positions covering the run. Public wording is "timetable honesty", never "the bus did not run".

## Storage plan

| Stage | Rule | Why |
|---|---|---|
| Collector disk | Raw kept locally for 3 days, then pruned only after S3 holds a verified copy (D-026). Manifests are never pruned. | The 80 GB disk would fill in about 16 days at 4.9 GB a day (D-024) |
| Object storage, raw | Every raw file, one tar per feed-hour in S3 Sydney, moving to Glacier Instant Retrieval after 30 days (docs/8_offload.md) | Replay and audit; about USD 5 a month after three months |
| Iceberg silver and gold | Kept on the collector host; Iceberg on S3 waits for an IAM change (docs/9_phase1.md item 9). The three realtime silver tables keep their newest 14 UTC days (`obs_date`); older days are dropped daily and rebuilt from S3 raw by replay when needed (D-090). Gold keeps every built day. | Stop predictions add about 0.7 GB a weekday; the host had 21 GB free on 11 Dec |
| Raw retention beyond 90 days | Decide once silver is trusted (decisions-log entry) | Raw is the only way to fix a silver bug later |

## Measured since the draft

- **Change share.** Change-only stop predictions with the trip-delay encoding cut bus rows to 55% at the 8 am peak and 63% at 3 am (D-028, docs/reports/worker-dryrun-20261119.md).
- **Timetable republish rate.** About three distinct zips a day (`worker/timetable.py`, D-029).
