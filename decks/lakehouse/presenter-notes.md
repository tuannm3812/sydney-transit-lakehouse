# Notes and sources

## 1. Sydney Transport
Live Lakehouse

Introduce the project and the purpose of this living deck.

This deck tracks the Sydney transport live lakehouse from plan to launch. It is updated at each phase gate: the tracker chapter holds the current status, and the ideas chapter holds directions still being explored.

References:
- sources.md

## 2. Agenda

Locate each chapter.

Context and design are stable reference chapters. The tracker chapter changes at every gate; the ideas chapter is the brainstorming space.

References:

## 3. Build the archive Sydney's realtime transit data doesn't have

Give the whole project on one page.

The core move is turning a polled API into an event stream and keeping every snapshot. Everything else depends on the archive, which is why collection comes first.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
29 Nov, main ffe93ea/691dbe8: STATUS.md records backfill finished 28 Nov 17:14 UTC and the worker started 22:23 UTC at fb2d0ae. First Phase 1 gate check 29 Nov failed (R1-02): replay OOM-killed in compaction at 650 MB (I-24) and bus trip updates p95 62.0 s at a 60 s loop; 54 table-hours replayed identical. Fixes in D-061 (30 s loop, lighter compaction); next: deploy, then rerun (Mike's SSH approval). Decisions D-001 to D-061, no D-050: 60.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.
3 Dec: main 0c45b2c. D-069 to D-073: nightly gold build at 23:30 UTC with the Phase 2 gate check after it (D-069, D-072), 2 GB swap (D-070), radar medians (D-071), left_early stops (D-073). STATUS ticks the nightly build. Decisions D-001 to D-073, no D-050: 72.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.
10 Dec: branch claude/project-thread-7qieiv 867803c (main 2c7c236 with PRs 79 and 85): public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev on Cloudflare Pages' free plan (D-086), built daily from the public S3 copy after the 01:00 UTC publish; edition 29 Nov to 9 Dec with 7 replay days (STATUS.md, docs/12_phase3.md item 8).
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md).
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 4. Riders see the problem every day, but nobody keeps the record

Ground the project in what riders see before the data detail.

Bunching, ghost trips and live-only boards are the three rider-visible problems; the products measure each one.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md

## 5. Six terms to read the rest of this deck

Give readers the six words the results slides use before they meet them.

17 Dec (v113, Mike): new main slide after the problem slide; title and plain names chosen by Mike. Wording follows docs/14_data_dictionary.md (fct_trip_outcome outcome, fct_ghost_trip, fct_headway bunched = observed gap under 1/3 of the absolute timetabled gap). 82%, 400 / 490,857 (0.08%) and 2.9% are R4-01 figures already on slide 20. Drawn by scripts/fig_terms.py.
17 Dec: redrawn as one picture, 'One route, one morning' (Mike chose it over six tiles with a drawing each). Marks match slide 21: filled teal dot ran, purple cross cancelled, empty dot never seen.
17 Dec card check (Mike): judged = capture covered the whole run and the operator was in the feed (D-038, D-048, R4-01 3.1); vanished is outcome partial (fct_ghost_trip.ghost_kind); bunching card says overtakes count and gives the R4-01 window.

References:
- sources.md

## 6. The feeds are live, but they are snapshots you poll

Establish that the data is genuinely live and why history must be collected.

Licence is CC BY 4.0 per the FAQ; read the hub's terms before republishing raw snapshots.

References:
- sources.md

## 7. Twelve feeds use 70% of the daily quota

Show the quota is not the bottleneck and what it allows next.

Eight feeds use 46% of the daily quota; the per-second limit is what shapes the collector.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
11 Dec (Mike asked how Sydney Trains and NSW TrainLink differ): the train mode carries two operators. Sydney Trains runs the suburban T lines; NSW TrainLink, operator NSW Trains in the GTFS timetable, runs the intercity lines (for example Central Coast & Newcastle, CCN, whose trains appear in R3-02 and I-41), and those intercity trips arrive in the Sydney Trains realtime feed the collector polls. NSW TrainLink's separate regional feed is configured but off (docs/7_data_model.md) and unverified (O-03, docs/10_incidents.md). The analyst eval question q16 (PR 90) counted an intercity line as Sydney Trains, which is why this matters for queries.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md

## 8. Sydney's open bus history stops in 2022; this archive restarts it

Position the project against research and Sydney's existing data, and propose it to TfNSW.

Searched for Sydney precedents: Xian et al. (2024) stops in June 2022; TfNSW's historical API covers Metro and Ferry, buses only 5 days of 2021; GTFS-Observations keeps 14 days.
Lesson from Moreira-Matias: report precision and recall for bunching, since bunching is rare and accuracy flatters.

References:
- https://arxiv.org/html/2601.18521v1
- https://developers.googleblog.com/en/introducing-gtfs-realtime-to-exchange-realtime-transit-updates
- https://mass.streetsblog.org/2020/08/11/transitmatters-releases-data-dashboard-to-visualize-t-delays
- https://docs.calitp.org/data-infra/architecture/architecture_overview.html
- https://www.nature.com/articles/s41597-024-03873-1
- https://opendataforum.transport.nsw.gov.au/t/historical-gtfs-and-gtfs-realtime/2052?page=2
- https://opendataforum.transport.nsw.gov.au/t/5844

## 9. One live dataset, cut differently for each audience

Name the audiences and how they connect.

Four readers, one dataset: the public, planners and the press make the product credible; for a portfolio, the running system is what a hiring manager judges.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 10. What this project proves, milestone by milestone

Tie the build to the roles Mike is targeting.

