# Notes and sources

## 1. Sydney Transport
Live Lakehouse

Introduce the project.

This deck tells what the live lakehouse found on real Sydney data, then how it was built and what is still open. Project status as of 28 December 2026: launch-ready since 19 December, not launched yet.

References:
- sources.md

## 2. Agenda

Locate each chapter.

Results come before the engineering. The appendix holds the method, the design in detail, the plan and the sources.

References:

## 3. 99% of checked trips ran, but buses still bunch every afternoon

Give the whole project on one page.

Lead with what riders would ask: did the trip run, and did the buses arrive evenly?
82% of timetabled trips could be checked, 490,857 of 595,660; every share is out of the checked ones.
Cancelled plus ghost trips are 5,199, or 1.06%.
28 Dec 2026 review: figures by mode, route 292 and route 309 come from docs/reports/content-check-20261228.md; the rest from R4-01.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/82e200b/docs/8_offload.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/STATUS.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/c37969f/docs/reports/phase0-gate-20261128.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/666a2f0/docs/reports/phase1-gate-pass-20261129.md

## 4. Riders see the problem every day, but no lasting public record is kept

Ground the project in what riders see before the data detail.

Bunching, ghost trips and live-only boards are the three rider-visible problems; the products measure each one.
Source: repo docs/reports/quota-24h.md and decision D-024 (PR #9, e591b8f), 24 h window 17 Nov 07:12 to 18 Nov 07:12 UTC.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md

## 5. Sydney has no continuous public bus history after June 2022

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

## 6. 99% of checked trips ran; bunching is the everyday problem

Show what the headline products found over 11 clean days, with their limits.

Three outcomes for a checked trip: it ran, the feed cancelled it, or it is a ghost. Ghosts are the smallest group, and four of the five routes with the most are school or charter runs that can run untracked.
The first count was 541 ghosts. A hand-check found 141 that the feed cannot settle, so they are now not judged. That does not show they ran.
28 Dec 2026 review: figures by mode, route 292 and route 309 come from docs/reports/content-check-20261228.md; the rest from R4-01.

References:
- sources.md

## 7. Six terms to read the rest of this deck

Give readers the six words the results slides use before they meet them.

17 Dec (v113, Mike): new main slide after the problem slide; title and plain names chosen by Mike. Wording follows docs/14_data_dictionary.md (fct_trip_outcome outcome, fct_ghost_trip, fct_headway bunched = observed gap under 1/3 of the absolute timetabled gap). 82%, 400 / 490,857 (0.08%) and 2.9% are R4-01 figures, on slide 6. Drawn by scripts/fig_terms.py.
17 Dec: redrawn as one picture, 'One route, one morning' (Mike chose it over six tiles with a drawing each). Marks on slide 7: filled teal dot ran, purple cross cancelled, empty dot never seen.
17 Dec card check (Mike): judged = capture covered the whole run and the operator was in the feed (D-038, D-048, R4-01 3.1); vanished is outcome partial (fct_ghost_trip.ghost_kind); bunching card says overtakes count and gives the R4-01 window.

References:
- sources.md

## 8. A night at Strathfield: two platforms had no trains to Central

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

## 9. Example: two route 309 buses 20 minutes apart ran as one

Make bunching concrete with one real pair of buses.

Source: gold export on PR 42 (D-051, D-053, D-054; gold 099131a; merged in PR 42, 1be77b6) and the 23 Nov timetable (stops and shapes, fetched 21 Nov 23:38 UTC), from the 'Run Phase 3 on 2 real days' thread; drawn by scripts/fig_examples_v2.py from scripts/data/*.csv. No street basemap (tile servers unreachable from the build), so maps show route lines and stops only.
Pair: trips 2335764 and 2335879; 43 shared stops, later bus ahead at 26 (overtakes first at stop 17), computed after dropping capped points (D-054). Map colours: route309_dir1_bunching_by_stop_20261123.csv, whole of Monday, bunched / gaps per stop: 20 of 129 (15.5%) at Port Botany to 35 of 122 (28.7%) on Botany Rd at Mandible St and 35 of 123 at Green Square.
28 Dec 2026 review: figures by mode, route 292 and route 309 come from docs/reports/content-check-20261228.md; the rest from R4-01.

References:
- sources.md

## 10. The public site lets anyone check whether the bus turned up

Show that the products are public and usable today.

Source: STATUS.md on main 2f4453b (dashboard live 10 Dec 2026, rebuilt daily at 13:00 Sydney from the 01:00 UTC publish, 7 replay days), D-086 (Cloudflare Pages free plan, built by a GitHub Actions workflow from the public S3 copy), dashboard/README.md and .github/workflows/dashboard-deploy.yml (02:00 UTC = 13:00 Sydney in summer time), docs/12_phase3.md item 8; PRs 79 and 85.
Screenshots of the live site, taken on Mike's Mac (the cloud build cannot reach pages.dev); the numbers visible in them are the live edition on the capture date and are not separate claims on this slide. Drawn by scripts/fig_dashboard.py from scripts/data/dashboard/.
16 Dec (v109, final edition): main 03586b5. R4-01 Final (PR 113, 4d0f0e9; docs/reports/final-report-20261214.md): 30 Nov to 10 Dec, 490,857 of 595,660 scheduled trips judged, 400 ghost trips (0.08%; 44 missing, 356 vanished; bus 387, trains 12, light rail 1) after the D-094 rebuild took the first count from 541 (I-46), 27,076 bus bunching events (route 333 2,100), weekday bus bunched share 4.94% at 4 and 5 pm against 2.78% at 7 am (by-hour table 29 Nov to 12 Dec). Monday 14 Dec 7 to 10 am peak: slowest p95 at most 34.9 s to the committed row (bus trip updates), all 11 feeds under 60 s (PR 110). AWS USD 37.58 before credits to 13 Dec, USD 82.42 of credits left, about USD 57 a month at December's rate; credits run out late Jan to early March 2027; host decision by mid-January 2027 (R4-01 section 3.7 and Next steps). D-096 (PR 107): no demo video at launch; the portfolio card (docs/16_portfolio_card.md) links the dashboard, repo and report. PRs 106 to 115 merged; I-47 and I-48 (gold build memory) fixed by PRs 114 and 115; 14 Dec rebuilt on 03586b5 and published 15 Dec, live gate earliest pass 18 Dec (I-48 row, docs/10_incidents.md). Decisions D-001 to D-097, no D-050: 96.
19 Dec (v114): main 07f1cba. Live gate passed 19 Dec at b9380ad: 12 to 18 Dec green, 7 days in a row, 0 failed checks on any day (STATUS.md, PR 127). I-50: gold DuckDB limit 300 to 350 MB (D-098, PR 125). I-51: metro trip ids no timetable lists counted apart (D-099, PR 126). Site deploy at 02:37 and 06:43 UTC, 1:37 and 5:43 pm Sydney (PR 128); dashboard read-through fixes (PR 129); portfolio card ready to paste (PR 130). Decisions D-001 to D-099, no D-050: 98.
28 Dec (v116): the noon publish starts the site build itself (PR 133); on 25 to 28 Dec the site finished deploying between 12:24 and 12:26 pm Sydney (docs/17_workflow.md). The 02:37 and 06:43 UTC schedule is only a backup.

References:
- sources.md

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

## 12. The data met its targets, and the checks caught what went wrong

Show the quality contract.

The other four checks are duplicate snapshot, schema drift, delay sanity and volume. Capture rate and freshness are built first, in Phase 0.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 13. Running it live changed four assumptions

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

## 14. Spark matched the worker's tables, at about 7 times the memory

Show the architecture choice was tested, not assumed.

Both met the 60 second target, so the faster engine was not needed for any product. The latency bars come from different runs on different machines, so read them as a range, not a race.
Sources: docs/reports/spark-benchmark-20261207.md (R1-04), docs/reports/phase1-gate-pass-20261129.md (R1-03).

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/pull/73

## 15. Ask the network: 18 of 30 at first, 30 of 30 after tuning

Show the third product, the analyst, with an honest reading of its score.

11 Dec, main 57d37ea (PR 90 merged): analyst eval on the 30 Nov to 6 Dec public extract, three runs on the same 30 questions: 18 of 30 strict first run (docs/reports/analyst-eval-20261210.md, b42be3b; 10 misses were the right top row returned as a top-5 list, 3 reference bugs: ties, a zero row, Sydney Trains vs NSW Trains, 1 rounding), 28 of 30 after fixing the reference bugs and asking for answer queries with only the stated rows (analyst-eval-20261210-rerun.md, b8677c8), 30 of 30 after the Codex review fixes (analyst-eval-20261211.md, 772333a, about USD 0.59). docs/15_phase4.md: quote all three; the questions were tuned against, so a fresh held-out set is the honest next measure. Decisions D-001 to D-089 without D-050: 88.
Answers quoted, shortened, from analyst-eval-20261211.md q03 and q29. Model claude-opus-5-5, effort medium (D-089). q16 (NSW Trains vs Sydney Trains) is kept out of the demo. Drawn by scripts/fig_analyst.py.

References:
- sources.md

## 16. AWS has cost USD 37.58 so far, all paid by credits

State the cost model and the scale story.

Write down the break-even point where managed services become cheaper than my own time.
16 Dec (v109): figure redrawn from R4-01 section 3.7 (docs/reports/final-report-20261214.md): AWS Billing cost breakdown read by Mike 13 Dec; EC2 instances 24.87, EC2 other 8.00, VPC 3.43, S3 1.28, total 37.58 (Nov 14.86, Dec to date 22.72); credits USD 120 granted, 82.42 left on 13 Dec; at Dec rate about 43 days (about 25 Jan), at Nov rate to about 1 March; Dec about USD 57 a month, about AUD 85; budget AUD 30 (D-011); paid AWS about USD 40 to 57 and Hetzner about AUD 7 from R4-01 Next steps. Replaces the Phase 0 USD 28 a month estimate. Drawn by scripts/fig_cost.py.
28 Dec (v116): host prices checked again on 27 Dec (docs/15_phase4.md section 7): paid AWS about USD 35 or AUD 54 a month; Hetzner CX33 about AUD 26, listed as maybe not orderable, or CPX22 about AUD 40. The old AUD 7 estimate no longer holds after the 2026 price rises.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/3_decisions.md

## 17. What the results cannot say yet, and what comes next

State the limits plainly and the step that answers each.

Say the limits before someone asks. The one with a deadline is the host.
Sources: R4-01 Limits and Next steps; docs/15_phase4.md section 7.

References:

## 18. The public site lets anyone check whether the bus turned up

Close the main deck: result, evidence, next step, and where to find the work.

The result and evidence repeat slide 6. The bunching share is weekdays only, 29 Nov to 12 Dec (R4-01 does not cut that table to the 11 days); the next steps repeat slide 17.
The appendix follows, in five groups: Data and method; Design as built; Checks and ideas; Plan, cost and decisions; Sources.

References:
- sources.md

## 19. Appendix: the detail behind the story

Signpost the appendix after the close.

Point to the group that answers the question asked.

References:
- sources.md

## 20. The feeds are live, but they are snapshots you poll

Establish that the data is genuinely live and why history must be collected.

Licence is CC BY 4.0 per the FAQ; read the hub's terms before republishing raw snapshots.

References:
- sources.md

## 21. Twelve feeds use 70% of the daily quota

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

## 22. One vehicle poll becomes a bronze row, a silver event and a headway

Follow one record through the medallion layers.

This is the pattern from the Airbnb warehouse deck: follow one record through every layer. Replace it with a real vehicle once silver exists.
Source: project plan §Data model and §Data quality checks, https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 23. A data dictionary covers every column, generated from the code

Show the lakehouse is documented for other people, not only built.

29 Nov: repo main 691dbe8 (PR 54 merged), docs/14_data_dictionary.md, generated by python -m transit_lakehouse.dictionary; tests/test_dictionary.py fails on a missing description or a stale file. Counts summed from its Tables at a glance table: landing 1 (13 columns), bronze 1 (15), silver realtime 5 (89), silver timetable 9 (76), gold 14 (marts 4, products 4, quality 6; 221), public extract 9 Parquet (116): 39 and 530.
The three rules: stop predictions against the trip delay (D-028), REMOVED rows when a trip leaves the feed (D-036), Sydney Trains sends no start_date (D-059).

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/691dbe8/docs/14_data_dictionary.md

## 24. The full lakehouse as built, from feeds to public products

Show the whole target system in one picture, without phase labels.

This is production today. The diagram in the repo README is the same one without third-party logos.
Sources: docs/2_architecture.md, docs/17_workflow.md.

References:
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/2_architecture.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/e591b8f/docs/reports/quota-24h.md

## 25. Bronze: keep every byte exactly as it arrived

Bronze in detail: what the collector writes today and what the light worker registers.

Source: repo 83592ba collector/landing.py (PollRecord fields, raw layout), docs/2_architecture.md, docs/7_data_model.md (storage plan), D-006; volumes from docs/reports/quota-24h.md (D-024). raw_feed_snapshot and static_gtfs_zip columns are the deck's proposed Iceberg shape.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/src/transit_lakehouse/collector/landing.py
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md

## 26. Silver: one row per fact, written only when it changes

Silver in detail: how the light worker turns snapshots into change-only facts.

Source: repo 83592ba docs/7_data_model.md (silver tables, grain, keys, partitioning), D-020 (tolerant proto). Column lists are the deck's reading of the data model's notes, not a committed schema.
Change-only saving measured on the collector, 18 Nov: repo 34ec863 docs/reports/profile-20261118.md.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/3_decisions.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/34ec863/docs/reports/profile-20261118.md

## 27. Gold: small answer tables the products read

Gold in detail: the answer tables and the rules that keep them honest.

Source: repo 83592ba docs/7_data_model.md (gold tables and the never-seen rule); route_reliability from the project plan; fct_/dim_ naming and the dimensions are the deck's proposed star schema.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/83592ba/docs/7_data_model.md

## 28. Each layer picks the cheap open tool that still scales

Record the trade-offs behind the stack.

The plan named Cloudflare R2 for storage; the AWS host makes S3 the Phase 1 default. Orchestration is Dagster or GitHub Actions cron.

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 29. Checked and set aside: route 292’s missing day did not repeat

Make a ghost trip concrete with one real route.

Kept as an example of the method: check a flagged day against the raw files, then see whether it repeats before calling it a finding.
28 Dec 2026 review: figures by mode, route 292 and route 309 come from docs/reports/content-check-20261228.md; the rest from R4-01.

References:
- sources.md

## 30. Eight product angles, mapped by effort and archive needed

Brainstorm map of all angles.

Stretch needs: delay contagion needs weeks of archive and graph modelling over event time; weather lens needs BoM and road-hazard ingestion (check terms); missed connections need a streaming feature store and online inference; the daily brief needs gold marts and grounded numbers only.
Source: Project plan §Creative angles 1–8 (effort); the archive axis is our reading of the plan. https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

References:
- sources.md
- https://github.com/tuannm3812/sydney-transit-lakehouse/blob/6bf0af2/docs/1_brief.md

## 31. Five phases, each with a gate, and launch-ready on 19 December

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

## 32. What this project proves, milestone by milestone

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

## 33. Snowflake or Databricks would cost about 4 to 8 times our stack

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

## 34. 102 decisions logged; the long-term host is still open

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

## 35. Glossary: every term the deck uses

Full glossary for readers of the appendix.

17 Dec (v113, Mike): glossary in the appendix; terms from docs/14_data_dictionary.md, D-007 (capture from the manifest), D-059 (trains never early), quota from the TfNSW FAQ. Drawn by scripts/fig_glossary.py.

References:
- sources.md

## 36. Sources

Source list.


References:
- sources.md

## 37. Sources: the storm, Sydney prior work and platform prices

Sources for the Strathfield case study.

16 Dec (v111): split from the Sources slide (the layout holds at most 8 entries). Each news link was opened 16 Dec: N Globe and News USA Today report trains suspended between Gordon and Hornsby after a tree fell; The Watchers reports the storm only.

References:
- sources.md

## 38. Image credits




References:
