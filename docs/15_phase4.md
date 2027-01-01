# 15. Phase 4 plan: the launch

*2026-12-10. Draft launch checklist for Mike's review. Decisions it builds on: D-002 and D-014 (analyst, public read-only dashboard), D-015 and D-041 (long-term host before the AWS credits end), D-039 to D-044 (revised plan, launch about 20 Dec), D-086 (Cloudflare Pages).*

Phases 0 to 3 have passed (D-058, D-064, D-082, D-087) and the dashboard is live at https://sydney-transit-lakehouse.pages.dev. Phase 4 turns the project into something a reader can find, use and trust in one sitting: the analyst from the brief, a final pass over the dashboard, the final report, the README, the portfolio card, the demo, and the decks and poster. The host has to stay up through launch and past it.

**Launch bar:** the dashboard, README, final report (R4-01) and portfolio card all tell the same story with numbers that are committed in this repo, and the host has at least 30 days of disk headroom on launch day.

Nothing here changes the collector host without Mike's approval naming the action, the host and the commit.

## Recommended order

| # | When (Sydney) | Item | Owner | Why this order |
|---|---|---|---|---|
| 1 | 11 to 13 Dec | Ops: disk headroom and the open live-gate loose ends | this thread, Mike approves host steps | The disk hits the 10 GB free alert around launch week if nothing changes |
| 2 | 11 to 16 Dec | "Ask the network" analyst and its 30-question eval (CLI, D-089) | this thread | Largest build, and a headline product of the brief |
| 3 | 14 to 16 Dec | Dashboard final pass | dashboard thread or this one | Links the analyst and fixes what a first-time reader trips on |
| 4 | 16 to 18 Dec | README rewrite and the final report R4-01 | this thread | Cite the final numbers; the decks and card quote them |
| 5 | 18 to 19 Dec | Decks and poster final edition | deck threads (they own the published decks) | Only after R4-01's numbers are committed |
| 6 | 19 to 20 Dec | Portfolio card; launch | this thread drafts the card; Mike's site | Last, because it shows everything above |
| 7 | by end of Jan 2027 | Long-term host decision (D-015) | Mike decides | Credits end in early March 2027; not needed for launch |

## 1. Ops before launch

- [x] **Disk.** Measured read-only on 11 Dec 06:44 UTC at 2c7c236: 21 GB free of 77 GB, about 1 GB a day of growth, so the 10 GB alert would fire around 22 Dec. Silver 18 GB (stop predictions 15 GB), raw 16 GB and steady (3-day prune), gold `transit.duckdb` 8.9 GB, Docker build cache 5.8 GB (2.8 GB reclaimable).
- [x] **Silver retention, 14 days (Mike chose it on 11 Dec, D-090).** `run --loop` drops the days of `silver.stop_prediction`, `silver.trip_status` and `silver.vehicle_position` older than 14 days once a UTC day, and expiry then deletes the files. Deploy needs Mike's approval naming the host and commit: rebuild the worker image, preview with `worker retain --dry-run`, restart the worker, and re-measure `df -h` the next day (estimate: about 7 to 8 GB freed, silver then steady at about 9 to 10 GB). Older days are rebuilt from S3 raw by replay if a rebuild or hand-check ever needs them. Optional extra: prune the Docker build cache again (2.8 GB, never `image prune -a`). Deployed 11 Dec 09:39 UTC (506e29f); runs daily in the worker.
- [x] Build-cache prune after each image rebuild in the deploy runbook (`docker builder prune -f`, never `image prune -a`). In docs/6_deployment.md ("Updating an image").
- [x] STATUS still shows the 8 Dec rebuild (I-42, D-088) open; the host reported the live gate green 30 Nov to 8 Dec on 9 Dec. Confirm on the latest `gate.json` and tick it. Done: the live gate passed on 19 Dec, 12 to 18 Dec green (STATUS).
- [x] Weekday peak latency to the committed row (`worker latency` over a Monday 7 to 10 am, STATUS Phase 1), Monday 14 Dec; needs Mike's SSH approval naming the commit. Done: Monday 14 Dec, slowest p95 34.9 s to the committed row, all 11 feeds under 60 s (R4-01, PR 110).
- [x] Alerts and crons checked once more before launch: collector, offload, prune, nightly gold, 01:00 UTC publish, 13:00 Sydney site deploy. Done 19 Dec at b9380ad, read-only: all six collector crons on schedule and a test alert reached Mike's phone. GitHub started the site deploy 6 to 19 h late every day; PR 128 moved it to odd minutes, but on 19 Dec it still ran at 08:28 and 12:44 UTC (open).

