# 12. Phase 3 plan: the headline products

*2026-11-24. Decisions: D-042 (start now, on replayed S3 hours), D-044 (Evidence), D-045 (product design), D-046 (gate pass mark).*

Phase 3 turns the gold marts into the two headline products of the brief (D-003), a map replay and a public dashboard. It is built in the cloud on raw hours replayed from S3 while the Phase 0 gate runs (D-042), on the same code path the live worker uses. Nothing here touches the collector host.

**Gate (from the plan, bar by D-046):** 20 flagged ghost trips hand-checked against the raw positions, on backfilled history. It passes when at least 18 of the 20 flags hold up and none is a `pipeline_miss`.

## How it runs

```bash
pip install -e ".[gold]"
python -m transit_lakehouse.gold build                      # adds the Phase 3 models
python -m transit_lakehouse.gold handcheck --service-date 2026-11-24
python -m transit_lakehouse.gold publish                    # dashboard extract
python -m transit_lakehouse.gold replay --day 2026-11-24 \
    --out dashboard/static/replay-map/data
cd dashboard && npm ci && npm run sources && npm run build  # dashboard/README.md
```

## Products

| Product | Built from | One row per | Notes |
|---|---|---|---|
| Ghost trip tracker | `fct_ghost_trip` | judged trip that was never seen (`missing`) or left the feed early (`vanished`) | operators with realtime that day only (D-038); confidence from `fct_trip_outcome` |
| Route honesty | `mart_route_honesty` | route x service day | ran, missing and vanished shares of judged trips |
| Bunching radar: bunches | `fct_bunching_event` | pair of consecutive vehicles bunched at 3 or more stops | `bunch_min_stops` (D-045); overtakes count, pair in timetable order (D-051) |
| Bunching radar: hot spots | `mart_bunching_hotspot` | route x direction x stop x day type x local hour | stop name and position from the day's timetable; the map shows stop-hours with 3 or more gaps, the by-hour chart every gap (`bunching_by_hour`, D-051) |
| Hand-check sheet | `gold handcheck` | sampled ghost trip | raw snapshots searched for the trip id; evidence and an automatic reading; a person writes the verdict |
| Map replay | `gold replay`, `dashboard/static/replay-map/` | Sydney hour | positions every 30 s per vehicle and trip; bunched pairs drawn larger |
| Dashboard | `gold publish`, `dashboard/` | page | Evidence, static, read-only; reads only the public Parquet extract |

## The hand-check

`gold handcheck` draws a seeded sample of `fct_ghost_trip` for one service day, spread over kind (missing first), confidence and mode, so nobody picks the trips. For each one it collects:

1. **Raw**: every landed trip-update and vehicle-position file of the trip's mode from 30 minutes before its start to 30 minutes after its end, decompressed and searched for the trip id as bytes. This does not use the worker's decoder, so it catches a trip the pipeline lost.
2. **Silver, any date**: rows with the trip id under any `start_date` inside the trip's window, which catches a start-date mismatch. Bus trip ids repeat every day a trip runs, so rows of another day's run do not count (R3-01).
3. **Untracked vehicles** (missing trips): vehicles with no trip within 300 m of the first stop within 10 minutes of the start.
4. **Alerts** naming the trip or its route, and the number of other trips of the route seen that day.

On backfilled history the prune (D-026) has deleted most raw files of the window from the host. With `--bucket` (default `OFFLOAD_BUCKET`), a file that is not on disk is read from its hour tar in object storage: each tar is fetched once into a temporary folder (or `--scratch`) and read in place, and dropped once the check has moved past its hour. Nothing is unpacked into `data/raw`, so the live worker and the prune never see these files. A file listed in bronze but in no tar still counts as missing. On the host it runs with the instance role, while no gold build runs. Several service days can be given; they are sampled as one pool, for a quiet day with fewer than 20 ghosts (28 Nov 2026 had 18 after D-085):

```bash
docker compose --profile gold run --rm gold handcheck \
    --service-date 2026-11-27 2026-11-28 \
    --bucket sydney-transit-lakehouse-raw-7342
```

The automatic reading is one of `pipeline_miss`, `raw_incomplete`, `start_date_mismatch`, `alert_explains`, `untracked_vehicle`, `consistent_ghost`, `consistent_vanish` or `no_raw`. `raw_incomplete` means some raw files of the window are neither on disk nor in their hour tar (or `--bucket` was not given): rerun with `--bucket` before a verdict. A raw hit must be the trip's own id in a trip update or vehicle, and only alerts still in the feed during the trip count (D-052). The person checking confirms or overrules each row in the sheet's verdict column, and the Phase 3 report quotes the agreement.

## Work items

| # | Item | Status | Waits for |
|---|---|---|---|
| 1 | Ghost trip tracker and route honesty marts | built, tested on a synthetic route | real hours |
| 2 | Bunches and hot spots | built, tested on a synthetic route | real hours |
| 3 | Hand-check sheet with raw search | built | real hours; the gate run on backfilled history |
| 4 | Map replay export and viewer | built; viewer checked in a headless browser | real hours |
| 5 | Evidence dashboard: overview, ghosts, bunching, replay, quality | pages written; CI builds them | real hours |
| 6 | Run on about 2 days of S3 hours (R3-01, interim) | done 2026-11-24: 22 and 23 Nov; three rules fixed (D-047) | Mike's verdicts on the two hand-check sheets |
| 7 | Live radar: bunches forming now, from the latest trip updates | planned | the worker live on the host |
| 8 | Hosting the dashboard (static host, free tier) and the portfolio link | host chosen: Cloudflare Pages (D-086); nightly publish and deploy workflow written, deploy off | Mike's Cloudflare and Stadia accounts, the S3 copy on the host, then the first deploy |
| 9 | Hand-check of 20 trips on backfilled history (the gate) | **passed 2026-12-09:** 20 of 20 hold, 0 pipeline miss, on 27 and 28 Nov at 7354b15 after I-41 and D-085 (D-087, R3-02) | none |

## Open risks

- **Two days are not a pattern.** Ghost shares and hot spots need weeks to rank routes fairly; the dashboard shows how many trips and gaps each figure rests on.
- **Realtime route ids differ from the timetable's for buses** (Phase 2 finding), so every product joins on `trip_id` and `start_date` and takes route names from the timetable.
- **Basemap tiles** come from Stadia Maps' free tier (D-074), authorised by the site's domain. The domain must be added to Mike's Stadia account before the site goes live, or the maps load without a basemap.
- **The replay files are large.** A full day of every mode at 30 s is tens of MB; the viewer loads one hour at a time, and the step can be raised.
