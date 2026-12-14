# 15. Phase 4 plan: the launch

*2026-12-10. Draft launch checklist for Mike's review. Decisions it builds on: D-002 and D-014 (analyst, public read-only dashboard), D-015 and D-041 (long-term host before the AWS credits end), D-039 to D-044 (revised plan, launch about 20 Dec), D-086 (Cloudflare Pages).*

Phases 0 to 3 have passed (D-058, D-064, D-082, D-087) and the dashboard is live at https://sydney-transit-lakehouse.pages.dev. Phase 4 turns the project into something a reader can find, use and trust in one sitting: the analyst from the brief, a final pass over the dashboard, the final report, the README, the portfolio card, the demo, and the decks and poster. The host has to stay up through launch and past it.

**Launch bar:** the dashboard, README, final report (R4-01), portfolio card and demo all tell the same story with numbers that are committed in this repo, and the host has at least 30 days of disk headroom on launch day.

Nothing here changes the collector host without Mike's approval naming the action, the host and the commit.

## Recommended order

| # | When (Sydney) | Item | Owner | Why this order |
|---|---|---|---|---|
| 1 | 11 to 13 Dec | Ops: disk headroom and the open live-gate loose ends | this thread, Mike approves host steps | The disk hits the 10 GB free alert around launch week if nothing changes |
| 2 | 11 to 16 Dec | "Ask the network" analyst and its 30-question eval (CLI and demo, D-089) | this thread | Largest build, and a headline product of the brief |
| 3 | 14 to 16 Dec | Dashboard final pass | dashboard thread or this one | Links the analyst and fixes what a first-time reader trips on |
| 4 | 16 to 18 Dec | README rewrite and the final report R4-01 | this thread | Cite the final numbers; the decks and video quote them |
| 5 | 18 to 19 Dec | Decks and poster final edition | deck threads (they own the published decks) | Only after R4-01's numbers are committed |
| 6 | 19 to 20 Dec | Demo video and portfolio card; launch | Mike records; this thread drafts script and card | Last, because it shows everything above |
| 7 | by end of Jan 2027 | Long-term host decision (D-015) | Mike decides | Credits end in early March 2027; not needed for launch |

## 1. Ops before launch

- [x] **Disk.** Measured read-only on 11 Dec 06:44 UTC at 2c7c236: 21 GB free of 77 GB, about 1 GB a day of growth, so the 10 GB alert would fire around 22 Dec. Silver 18 GB (stop predictions 15 GB), raw 16 GB and steady (3-day prune), gold `transit.duckdb` 8.9 GB, Docker build cache 5.8 GB (2.8 GB reclaimable).
- [ ] **Silver retention, 14 days (Mike chose it on 11 Dec, D-090).** `run --loop` drops the days of `silver.stop_prediction`, `silver.trip_status` and `silver.vehicle_position` older than 14 days once a UTC day, and expiry then deletes the files. Deploy needs Mike's approval naming the host and commit: rebuild the worker image, preview with `worker retain --dry-run`, restart the worker, and re-measure `df -h` the next day (estimate: about 7 to 8 GB freed, silver then steady at about 9 to 10 GB). Older days are rebuilt from S3 raw by replay if a rebuild or hand-check ever needs them. Optional extra: prune the Docker build cache again (2.8 GB, never `image prune -a`).
- [ ] Build-cache prune after each image rebuild in the deploy runbook (`docker builder prune -f`, never `image prune -a`).
- [ ] STATUS still shows the 8 Dec rebuild (I-42, D-088) open; the host reported the live gate green 30 Nov to 8 Dec on 9 Dec. Confirm on the latest `gate.json` and tick it.
- [ ] Weekday peak latency to the committed row (`worker latency` over a Monday 7 to 10 am, STATUS Phase 1), Monday 14 Dec; needs Mike's SSH approval naming the commit.
- [ ] Alerts and crons checked once more before launch: collector, offload, prune, nightly gold, 01:00 UTC publish, 13:00 Sydney site deploy.

## 2. "Ask the network" analyst (D-089)

Product 3 of the brief (D-002). Launch scope (Mike, 10 Dec): a command-line analyst, its eval and a demo video; no public endpoint.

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
- [x] Where it runs at launch: CLI and recorded demo only (D-089).
- [ ] Eval results in R4-01, and the analyst on the dashboard's About page and in the README.

## 3. Dashboard final pass

- [ ] Read every page as a first-time visitor on desktop and phone, light and dark; fix the phone table overflow (left from PR 47).
- [ ] Every number on a page matches the gold tables and R2-02, R3-02; the About page states the data window, the D-037 allowance and the known gaps (light rail arrivals O-04, trains under the agreement minimum D-080).
- [ ] Link the analyst (or its demo), the repo, the final report and the data dictionary.
- [ ] Stale replay days in S3 (the host role has no delete): Mike removes them or they stay listed as known.
- [ ] Daily brief page `/brief`: the newest service day written up from fixed templates, with an archive of every day (D-091).
- [ ] Page weight and first load on a phone connection; the DuckDB-WASM redirect from jsDelivr (PR 85) still works.

## 4. README and final report

- [ ] README rewritten from "Phase 0 in progress" to the finished project: what it is, the live link, the architecture, the results in five lines, how to run it, the repository map with every package, and the cost.
- [ ] **R4-01, final project report**, following the report standard (`docs/reports/README.md`, front block, `--check`, PDF): what was built, each gate and its evidence (R0-02, R1-03, R1-04, R2-02, R3-02), the analyst eval, the incidents and what they taught (docs/10), real cost to date from the AWS bill, what breaks at 10x, and what is left.
- [ ] STATUS.md gets a Phase 4 section; this file's checklist is ticked as items land.

## 5. Decks and poster

Owned by the deck threads (AGENTS.md, parallel-thread rules). This thread sends them the R4-01 numbers once committed; it does not republish a deck.

- [ ] Presentation deck: final edition, slides 9, 15, 26 and 30 (Phase 3 gate) and the PDF rebuild on the Mac kit.
- [ ] Progress deck: Phase 4 and launch.
- [ ] Poster: the overall project edition refreshed with the final results.

## 6. Demo and portfolio

- [ ] Demo video, 2 to 3 minutes: the ghost tracker, the bunching radar and map replay, the quality page, the analyst answering a question, and the architecture in one shot. This thread writes the script and shot list; Mike records. Draft script and shot list (about 3 minutes): [docs/16_demo_and_portfolio.md](16_demo_and_portfolio.md).
- [ ] Portfolio card for tuannm3812.github.io: title, one-line pitch, three results, links (live dashboard, repo, report, video). Drafted here; the site repo is Mike's. Draft card text: [docs/16_demo_and_portfolio.md](16_demo_and_portfolio.md), part 2.
- [ ] Launch post text (LinkedIn or similar), if Mike wants one.

## 7. After launch: the long-term host (D-015, D-041)

The AWS credits end in early March 2027, and this box on demand (about USD 23 a month with its IPv4, D-016, so about AUD 35 before S3) is over the AUD 30 budget. Options to price in January: stay on AWS with a reserved or savings-plan instance, move the collector and worker to Hetzner (D-015 fallback; S3 egress to price), or wind down to a frozen dashboard with the raw archive kept in S3. Decision row by end of January.