Each row should end up with a link to a file or a page in the final portfolio card.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.
10 Dec: branch claude/project-thread-7qieiv 665875f: public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev (D-086, STATUS.md, docs/12_phase3.md item 8; item 7 live radar still planned); Spark benchmark done 7 Dec (R1-04, D-083); decisions D-001 to D-088, no D-050 or D-087: 86 (docs/3_decisions.md).
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md).
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 11. One small collector feeds a bronze, silver and gold lakehouse

Walk the architecture top to bottom.

Stress the separation: the collector is the only part that must never stop.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
17 Dec (v113): one-line term note added on the face (Mike asked for definitions).

References:
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/2_architecture.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md

## 12. One vehicle poll becomes a bronze row, a silver event and a headway

Follow one record through the medallion layers.

This is the pattern from the Airbnb warehouse deck: follow one record through every layer. Replace it with a real vehicle once silver exists.
Source: project plan §Data model and §Data quality checks, https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 13. A data dictionary covers every column, generated from the code

Show the lakehouse is documented for other people, not only built.

29 Nov: repo main 691dbe8 (PR 54 merged), docs/14_data_dictionary.md, generated by python -m transit_lakehouse.dictionary; tests/test_dictionary.py fails on a missing description or a stale file. Counts summed from its Tables at a glance table: landing 1 (13 columns), bronze 1 (15), silver realtime 5 (89), silver timetable 9 (76), gold 14 (marts 4, products 4, quality 6; 221), public extract 9 Parquet (116): 39 and 530.
The three rules: stop predictions against the trip delay (D-028), REMOVED rows when a trip leaves the feed (D-036), Sydney Trains sends no start_date (D-059).

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/691dbe8/docs/14_data_dictionary.md

## 14. Freshness and the timetable join beat their SLAs; one outage broke capture

Show the quality contract.

The other four checks are duplicate snapshot, schema drift, delay sanity and volume. Capture rate and freshness are built first, in Phase 0.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 15. Each layer picks the cheap open tool that still scales

Record the trade-offs behind the stack.

The plan named Cloudflare R2 for storage; the AWS host makes S3 the Phase 1 default. Orchestration is Dagster or GitHub Actions cron.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 16. Where the build is heading: launch about 20 December

Show the phase plan and the current position.

Move the 'current phase' marker as gates are passed, and update the gate slide.
Source: Project plan §Phased plan, redrawn; repo STATUS.md at 385fd4b and progress snapshot, 18 Nov 2026.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
29 Nov, main ffe93ea/691dbe8: STATUS.md records backfill finished 28 Nov 17:14 UTC and the worker started 22:23 UTC at fb2d0ae. First Phase 1 gate check 29 Nov failed (R1-02): replay OOM-killed in compaction at 650 MB (I-24) and bus trip updates p95 62.0 s at a 60 s loop; 54 table-hours replayed identical. Fixes in D-061 (30 s loop, lighter compaction); next: deploy, then rerun (Mike's SSH approval). Decisions D-001 to D-061, no D-050: 60.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.
10 Dec: branch claude/project-thread-7qieiv 665875f: public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev (D-086, STATUS.md, docs/12_phase3.md item 8; item 7 live radar still planned); Spark benchmark done 7 Dec (R1-04, D-083); decisions D-001 to D-088, no D-050 or D-087: 86 (docs/3_decisions.md).
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md).
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/385fd4b/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 17. Phase 0 passed: a clean week on all 12 feeds after a restart

Live status of the current phase.

Source: Repo STATUS.md and decisions D-004 to D-020 at 385fd4b; progress snapshot 18 Nov 2026 09:45 Sydney.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
First S3 upload, 18 Nov: repo 34ec863 docs/reports/offload-20261118.md.
26 Nov: STATUS.md on main 6625e13 (PR 44): day 6 (23 Nov) 99.31% within the D-037 allowance; day 7 (24 Nov) 100.00%; day 8 (25 Nov) 100.00% capture, ferry feeds froze on an empty snapshot 16:22 to 18:35 UTC (I-22), exempt from freshness under D-055, passes once deployed. Earliest gate pass about 27 Nov 16:00 UTC (28 Nov 3 am Sydney).
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/385fd4b/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/34ec863/docs/reports/offload-20261118.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md

## 18. Running it live changed four assumptions

Tell the trade-off story.

Three bugs were also caught live: the checks container reading the wrong data dir, a first-run cron failure and a stale tools image. All were fixed and logged.
Source: Repo decisions D-004 to D-020, 17 Nov 2026.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md

## 19. Bus trip updates dominate a 15.8 GB day

Show volume at scale.

Source: Repo decision D-018, 17 Nov 2026.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md

## 20. Eleven clean days: 0.08% of trips were ghosts; 2.9% of bus gaps bunched

Show what the headline products found over 11 clean days, with their limits.

