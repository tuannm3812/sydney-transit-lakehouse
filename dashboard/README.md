# Dashboard

The public, read-only site for the Phase 3 products (D-044, D-045): the timetable honesty tracker, the bunching radar, the map replay and the data-quality page. It is an [Evidence](https://evidence.dev) project (the open-source framework, pinned in `package.json`) that builds to static files.

## What it reads

Only the public extract, never the gold database or silver:

| Step | Command | Writes |
|---|---|---|
| Gold build | `python -m transit_lakehouse.gold build` | `data/gold/transit.duckdb` |
| Public extract | `python -m transit_lakehouse.gold publish` | `data/gold/public/*.parquet`, the tables listed in `transit_lakehouse/gold/publish.py` |

A build for the site covers complete service days only. The first and last days of a run are partly captured, so build gold ending on the last complete day and publish only the complete days, for example `gold build --vars '{"service_date_from": "2026-11-21", "service_date_to": "2026-11-23"}'` (a day early at the start, incident I-21) then `gold publish --from 2026-11-22 --to 2026-11-23`. Every dated table is cut to those days, the bunching hot spots and the by-hour chart included (they are re-aggregated from `fct_headway` over the window). The quality page is the build's own test run, so it can show a check that failed on the extra first day.
| Map replay | `python -m transit_lakehouse.gold replay --day <Sydney date> --out dashboard/static/replay-map/data` | one JSON per local hour and the day's bunches |

The extract is Parquet because Evidence bundles an older DuckDB than the Python package and cannot open the gold file (D-045).

## Build

```bash
cd dashboard
npm ci
npm run sources        # reads ../data/gold/public/*.parquet
npm run build          # copies the map libraries, then builds to build/
npm run dev            # local preview at http://localhost:3000
```

`npm run sources` runs DuckDB in WebAssembly, which downloads its Parquet extension from `extensions.duckdb.org`. The cloud sessions block that host, so the build there runs in CI; it works on a Mac or a GitHub runner.

## Deploy (Cloudflare Pages, D-084)

The live site is built from real gold only, never from the synthetic CI data. Each morning:

1. **Collector host, cron** (after the nightly gold build): `scripts/dashboard_publish.sh` writes the public extract for the complete days from 29 Nov to yesterday, adds yesterday's map replay, keeps the newest 7 replay days (`REPLAY_DAYS`), and copies `data/gold/public/` to `s3://<bucket>/public/` with the instance role (`python -m transit_lakehouse.offload public`). Only changed files are sent.
2. **GitHub Actions** (`.github/workflows/dashboard-deploy.yml`, 02:00 UTC): fetches the Parquet files and the replay days that `replay/index.json` lists, runs `npm run sources` and `npm run build:strict`, checks the build fits Pages (20,000 files, 25 MiB a file), then deploys `build/` with `wrangler pages deploy`.

Nothing deploys until the repository variable `DASHBOARD_DEPLOY` is `on`. A manual run (Actions, "Run workflow") with it off only builds, which is how to check the real build first.

### One-time setup

| Where | What |
|---|---|
| Cloudflare (free account) | Create the Pages project once: `npx wrangler pages project create sydney-transit-lakehouse --production-branch main`. Make an API token with "Cloudflare Pages: Edit", and note the account id. |
| Stadia Maps (free account) | Add the site's domain (`<project>.pages.dev`, and any custom domain) so the basemap tiles load (D-074). |
| AWS | A read-only key for the site build: `s3:GetObject` on `<bucket>/public/*` and `s3:ListBucket` with prefix `public/`. The host role already has put on the bucket (D-026). |
| GitHub, repository secrets | `DASHBOARD_AWS_ACCESS_KEY_ID`, `DASHBOARD_AWS_SECRET_ACCESS_KEY`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` |
| GitHub, repository variables | `PUBLIC_BUCKET`; `CF_PAGES_PROJECT` if not `sydney-transit-lakehouse`; `DASHBOARD_DEPLOY=on` to go live |
| Collector host | `git pull && docker compose --profile gold build gold && docker compose --profile tools build offload`, one run by hand (`PUBLIC_BUCKET=<bucket> scripts/dashboard_publish.sh`), then the cron line: `(crontab -l; echo '0 1 * * * cd ~/sydney-transit-lakehouse && PUBLIC_BUCKET=<bucket> scripts/dashboard_publish.sh') \| crontab -` |

The publish shares the nightly build's lock and waits up to an hour for it. The replay folder is about 90 MB a day, so 7 days keep the site near 650 MB. Undo: set `DASHBOARD_DEPLOY` off (the site stays at its last deploy) or delete the Pages project; remove the cron line on the host.

## Synthetic data in CI

CI builds the site against the synthetic route in `tests/test_gold_products.py` to check every page compiles. That build is never published: only a build from real gold data is.

## Pages

| Page | Shows | From |
|---|---|---|
| `/` | trips checked, share that ran, never seen and vanished, by mode and service day | `service_days`, `route_honesty`, `bunching_events` |
| `/ghosts` | ghost trips by hour, route and operator, and every ghost trip | `ghost_trips`, `route_honesty` |
| `/bunching` | hot-spot map, bunched share by hour, routes that bunch most, every bunch | `bunching_hotspots`, `bunching_by_hour`, `bunching_events` |
| `/replay` | the map replay (`static/replay-map/index.html`, deck.gl on MapLibre) | replay JSON |
| `/quality` | the last build's checks and trip match by mode | `quality`, `trip_match` |
| `/about` | the data, its licence, the method and its limits | `service_days`, `quality` |

## Colours

Charts use Viridis, set as the default palette and colour scale in `evidence.config.yaml`. A series that is a transport mode uses TfNSW's mode colours instead (Bus `#00B5EF`, Trains `#F6891F`, Metro `#00959A`, Light rail `#EE343F`, Ferries `#5AB031`), the same values as the decks and the poster. Each source query in `sources/transit/` adds `mode_name`, the public name the colours are keyed on.

Wording follows docs/7_data_model.md: "never seen" is a ghost candidate, not proof a trip did not run.