## 2. "Ask the network" analyst (D-089)

Product 3 of the brief (D-002). Launch scope (Mike, 10 Dec): a command-line analyst and its eval; no public endpoint. No demo video (Mike, 14 Dec, D-096).

```bash
pip install -e ".[analyst]"
ant auth login            # or set ANTHROPIC_API_KEY
python -m transit_lakehouse.analyst --data <public extract> check   # reference SQL only, no model
python -m transit_lakehouse.analyst --data <public extract> ask "Which bus route had the most ghost trips?" --show-sql
python -m transit_lakehouse.analyst --data <public extract> eval \
    --out docs/reports/analyst-eval-<date>.md --json-out /tmp/analyst-eval.json
```

The eval's data is the public extract of 30 Nov to 6 Dec 2026: `gold publish --from 2026-11-30 --to 2026-12-06`.

- [x] Text-to-SQL over the public gold extract (the same Parquet the dashboard reads), read-only DuckDB, one documented schema prompt generated from the data dictionary, with SQL checked for read-only statements and a row limit.
- [x] 30-question eval run on the real 30 Nov to 6 Dec extract, 11 Dec Sydney: **18 of 30** on the first, strict run (`docs/reports/analyst-eval-20261210.md`); 10 misses were correct top rows returned as top-5 lists, 3 were reference bugs (ties, a zero row, Sydney Trains vs NSW Trains), 1 a rounding miss. After fixing those and asking for answer queries with only the stated rows: **28 of 30** (`analyst-eval-20261210-rerun.md`), about USD 0.60 a run. Quote both: the second score follows changes made after seeing the first. Both runs graded q20, q23 and q24 on tables that cover the whole published extract (q24's answer spoke of eight weekdays), not just the week.
- [x] Codex review of PR 90, 11 Dec (`docs/reviews/2026-12-11-codex-review.md`): 7 Important, 2 Minor, none Critical; all fixed except result memory, which is documented (CLI only). The fixes change the grader, the answer tool (a `status` field), the prompt and q10, q19, q20, q23, q24, q28, so the next run is a third score, not a comparison with either earlier one.
- [x] Third run on the fixed setup, 11 Dec Sydney at 772333a: **30 of 30** execution match, about USD 0.59 (`docs/reports/analyst-eval-20261211.md`). Quote all three: 18 (strict first run), 28 (after fixing reference bugs), 30 (after the Codex review fixes). The 30 questions were tuned against, so a fresh held-out set would be the honest next measure.
- [x] The eval design: questions a rider, planner or journalist would ask, each with a hand-written reference SQL and expected answer on a fixed set of days; score execution match (the answer query's result, not its prose) and report failures by kind.
- [x] Where it runs at launch: CLI only (D-089; no demo video, D-096).
- [x] Eval results in R4-01, and the analyst on the dashboard's About page and in the README.

## 3. Dashboard final pass

- [x] Read every page as a first-time visitor on desktop and phone, light and dark; fix the phone table overflow (left from PR 47). Done 19 Dec at 390 and 1440 px: all 10 pages load, nothing overflows; fixes in PR 129 (not-found page, phone table hint, story menu, hour labels). Live and rechecked 20 Dec. The site has no dark mode (it stays light whatever the device setting), so this was light only.
- [ ] Every number on a page matches the gold tables and R2-02, R3-02; the About page states the data window, the D-037 allowance and the known gaps (light rail arrivals O-04, trains under the agreement minimum D-080).
- [x] Link the analyst's README section, the repo, the final report and the data dictionary (About, "How it is built").
- [ ] Stale replay days in S3 (the host role has no delete): Mike removes them or they stay listed as known.
- [x] Daily brief page `/brief`: the newest service day written up from fixed templates, with an archive of every day (D-091). Live since PR 96 (12 Dec).
- [x] Page weight and first load on a phone connection; the DuckDB-WASM redirect from jsDelivr (PR 85) still works. 20 Dec, at 1.6 Mbit/s and 150 ms with an empty cache: Overview numbers in 1.5 s, Ghost trips about 19 s, Bunching about 52 s (fully loaded about 86 s), and Map replay keeps loading positions for minutes. A data page's first visit is about 3.5 MB plus the 5.2 MB DuckDB engine (cached for a year). The engine redirect to jsDelivr (`@duckdb/duckdb-wasm@1.32.0`) works: 302, then served in 0.3 s. Lighter Bunching and replay pages after launch.

## 4. README and final report

- [x] README rewritten from "Phase 0 in progress" to the finished project: what it is, the live link, the architecture, the results in five lines, how to run it, the repository map with every package, and the cost.
- [x] **R4-01, final project report**, following the report standard (`docs/reports/README.md`, front block, `--check`, PDF): what was built, each gate and its evidence (R0-02, R1-03, R1-04, R2-02, R3-02), the analyst eval, the incidents and what they taught (docs/10), real cost to date from the AWS bill, what breaks at 10x, and what is left.
- [x] STATUS.md gets a Phase 4 section; this file's checklist is ticked as items land.

## 5. Decks and poster

Owned by the deck threads (AGENTS.md, parallel-thread rules). This thread sends them the R4-01 numbers once committed; it does not republish a deck.

- [x] Presentation deck: v120 (31 Dec), 38 slides, R4-01 results, no demo video (D-096), PDF built on the Mac kit.
- [x] Progress deck: v52 (29 Dec), Phase 4 launch-ready, results to 28 Dec.
- [x] Tools deck: v5 (29 Dec), live screenshots of the final site, the daily brief and Punctuality.
- [x] Workflow: the as-built architecture diagram and the daily run, [17_workflow.md](17_workflow.md) (28 Dec).
- [ ] Poster: the overall project edition refreshed with the final results. Final edition built 28 Dec, waiting for Mike's sign-off.

## 6. Portfolio card and launch

- [x] Portfolio card for tuannm3812.github.io: title, one-line pitch, three results, links (live dashboard, repo, report). Drafted here; the site repo is Mike's. Card text: [docs/16_portfolio_card.md](16_portfolio_card.md), ready 19 Dec (PR 130), with a 1200 × 630 screenshot. Posting it is Mike's.
- [x] Launch post text (LinkedIn or similar), if Mike wants one. Drafted 19 Dec; continues in its own thread.

## 7. After launch: the long-term host (D-015, D-041)

Open: Mike decides by mid-January 2027. Priced on 27 Dec 2026 (AUD at USD 1 = AUD 1.54 and EUR 1 = USD 1.07, before tax):

| Option | Cost a month | Server | Catch |
|---|---|---|---|
| AWS, paid plan (stay) | about USD 35 (AUD 54) | 2 vCPU, 2 GB, 80 GB, Sydney | Nearly twice the AUD 30 budget |
| Hetzner CX33 | about EUR 16 (AUD 26) | 4 vCPU, 8 GB, 80 GB, Germany or Finland | Price trackers list it as not orderable; needs an order test |
| Hetzner CPX22 | about EUR 24 (AUD 40) | 2 vCPU, 4 GB, 80 GB, Helsinki | Saves AUD 14 for the same migration risk |

- The Hetzner figures are the server, one IPv4 address and 1 TB of Object Storage, from [CostSignal](https://costsignal.org/providers/hetzner/pricing), [CloudTally](https://cloudtally.eu/hetzner-cloud-prices) and [Hetzner Object Storage](https://www.hetzner.com/storage/object-storage/pricing/). Hetzner raised prices twice in 2026, so the earlier estimate of about AUD 7 a month (D-015, R4-01) no longer holds.
- The AWS figure is an estimate from the November bill (USD 14.86 for 14 days) and list prices. December ran higher because of the one-off Spark benchmark server.
- USD 59.95 of the USD 120 of credits were left on 1 Jan 2027 (10:27 UTC, AWS `freetier get-account-plan-state`, read-only), against USD 82.42 on 13 Dec. So AWS has cost about USD 60 in all, and USD 22.47 in those 19 days, about USD 1.18 a day or USD 36 a month. At that rate the credits last until about 20 February 2027. The earlier date of about 25 January (R4-01) used December's rate, which included the Spark benchmark server. The free plan itself ends on 17 May 2027. A free-plan account closes when its credits run out, so upgrading to the paid plan comes first in either case.
- A third way out is to stop collecting after the capstone: the dashboard on Cloudflare Pages keeps serving the last published data at no cost.