Source: R4-01 Final, docs/reports/final-report-20261214.md (PR 113, 4d0f0e9), sections Volume, Ghost trips and Bunching; public extract at f5163d0, published 13 Dec 19:55 UTC after every day was rebuilt on D-094. Window: the 11 service days in a row the live gate judged green, 30 Nov to 10 Dec; 29 Nov left out (metro capture red), 11 Dec left out (empty metro feed, I-45). By mode: bus 387 of 444,459 (0.09%), trains 12 of 31,529, light rail 1 of 3,119, metro 0 of 4,280, ferries 0 of 7,470. The bunching by-hour table holds the whole publish window, 29 Nov to 12 Dec (R4-01 Limits). Drawn by scripts/fig_final_results.py.
Limits: 11 days in late spring and early summer with no holidays; about 18% of scheduled trips not judged (no realtime coverage); never seen is not proof that a trip did not run; light rail has no bunching figures (O-04).
Earlier editions of this slide showed the first two real days, 22 and 23 Nov (R3-01, interim): Monday 166 of 37,248 judged trips missing (0.45%), 161 at Busways North West, 2,274 bus bunches. Superseded by R4-01.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
16 Dec, later (Mike: lead with percentages): figure redrawn as shares. 82% = 490,857 / 595,660 (R4-01 Volume, 'About 82% of scheduled trips were judged'); 0.08% = 400 / 490,857 = 0.0815%, about 1 in 1,227; 2.9% = bus bunched share 2.91% of 15,153,954 headways (R4-01 Bunching table, 30 Nov to 10 Dec); route multiples = route share / 0.0815% (7.27/0.0815 = 89, 7.06 = 87, 5.62 = 69, 3.20 = 39, 1.12 = 14). Mode shares from R4-01 Ghost trips table. Bars coloured by value on a Viridis scale; morning peak 7 to 9 am and afternoon peak 3 to 6 pm shaded.
17 Dec (v113): one-line term note added on the face (Mike asked for definitions).

References:
- sources.md

## 21. A night at Strathfield: two platforms had no trains to Central

Show one rider-sized case the archive can answer, with its evidence and its limits.

Source: dashboard/pages/stories/strathfield-15-dec.md and docs/queries/WALKTHROUGH.md (PR 118, main 01f03d3): gold tables on the collector after 15 Dec was rebuilt at b38d354, read-only, with docs/queries 00 to 04. Window: trains timetabled to leave Strathfield (213510) for Central (200060), 10 pm to 1:30 am Sydney, service day 15 Dec.
40 due, 22 ran, 15 cancelled, 3 never seen. T2 11/11 (plat 7), T1 0/9 cancelled (plat 4), T9 0/9: 6 cancelled, 3 never seen (plat 5), T3 5/5 (plat 7), Blue Mountains 3/3 (plat 1, 2), Central Coast 3/3 (plat 1). The feed gave a measured time at Strathfield for only 3 of the 22 that ran (Sydney Trains sends most trains as 0 min late, D-059, which gold does not count as measured); no departure times or lateness are quoted. Longest timetabled gaps between trains that ran: 15 min (11:22 to 11:37 pm), 14, 13.
Cause: TfNSW service alert, first seen 5:50 pm, last updated 11:37 pm: "Now ending at Strathfield due to a tree blocking the track and damaging the overhead wiring at Waitara." Two news reports of the 15 Dec storm agree (tree on the tracks between Gordon and Hornsby, trains suspended): N Globe and News USA Today. The Watchers covers the storm and flooding but not the trains (checked 16 Dec). The alert is the main source.
Network share: the daily brief for 15 Dec, 98.8% of checked trips ran. One night's case study, not a trend; 'cancelled' is what the feed said, 'never seen' means the trip never appeared in it. One T1 at 10:41 pm is marked cancelled but has a time at Strathfield; it is counted as cancelled. Drawn by scripts/fig_strathfield.py.
16 Dec (v111): sources line added on the face (Mike asked for the news links in the deck); the news links are on the Sources slide. Each was opened 16 Dec: N Globe and News USA Today report the Gordon to Hornsby tree; The Watchers reports the storm only.
17 Dec (v112): corrected after PR 121. The earlier '22 of 22, none over 1.4 min late' and per-train departure times came from an unchecked query (no time_known check); 01 returns a measured time for 3 of the 22 that ran. Counts 22/15/3 of 40 unchanged.
17 Dec (v113): one-line term note added on the face (Mike asked for definitions).

References:
- sources.md

## 22. Example: route 292 went dark towards the City after 8:58 am

Make a ghost trip concrete with one real route.

Source: gold export on PR 42 (D-051, D-053, D-054; gold 099131a; merged in PR 42, 1be77b6) and the 23 Nov timetable (stops and shapes, fetched 21 Nov 23:38 UTC), from the 'Run Phase 3 on 2 real days' thread; drawn by scripts/fig_examples_v2.py from scripts/data/*.csv. No street basemap (tile servers unreachable from the build), so maps show route lines and stops only.
Grey trips sit in the I-18 capture slowdown and are left unjudged by D-048, so they are not counted either way.
Hand-check: R3-01 section on the 40-trip sample; Mike agreed with all 40 readings on 25 Nov (PR 39).
Ran windows and counts computed from ghost_route292_20261123.csv; one-service fact (TA+6E#1+6, 121 other trips ran) from R3-01 section 3.5 on PR 42.

References:
- sources.md

## 23. Example: two route 309 buses 20 minutes apart ran as one

Make bunching concrete with one real pair of buses.

Source: gold export on PR 42 (D-051, D-053, D-054; gold 099131a; merged in PR 42, 1be77b6) and the 23 Nov timetable (stops and shapes, fetched 21 Nov 23:38 UTC), from the 'Run Phase 3 on 2 real days' thread; drawn by scripts/fig_examples_v2.py from scripts/data/*.csv. No street basemap (tile servers unreachable from the build), so maps show route lines and stops only.
Pair: trips 2335764 and 2335879; 43 shared stops, later bus ahead at 26 (overtakes first at stop 17), computed after dropping capped points (D-054). Map colours: route309_dir1_bunching_by_stop_20261123.csv, whole of Monday, bunched / gaps per stop: 20 of 129 (15.5%) at Port Botany to 35 of 122 (28.7%) on Botany Rd at Mandible St and 35 of 123 at Green Square.

References:
- sources.md

## 24. The public dashboard is live: anyone can check if the bus turned up

Show that the products are public and usable today.

Source: STATUS.md on main 2f4453b (dashboard live 10 Dec 2026, rebuilt daily at 13:00 Sydney from the 01:00 UTC publish, 7 replay days), D-086 (Cloudflare Pages free plan, built by a GitHub Actions workflow from the public S3 copy), dashboard/README.md and .github/workflows/dashboard-deploy.yml (02:00 UTC = 13:00 Sydney in summer time), docs/12_phase3.md item 8; PRs 79 and 85.
Screenshots of the live site, taken on Mike's Mac (the cloud build cannot reach pages.dev); the numbers visible in them are the live edition on the capture date and are not separate claims on this slide. Drawn by scripts/fig_dashboard.py from scripts/data/dashboard/.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md

## 25. Ask the network: the analyst went from 18 to 30 of 30 on its eval

Show the third product, the analyst, with an honest reading of its score.

11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
Answers quoted, shortened, from analyst-eval-20261211.md q03 and q29. Model claude-opus-5-5, effort medium (D-089). q16 (NSW Trains vs Sydney Trains) is kept out of the demo. Drawn by scripts/fig_analyst.py.

References:
- sources.md

## 26. Host cost is now the top risk; feed faults need their own rules

Keep the risk register visible.

Other risks: cloud bill creep (budget alerts, compaction, snapshot expiry) and feed schema changes (raw bronze, schema-drift check, replay).
Source: Project plan §Risks; repo decisions D-013, D-015 and D-018.
16 Dec (v109): host cost raised to High from the AWS bill in R4-01 section 3.7 (USD 37.58 to 13 Dec, about USD 57 a month at December's rate, AUD 30 budget D-011, Hetzner about AUD 7, paid AWS USD 40 to 57; decide by mid-January). Feed faults from R4-01 'Feed faults the rules had to absorb' (D-081, D-084, D-085, D-092, D-094; 129 false metro ghosts on 11 Dec, I-45). Timetable match by mode from R4-01 Volume (0.9999 bus, 0.9997 train and light rail, 0.9978 metro, 0.9960 ferry). Silver retention 14 days D-090; empty-feed alert D-093.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 27. Eight product angles, mapped by effort and archive needed

Brainstorm map of all angles.

Stretch needs: delay contagion needs weeks of archive and graph modelling over event time; weather lens needs BoM and road-hazard ingestion (check terms); missed connections need a streaming feature store and online inference; the daily brief needs gold marts and grounded numbers only.
Source: Project plan §Creative angles 1–8 (effort); the archive axis is our reading of the plan. https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 28. The MVP is three angles plus the AI analyst

Fix the MVP scope.

Source: Project plan §Creative angles 1, 2, 4 and 8; repo brief §Products. https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 29. Seven questions answered with evidence; two decisions stay open

Keep a running list of questions; move answered ones into the tracker with evidence.

Add questions freely; delete only when answered and recorded.
Source: Repo decisions D-013, D-018 and D-020; STATUS.md, 17 Nov 2026. https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/STATUS.md
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md

## 30. Next: the portfolio card on the site, launch about 20 December

Close on the next concrete action.

Sources for the four steps: STATUS.md (gate about 28 Nov, D-033, D-037), docs/10_incidents.md I-19 (server rehearsal, 411 MB of 700 MB), R2-01 (first marts on bus hours), PR 30 and D-038 (gold review, 4 bugs, awaiting merge), cost slide (credits to early March 2027).
Close on the gate: 7 days at 99% capture, then the host decision and the move to S3.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
29 Nov, main ffe93ea/691dbe8: STATUS.md records backfill finished 28 Nov 17:14 UTC and the worker started 22:23 UTC at fb2d0ae. First Phase 1 gate check 29 Nov failed (R1-02): replay OOM-killed in compaction at 650 MB (I-24) and bus trip updates p95 62.0 s at a 60 s loop; 54 table-hours replayed identical. Fixes in D-061 (30 s loop, lighter compaction); next: deploy, then rerun (Mike's SSH approval). Decisions D-001 to D-061, no D-050: 60.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.
3 Dec: main 0c45b2c. D-069 to D-073: nightly gold build at 23:30 UTC with the Phase 2 gate check after it (D-069, D-072), 2 GB swap (D-070), radar medians (D-071), left_early stops (D-073). STATUS ticks the nightly build. Decisions D-001 to D-073, no D-050: 72.
7 Dec: step 4 from R1-04 and D-083 (PR 73): Spark peak 6,030 MB flat out vs worker replay 789 MiB, about 6 to 8 times.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.
10 Dec: branch claude/project-thread-7qieiv 867803c (main 2c7c236 with PRs 79 and 85): public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev on Cloudflare Pages' free plan (D-086), built daily from the public S3 copy after the 01:00 UTC publish; edition 29 Nov to 9 Dec with 7 replay days (STATUS.md, docs/12_phase3.md item 8). Step 2's cancelled-trains tick moved to the Phase 3 plan slide, which keeps it.
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md). Step 1 (Phase 2 gate, passed 7 Dec) dropped from this slide; it stays on the phase slides. Step 3 items from STATUS.md Phase 3: live radar and portfolio link still open.
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
11 Dec, main e47adf6: D-090 (Mike, 11 Dec): the host keeps 14 days of the three large realtime silver tables, older days rebuilt from S3 raw if needed; read-only check 11 Dec 06:44 UTC found 21 GB free of 77 GB and about 1 GB a day of growth (docs/15_phase4.md §1). Deploy still needs Mike's approval. Decisions D-001 to D-090 without D-050: 89.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 31. Thank you

Close the main deck and point to the repo.

The appendix follows: cost, deploy, decisions and borrowed ideas.

References:
- sources.md

## 32. Appendix: the detail behind the story

Signpost the appendix after the close.

Point to the group that answers the question asked.

References:
- sources.md

## 33. Phase 0: all 19 tasks done; the gate passed on 28 Nov

Detailed Phase 0 tracking: the STATUS.md checklist, pending tasks and what each needs.

Tick items as STATUS.md changes; move pending tasks to done with their date.
Source: repo STATUS.md (Phase 0 checklist, 16 of 19 ticked, 18 Nov) and progress snapshot 18 Nov 2026 09:45 Sydney.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/385fd4b/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md

## 34. Phases 1 to 4: task tags, with the built ones marked

Draft task list for the later phases, to turn into STATUS.md checklists as each phase starts.

These are drafts from the plan, not commitments; each becomes a STATUS.md checklist when its phase starts.
Source: project plan §Architecture and stack, §Data model, §Phased plan, §Portfolio deliverables; repo D-015 and D-020.
10 Dec: branch claude/project-thread-7qieiv 665875f: public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev (D-086, STATUS.md, docs/12_phase3.md item 8; item 7 live radar still planned); Spark benchmark done 7 Dec (R1-04, D-083); decisions D-001 to D-088, no D-050 or D-087: 86 (docs/3_decisions.md).
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md).
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.

References:
- sources.md

## 35. Phase 1 passed its gate: a replayed day matched the live tables

Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Drafts from the plan, not commitments. Confirm or change at the previous gate.
Source: project plan §Architecture and stack, §Data model and data quality, §Phased plan, §Portfolio deliverables; repo D-015, D-018, D-020.
Phase 1 follows D-023 (18 Nov): a light worker is the always-on path; Redpanda and Spark Structured Streaming run on demand as a measured benchmark.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.
Source: repo 82e200b decisions D-025 (light rail and ferries, 41,764 calls/day projected, 70%) and D-026 (raw offload to S3), docs/8_offload.md, STATUS.md; first-upload figures from the collector thread report, 18 Nov 15:01 UTC.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
29 Nov, main ffe93ea/691dbe8: STATUS.md records backfill finished 28 Nov 17:14 UTC and the worker started 22:23 UTC at fb2d0ae. First Phase 1 gate check 29 Nov failed (R1-02): replay OOM-killed in compaction at 650 MB (I-24) and bus trip updates p95 62.0 s at a 60 s loop; 54 table-hours replayed identical. Fixes in D-061 (30 s loop, lighter compaction); next: deploy, then rerun (Mike's SSH approval). Decisions D-001 to D-061, no D-050: 60.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 36. Spark matched the worker's tables, at 6 times the memory

Show the architecture choice was tested, not assumed.

Source: repo docs/reports/spark-benchmark-20261207.md (R1-04), D-083 and I-37, PR 73 (branch claude/bench-pin, 5006c9f). m7i-flex.large, 2 vCPU, 8 GB. Paced run p95 broker-to-commit 8.2 to 19.4 s per feed, maxima 125 to 146 s on hourly compaction; flat out 3.71 h (6.5 times real time) at 50 snapshots per batch; peaks from docker stats: Spark paced 4,809 MB, flat out 6,030 MB; worker replay 47 min, 789 MiB peak (section 3.3). worker verify 672 of 672 table-hours identical against each Spark run.
The worker's 26.8 s is from its own gate (R1-03, D-064), measured to the pre-commit stamp, not the same instrument as Spark's broker-to-commit; say so if asked.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/pull/73

## 37. Phase 2 passed its gate: 7 green days in a row, 30 Nov to 6 Dec

Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Drafts from the plan, not commitments. Confirm or change at the previous gate.
Source: project plan §Architecture and stack, §Data model and data quality, §Phased plan, §Portfolio deliverables; repo D-015, D-018, D-020.
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.

References:
- sources.md

## 38. Phase 2 groundwork: the first gold marts pass on real bus data

Show that Phase 2's gold layer already works on real data, and what it cannot claim yet.

Source: report R2-01, docs/reports/marts-dryrun-20261121.md, merged to main in PR 22 (main 6451a62, report unchanged from 4e6c668); D-035, D-036. Limits: buses only, two hours, run off the server in a cloud container.
Review, 23 Nov: four correctness bugs found in the merged gold models and fixed in PR 30 (commit 5e52b98, merged 23 Nov, main 15b8bfa): ghost candidates only for operators with realtime that day (D-038), unreadable snapshots no longer count as capture, loop-route headways paired per visit, route mart keeps regions apart. Without D-038, every light rail trip outside the Inner West line and every private-ferry trip would have been a ghost on day one.

References:
- sources.md

## 39. Phase 3 passed its gate: 20 of 20 hand-checked ghost trips held

Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Built-task ticks and figures from report R3-01 (interim), main 5a1b918 (PR 33), gold 9928028.
Drafts from the plan, not commitments. Confirm or change at the previous gate.
Source: project plan §Architecture and stack, §Data model and data quality, §Phased plan, §Portfolio deliverables; repo D-015, D-018, D-020.
7 Dec: main 4343aac. Phase 2 gate passed 7 Dec 01:39 UTC at a8fc0c2 (D-082, R2-02 docs/reports/phase2-gate-20261207.md, evidence docs/reports/gold-gate-20261206.json): service days Mon 30 Nov to Sun 6 Dec green, 7 in a row; 7 of 8 closed days green (29 Nov failed metro capture 83.16% before the streak); 5 modes checked every day; 49 warnings, none a failure; 6 Dec green with the 6 Dec TfNSW outage bridged under D-081 (D-037 allowance). Trains (D-080, PR 72; docs/reports/train-schedule-agree-20261206.md): 30 Nov to 5 Dec, 242 of the 244 train arrivals carrying the feed's own scheduled time came from runs the feed showed as REPLACEMENT or CANCELED, so timetable agreement is judged on never-altered runs only. Cancelled trains (I-35, PR 75 a2eba96): 4 cancelled train trips read as never seen (1 on 1 Dec, 3 on 3 Dec) from a stray 01:00 row; fixed, gold rebuilt. I-36 (PR 76): gate keeps each day's capture.
10 Dec: branch claude/project-thread-7qieiv 867803c (main 2c7c236 with PRs 79 and 85): public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev on Cloudflare Pages' free plan (D-086), built daily from the public S3 copy after the 01:00 UTC publish; edition 29 Nov to 9 Dec with 7 replay days (STATUS.md, docs/12_phase3.md item 8).
10 Dec: main 6c67d43 (PR 83 a8a1608, PR 86). Phase 3 gate passed 9 Dec 02:00 UTC at 7354b15 (D-087, R3-02 docs/reports/phase3-gate-20261209.md, sheet docs/reports/handcheck-20261127-28.md): 20 ghost trips sampled from 27 and 28 Nov as one pool, all 20 hold (17 consistent vanish, 3 consistent ghost), 0 pipeline_miss, 0 no_raw; Mike agreed with every verdict. First run on 28 Nov alone (8 Dec, f38fc3b) read 6 Central Coast & Newcastle trains still listed as vanished and 5 buses due inside a frozen bus feed (I-41); fixed by D-085 (a trip vanishes only if it leaves the feed; trips during a frozen trip-update feed are not judged). Decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md). What the hand-check caught: the Central Coast & Newcastle trains stop changing in the trip-update feed past Wyee but stay listed for hours, so silver's last change looked like the train leaving; TfNSW served the same bus bytes from 14:51 to 17:41 UTC on 28 Nov (R3-02), so 5 buses due inside the freeze were judged absent from a frozen snapshot.

References:
- sources.md

## 40. Phase 4 is nearly done: the final report is out, launch about 20 December

Show what Phase 4 holds and what is already done.

Status chips follow docs/15_phase4.md on PR 90: built and tested means merged code or passing CI on the PR branch.
11 Dec: main 2f4453b plus PR 90 (branch claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist (order: ops 11-13 Dec, analyst and eval 11-16 Dec, dashboard pass 14-16 Dec, README and R4-01 16-18 Dec, decks and poster 18-19 Dec, demo and portfolio card, launch about 20 Dec; host by end of January 2027) and D-089 (analyst ships as a CLI with a 30-question eval graded by execution match, plus a demo video, no public endpoint). The first eval run (docs/reports/analyst-eval-20261210.md at b42be3b) is kept off the face: the grader was tightened in b8677c8 and a rerun is under way; its score goes on a slide once committed on main. The old 80% eval bar from the plan is not in D-089, so the Phase 4 gate is now the docs/15 launch bar.
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
11 Dec, main e47adf6: D-090 (Mike, 11 Dec): the host keeps 14 days of the three large realtime silver tables, older days rebuilt from S3 raw if needed; read-only check 11 Dec 06:44 UTC found 21 GB free of 77 GB and about 1 GB a day of growth (docs/15_phase4.md §1). Deploy still needs Mike's approval. Decisions D-001 to D-090 without D-050: 89.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md

## 41. The full lakehouse: from TfNSW feeds to public products

Show the whole target system in one picture, without phase labels.

Subtitle moved off the face so the figure fills the slide: Target design with every block, tool and connection; bronze, silver and gold in the middle
This is the finished design; slide 10 shows what is live today.
Phase 1 runs the light worker always on and Redpanda plus Spark as a measured benchmark (D-023).
Gold fact and dimension names are a proposed star schema; the repo data model lists the same facts as answer tables.
Colour shows role, not phase: grey source and storage, plum compute, metals the layers, blue products, ochre control.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.

References:
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/2_architecture.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md

## 42. Medallion architecture: how raw snapshots become answers

Explain the medallion ETL and the gold model.

Subtitle moved off the face so the figure fills the slide: What lands, how each step reshapes it, and the gold star schema the products read
Bronze keeps the bytes as landed, so any later fix replays from it.
Silver stores one row per fact and only when something changes; stop_prediction is the big saving.
Gold is a star schema: three facts share four dimensions built from the versioned timetable. The dimensions are a proposal on top of the repo data model, which names the facts as answer tables.
route_reliability comes from the project plan; route_honesty from the repo data model.
SCD: the plan names SCD2 only for service alerts. Building dim_route and dim_stop as SCD2 from the versioned timetable (valid_from, valid_to per timetable version) is a proposal, so a renamed stop or rerouted line stays correct in history.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.

References:
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/2_architecture.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md

## 43. Bronze: keep every byte exactly as it arrived

Bronze in detail: what the collector writes today and what the light worker registers.

Source: repo 83592ba collector/landing.py (PollRecord fields, raw layout), docs/2_architecture.md, docs/7_data_model.md (storage plan), D-006; volumes from docs/reports/quota-24h.md (D-024). raw_feed_snapshot and static_gtfs_zip columns are the deck's proposed Iceberg shape.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/src/transit_lakehouse/collector/landing.py
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md

## 44. Silver: one row per fact, written only when it changes

Silver in detail: how the light worker turns snapshots into change-only facts.

Source: repo 83592ba docs/7_data_model.md (silver tables, grain, keys, partitioning), D-020 (tolerant proto). Column lists are the deck's reading of the data model's notes, not a committed schema.
Change-only saving measured on the collector, 18 Nov: repo 34ec863 docs/reports/profile-20261118.md.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/34ec863/docs/reports/profile-20261118.md

## 45. Gold: small answer tables the products read

Gold in detail: the answer tables and the rules that keep them honest.

Source: repo 83592ba docs/7_data_model.md (gold tables and the never-seen rule); route_reliability from the project plan; fct_/dim_ naming and the dimensions are the deck's proposed star schema.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md

## 46. SCD Type 2: keep every version so past days stay true

Explain SCD Type 2 with one example and show where the project uses it.

The rows are illustrative; no route change has been captured yet. Swap in a real change once the timetable versions show one.
Source: plan has service_alert as SCD2 (D-020); timetable versions keyed by zip sha256 and raw files kept as landed per repo docs/7_data_model.md at 83592ba. dim_route and dim_stop as SCD2 is this deck's proposal.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md

## 47. AWS has cost USD 37.58 so far, all paid by credits

State the cost model and the scale story.

Write down the break-even point where managed services become cheaper than my own time.
16 Dec (v109): figure redrawn from R4-01 section 3.7 (docs/reports/final-report-20261214.md): AWS Billing cost breakdown read by Mike 13 Dec; EC2 instances 24.87, EC2 other 8.00, VPC 3.43, S3 1.28, total 37.58 (Nov 14.86, Dec to date 22.72); credits USD 120 granted, 82.42 left on 13 Dec; at Dec rate about 43 days (about 25 Jan), at Nov rate to about 1 March; Dec about USD 57 a month, about AUD 85; budget AUD 30 (D-011); paid AWS about USD 40 to 57 and Hetzner about AUD 7 from R4-01 Next steps. Replaces the Phase 0 USD 28 a month estimate. Drawn by scripts/fig_cost.py.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 48. Paid platforms would cost about 4 to 8 times our stack today

Answer 'why not Databricks or Snowflake?' with numbers, marked as estimates.

All figures are estimates from list prices read on 24 Nov 2026, in USD, before tax and discounts; they will drift, so recheck before quoting.
Workload: about 150 GB raw a month, about 730 hourly loads, one nightly gold build; every option keeps the USD 28 collector VM and about USD 5 of S3.
Snowflake: AWS Sydney Standard USD 2.75 a credit, X-Small 1 credit an hour, 60 s minimum per resume; about 42 credits a month is about USD 115, plus storage at USD 25 a TB-month; Snowpipe fees not included.
Databricks: official page is script-rendered, so rates come from secondary sources (Oct 2026, AWS US East Premium): Jobs serverless USD 0.35 a DBU, SQL serverless USD 0.70 a DBU, 2X-Small 4 DBU an hour; about USD 115 a month in DBUs.
BigQuery: USD 6.25 a TiB on demand with the first 1 TiB a month free, batch loads free, storage about USD 0.023 a GiB-month; cross-cloud transfer out of AWS not priced here.
AWS-native: Athena USD 5 a TB scanned; Glue USD 0.44 a DPU-hour, Spark minimum 2 DPU, 1-minute minimum; Glue catalog free to 1M objects.
Idea, not a decision: the Databricks 14-day AWS trial (up to USD 400 credit) could host the one-day Spark benchmark.

References:
- https://www.snowflake.com/pricing/pricing-guide/
- https://docs.snowflake.com/en/user-guide/cost-understanding-compute
- https://cloud.google.com/bigquery/pricing
- https://aws.amazon.com/athena/pricing/
- https://aws.amazon.com/glue/pricing/
- https://aws.amazon.com/marketplace/pp/prodview-wtyi5lgtce6n6
- https://www.databricks.com/product/pricing

## 49. Each paid platform fits a different next step, not today's size

Show tool judgement: the budget stack now, and the trigger for each paid option.

Same estimates and as-of date (24 Nov 2026) as the previous slide; see its notes for rates.
AWS-native is the cheapest step up because it keeps the same S3 and Iceberg tables.
Snowflake and Databricks fit when there are many users, streaming at scale or an employer stack that already runs them.

References:
- https://www.snowflake.com/pricing/pricing-guide/
- https://docs.snowflake.com/en/user-guide/cost-understanding-compute
- https://cloud.google.com/bigquery/pricing
- https://aws.amazon.com/athena/pricing/
- https://aws.amazon.com/glue/pricing/
- https://aws.amazon.com/marketplace/pp/prodview-wtyi5lgtce6n6
- https://www.databricks.com/product/pricing

## 50. Free credits can pay for every comparison; only the host costs money

Show how to try the paid platforms without paying, and the one free offer that extends our own runway.

Offers change often; read from the official pages on 25 Nov 2026. Recheck before signing up.
AWS: the free plan gives USD 100 at sign-up and up to USD 100 more for using services such as EC2 and Bedrock; it ends 6 months after sign-up or when credits run out. If the extra USD 100 is not claimed yet, USD 200 at USD 28 a month would last past the plan end, so hosting is covered to about mid-May 2027 (6 months from 17 Nov) instead of early March. Free-tier instance types only (D-016).
Databricks: Free Edition is free for qualified users but not for commercial use, serverless only with a daily quota; the AWS Marketplace trial is 14 days with up to USD 400 credit. The one-day Spark benchmark fits the trial. Idea, not a decision.
Snowflake: 30-day trial or until the free balance is used, no card needed. Every trial clock starts at sign-up, so sign up only when the test is ready.
BigQuery: sandbox needs no card; 10 GiB storage, 1 TiB of queries a month, tables expire after 60 days. The USD 300, 90-day Google Cloud trial needs a card.
Student offers: the GitHub Student Developer Pack has Azure credit (USD 100) but no AWS or Google Cloud credit; Snowflake for Academia offers free access through courses, no amount stated.

References:
- https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
- https://aws.amazon.com/marketplace/pp/prodview-wtyi5lgtce6n6
- https://docs.snowflake.com/en/user-guide/admin-trial-account
- https://docs.cloud.google.com/bigquery/docs/sandbox
- https://docs.cloud.google.com/free
- https://education.github.com/pack

## 51. Deploying new feeds safely: gated rollout on the EC2 collector

Show the gated rollout.

Probe only the two new feeds, because the running collector already holds the quota. Restart only on two 200s; otherwise the old process keeps capturing, so the 7-day run never pauses.
Source: repo docs/6_deployment.md, decisions D-019 and D-020; commits 1b25b97 and 6bf0af2, 17 Nov 2026.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/commit/1b25b97

## 52. What the deploy adds: the timetable, alerts and a stuck-feed warning

Explain D-019.

Enabling the plan's other feeds waits for the 24-hour quota report (D-004).
Source: Repo decisions D-019 and D-020, 17 Nov 2026.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 53. 98 decisions logged; the long-term host is the one still open

Track decisions. Mirror rows in the repo's docs/decisions log with D-NNN numbers.

When a decision is made, mark it Decided with the date and its D-number.
Source: Repo docs/3_decisions.md, D-001 to D-020, 17 Nov 2026.
28 Nov: main c37969f (PR 51): D-058 records the pass; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 to 28 Nov 00:28 UTC exited 0, all 12 feeds pass, lowest 99.84% (bus trip updates); STATUS.md day 9 (26 Nov) 99.93%, day 10 (27 Nov) 99.58% (service alerts). Report R0-02, docs/reports/phase0-gate-20261128.md. Worker deployed at fb2d0ae; S3 backfill from 17 Nov runs oldest first, then the live worker starts (D-056). Decisions log: 57 entries, D-001 to D-058 (no D-050).
29 Nov (coordinator relay, server-side, not yet in the repo): light worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am with no errors; nightly gold build off until D-060 is deployed. Table sizes and worker memory from the relay stay off the face until they are in the repo. Decisions on main 835b881 (PR 52): D-059 trains, D-060 per-day gold; 59 entries, no D-050.
29 Nov, main ffe93ea/691dbe8: STATUS.md records backfill finished 28 Nov 17:14 UTC and the worker started 22:23 UTC at fb2d0ae. First Phase 1 gate check 29 Nov failed (R1-02): replay OOM-killed in compaction at 650 MB (I-24) and bus trip updates p95 62.0 s at a 60 s loop; 54 table-hours replayed identical. Fixes in D-061 (30 s loop, lighter compaction); next: deploy, then rerun (Mike's SSH approval). Decisions D-001 to D-061, no D-050: 60.
30 Nov: main 666a2f0. Phase 1 gate passed 29 Nov 13:07 UTC at d16ed73 (D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md): 28 Nov replayed in a 650 MB cap, peak 562 MB, 672 of 672 table-hours identical, p95 fetch to pre-commit stamp within 60 s on all 11 feeds (highest 26.8 s). D-062 benchmark rehearsed on the 25 Nov 8 am peak hour. Decisions D-001 to D-068, no D-050: 67. Relay-only, kept off the face until in the repo: 697 M stop predictions, Monday-peak latency to the committed row, deployed at 666a2f0.
3 Dec: main 0c45b2c. D-069 to D-073: nightly gold build at 23:30 UTC with the Phase 2 gate check after it (D-069, D-072), 2 GB swap (D-070), radar medians (D-071), left_early stops (D-073). STATUS ticks the nightly build. Decisions D-001 to D-073, no D-050: 72.
7 Dec: PR 73 (5006c9f): decisions D-001 to D-083, no D-050: 82.
10 Dec: branch claude/project-thread-7qieiv 665875f: public dashboard live 10 Dec 2026 at https://sydney-transit-lakehouse.pages.dev (D-086, STATUS.md, docs/12_phase3.md item 8; item 7 live radar still planned); Spark benchmark done 7 Dec (R1-04, D-083); decisions D-001 to D-088, no D-050 or D-087: 86 (docs/3_decisions.md).
10 Dec: main 6c67d43 (PR 83 a8a1608): D-087 records the Phase 3 gate pass; decisions D-001 to D-088, no D-050: 87 (docs/3_decisions.md).
11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
11 Dec, main e47adf6: D-090 (Mike, 11 Dec): the host keeps 14 days of the three large realtime silver tables, older days rebuilt from S3 raw if needed; read-only check 11 Dec 06:44 UTC found 21 GB free of 77 GB and about 1 GB a day of growth (docs/15_phase4.md §1). Deploy still needs Mike's approval. Decisions D-001 to D-090 without D-050: 89.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 54. Practices worth carrying over from earlier projects

Brainstorm: reuse proven working methods.

These are suggestions for discussion, not decisions.
Source: Practices from Project 15, Active Fire and the BDE assignment 3 deck (private repos); applied in the repo's AGENTS.md.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/AGENTS.md

## 55. Glossary: every term the deck uses

Full glossary for readers of the appendix.

17 Dec (v113, Mike): glossary in the appendix; terms from docs/14_data_dictionary.md, D-007 (capture from the manifest), D-059 (trains never early), quota from the TfNSW FAQ. Drawn by scripts/fig_glossary.py.

References:
- sources.md

## 56. Sources

Source list.


References:
- sources.md

## 57. Sources: the 15 December storm

Sources for the Strathfield case study.

16 Dec (v111): split from the Sources slide (the layout holds at most 8 entries). Each news link was opened 16 Dec: N Globe and News USA Today report trains suspended between Gordon and Hornsby after a tree fell; The Watchers reports the storm only.

References:
- sources.md

## 58. Image credits




References:
