# Claims register

Every numeric claim in the deck, with its source. The deck now rests on measured results: the final report R4-01 (30 November to 10 December 2026; its hourly bunching table 29 November to 12 December), the content check to 27 December, and host prices read on 27 December. The first rows below date from 16 November and are plan estimates or published figures; later sections are measurements, each with its own source. Missing evidence means not recorded, never zero.

| Claim | Value(s) | Unit / scope | Source | Limitation |
|---|---|---|---|---|
| Plan and status date | 16 Nov 2026 | date | plan header; Phase 0 thread | Status changes at each gate |
| Feed refresh | 10 to 15 s; every 15 s (FAQ); at least every 10 s (spec) | seconds | plan §Data access; TfNSW FAQ; GTFS-R spec v2, June 2025 | No official end-to-end latency |
| Licence | CC BY 4.0 | licence | TfNSW FAQ via plan | Check hub terms before republishing raw snapshots |
| Historical release | a few days of bus positions, 2021 | dataset | plan; forum thread 2052 | — |
| Polling everything | 12 feeds every 15 s ≈ 69000 requests/day | requests/day | plan §Constraints | Plan estimate |
| Reported quota | ≈ 60000 requests/day and 5 per second | requests/day | forum thread 1006 (HTTP 503 reports) | Unconfirmed until week 1 |
| Planned cadence | vehicle positions 15 s, trip updates 30 s, staggered 1 s ≈ 52000 requests/day; headroom ≈ 8000 | requests/day | plan §Constraints | Estimate |
| Chart axis | 0 to 70000 | requests/day | deck | Axis maximum only |
| HTTP statuses | 429 and 503 backoff | status codes | Phase 0 request | — |
| Literature years | 2026, 2016, c. 2013 | year | plan §Academic work | Papers summarised from the plan |
| Redpanda retention | 7-day buffer; runs in 1 GB RAM | days / GB | plan §Architecture, §Stack | — |
| Plausibility | implied speed under 150 km/h; NSW bounding box | km/h | plan §Data quality | — |
| Freshness | header timestamp under 120 s old | seconds | plan §Data quality | — |
| Capture rate | at least 99% of expected polls per feed per hour; 99% daily | percent | plan §Data quality, §SLAs | — |
| Referential integrity | match rate above 95% | percent | plan §Data quality | — |
| SLAs | queryable within 60 s; gold complete by 04:00 Sydney time | seconds / time | plan §SLAs | Targets, not measured |
| Data quality checks | 4 of the 8 planned checks shown | count | plan §Data quality | — |
| Cost | VM 4 vCPU, 8 GB: AUD 15 to 25; storage AUD 1 to 4 for about 50 to 150 GB; API 0; ceiling 30; alert 40; managed 10 to 50 times more | AUD/month | plan §Cost and scale | Upper end plotted; storage to be re-estimated |
| Plan length | 8 weeks, 5 phases (Phase 0 week 1; 1 weeks 2–3; 2 weeks 4–5; 3 week 6; 4 weeks 7–8); phases 0 1 2 3 4 | weeks | plan §Phased plan | — |
| Gates | 7 days at 99% capture; DQ green 7 days; 20 hand-checked ghost trips; at least 80% of a 30-question eval | gate | phased-plan.png | — |
| Phase 0 report | after 24 hours: quota and snapshot sizes | hours | Phase 0 request | Not yet run |
| Hash | sha256 | algorithm | Phase 0 request | Identifier, not a measure |
| Angles | 8 angles; MVP angles 1, 2, 8 and 4; stretch 3, 5, 6, 7 | count | plan §Creative angles | — |
| Delay contagion | 30 minutes after a delay at Central | minutes | plan angle 3 | Stretch idea |
| Risks | 4 of the 6 risks shown | count | plan §Risks | — |
| Open decisions | 3 open decisions | count | plan §Open decisions | — |
| Past projects | Project 15 (36127); Active Fire (36126); Airbnb warehouse (94693); SCD Type 2 | subject codes | local repos, read 16 Nov 2026 | — |
| Phases 1–2 | latency and trip_id match rate questions | phase | deck brainstorm | Open questions |
| Sources | spec v2 June 2025; forum threads 1006 and 2052 | citation | sources.md | — |
| Page numbers | 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 | page | builder | Footer and agenda chips |

## Phase 0 live results (added 17 November 2026)

| Claim | Value(s) | Unit / scope | Source | Limitation |
|---|---|---|---|---|
| Status date | 17 Nov 2026; clock started 17:45 Sydney time; earliest pass about 24 Nov | date | STATUS.md; direction notes | — |
| Quota maths | all 7 modes 60480 calls/day vs 60000; 6 feeds 25920 = 43% (43 to 45% measured; 43–45%); 8 feeds 27364 = 46% (D-019) | requests/day | D-004; direction notes | Quota from TfNSW API Basics (Bronze plan) |
| Burst limit | 429 after about 3 requests in 1 s (4th–6th request); throttled to 1 request a second; documented 5/s | requests/s | D-013 | — |
| Capture and freshness | 100% capture on all 6 feeds; p95 freshness 6 to 15 s; 0 limit hits | percent / seconds | direction notes | Early days of the 7-day run |
| Repo | CI green, 27 tests; decisions D-001 to D-018; 18 decisions; 3 bugs fixed live | count | direction notes; repo | — |
| Volume | about 23 GB/day raw; 5.9 GiB/day gzipped; bus trip updates 6.3 MB per snapshot every 30 s, about 83% so 4.9 GB/day; gzip 3.5 to 4.2 times; 10-minute window; 30 GB disk full in about 4 days; grown to 80 GB | GB/day | D-017, D-018 | Daytime extrapolation; 24-hour report pending |
| Hosting cost | EC2 t3.small (2 GB) about USD 23/month incl IPv4; disk about USD 5; USD 100 credit about 4 months; total about USD 28; Phase 1 8 to 16 GB on AWS USD 50+; Hetzner about AUD 21 | USD/month | D-015, D-016, D-018; direction notes | Estimates |
| Feeds | 6 enabled of 7 modes | count | D-004 | — |
| Phases | Phases 1–2, 3–4 | phase | plan | — |
| Dates | 16–17 November 2026 | date | thread | — |
| Decision IDs | D-001 to D-020: D-001 D-004 D-013 D-014 D-015 D-016 D-017 D-018 D-019 D-020 | id | repo docs/3_decisions.md | — |
| Deploy (D-019, commit 1b25b97) | 5 steps; restart only on two HTTP 200; first 300 characters; about 3 minutes; capture window 1 hour; static GTFS every 6 h; alerts every 60 s, SLA 300 s; stuck after 5 minutes; 27364 (about 27,400) calls/day = 46%; 8 feeds; 7-day window one day later; D-019 | runbook | repo D-019; coordinator runbook | No probe results yet |
| Freshness SLAs | p95 at most 60 s positions, 90 s trip updates, 300 s alerts | seconds | repo D-007, D-019 | — |
| Angle map | angles 1–8; D-019 | ids | plan | — |
| Alerts partial decode (D-020) | 7 of 297 entities; 6 snapshots in the first hour; D-020 | entities | repo D-020 | — |
| Tests and PR | 28 test functions at commit 6bf0af2; PR #1 open | count | repo | — |
| Photo credits | QVB 2021; December 2021; York Street 002, 008; CC BY 4.0; CC BY-SA 4.0; CC0; 8:05 (illustrative trip time) | dates | Wikimedia Commons | — |
| Street stats | 5,760 (86,400 s / 15 s) position snapshots a day per feed; 83%; 5.9 GiB; no public realtime archive | count | D-018; TfNSW forum 2052 | derived |
| Quota budget | 17,280 positions; 8,640 trip updates; 1,440 alerts; 4 timetable; 27,364 = 46%; +17,280 light rail and ferries = 44,644 = 74%; 60,480 all 7 modes; 86,400 s; 5,760; 2,880; 4th request 429 | calls/day | D-004, D-013, D-019 | 74% is derived, paths unverified |
| Architecture figure | 7 realtime feeds (8 minus static GTFS); 27,364; 7-day replay; 5.9 GiB; 15 to 60 s | count | D-018, D-019, plan | — |
| Stack cards | Redpanda 1 GB; managed 10 to 50 times the single-VM cost; t3.small 2 GB | ratio | plan §Cost table line 127 | Plan estimate |
| Cost runway | USD 28; 23; 5; 0; USD 100 credit; about 3.5 months; early March 2027; 82% (23 of 28); 30 GB in about 4 days; 8 to 16 GB; USD 50+; AUD 21; AUD 30 | USD | D-015, D-016, D-018; direction notes | March 2027 and 82% derived |
| Prior work timeline | c. 2013 Porto, 2010 GPS, 13.8 stops, 52.5%; 2016 Nashville; 2026 Montreal, 7 months (Sep 2024 to Mar 2025), RMSE 1.85; Aug 2011 GTFS-realtime (22 Aug 2011); Aug 2020 TransitMatters, 4 lines; by 2023 Cal-ITP; Nov 2026 | year | plan §Academic work; Google Developers Blog; Streetsblog 11 Aug 2020; Cal-ITP docs (copyright 2023) | Checked live 17 Nov 2026 |
| Milestones | weeks 1 to 8; week 1 of 8; weeks 2 to 5; 8 feeds; 5.9 GiB; 100% capture; gate about 24 Nov; 20 ghost trips; 80% of 30 questions; 3 skills evidenced (Python, Replay, Quality); 17 Nov | weeks | plan §Phased plan; STATUS.md | Lane placement of light rail and ferries is our assumption |
| Prior work (vertical) | 47% at 15 min; 13.8; 52.5%; 1.85; 7 months; 4 lines; 8 feeds; 17 Nov | mixed | plan §Academic work; Streetsblog 2020; Cal-ITP docs | — |
| Prior work cards | 25% at 1 h; 47% at 15 min; one route pair, 3 days; 1,683 features; 13.8; 52.5%; 2010; 4 lines; 1.85; 7 months; 8 feeds | mixed | plan §Academic work; Streetsblog 2020; Cal-ITP docs | — |
| Sydney prior work | Xian et al. 2024: 1 Jun 2020 to 30 Jun 2022, 25 months, 518 GB, every minute; TfNSW historical API 2021 (Metro, Ferry); bus positions 17 to 21 May 2021, 5 days; GTFS-Observations Aug 2026, 60 s, 14 days raw; since 2022 | mixed | Nature Sci Data s41597-024-03873-1; TfNSW forum 2052 p2, 5844; GitHub READMEs | checked live 18 Nov 2026 |
| Sydney bus archive gap | 4.4 years (30 Jun 2022 to 17 Nov 2026, 4 years 4.5 months) | derived | Xian et al. end date; project start D-019 | derived 18 Nov 2026 |
| Quality SLA figure (slide 12) | 99%; 100%; 95% to 100% axis; 60 s, 90 s, 300 s; 6 to 15 s; at least 4 times faster (60 / 15); 0 stuck feeds since 17 Nov; SHA-256 over 5 minutes; above 95% match; 7-day gate; Phase 0 and 2 | mixed | repo D-007, D-019; plan §Data quality; direction notes | Stuck count is "none so far" from the run notes, not a final figure |
| Phase plan and Phase 0 status figures (slides 14, 15) | day 1 of 7; days 17 to 23 Nov, gate 24 Nov; 8 to 16 GB host; 28 test functions; t3.small; 8 feeds; 6 original feeds; 100%; 99%; 6 to 15 s | mixed | STATUS.md; repo D-015, D-018, D-019; direction notes | Day count is as of 17 Nov, the deck's status date |
| Live findings and volume figures (slides 16, 17) | 60,480 vs 60,000; 7 modes; 6 feeds at 43%; ~3 per second; 1 per second; 23 GB raw; ~4 days; 30 GB; 80 GB; 7 of 297; 18.1 GB (6.3 MB × 2,880, derived); 2,880 = 86,400 s / 30 s; 4.9 GB other raw (23 − 18.1); 4.9 of 5.9 gzipped = 83%; gzip 3.5 to 4.2 times | mixed | repo D-013, D-018, D-020; direction notes | Daytime 10-minute window extrapolated; derived values marked |
| Risk register figure (slide 18) | 2 High, 2 Medium; above 95%; 8 weeks; eight angles; 8 to 16 GB; early March 2027; 0 limit hits; 1 request a second; 6 feeds at 43% | mixed | plan §Risks; repo D-013, D-015, D-018 | "When it bites" lines are our reading of the plan |
| Photo credits | 2019 City of London 3D model (file title); 2013 newsroom; 130 and 140 bus line (file title) | title | Wikimedia Commons file names | Not data claims |
| Ideas figures (slides 19 to 21) | angles 1 to 8; 7 of 297; ~3 per second; 23 GB; 5.9 GiB; 80 GB; 83%; USD 50+; AUD 21; +17,280; 74%; 60 s; 95%; early March 2027 | mixed | plan §Creative angles; repo D-013, D-015, D-018, D-020; cost notes | — |
| Phase status update 18 Nov (slides 14, 15; appendix progress slides) | 18 Nov; day 1 of 7; 100% capture on 8 feeds; 27,400 calls a day; 46% of 60,000; 0 rejections; 24 h report 18 Nov 6 pm; gate 24 to 25 Nov; 33 tests; PR #1 at 385fd4b; 80 GB, about 71 GB free (6:47 pm 17 Nov); 30 GB; 287 MB; 5 minutes; 7 of 297; p95 6–12 s, 7–15 s, 78 s, SLA 300 s; 5.9 GiB/day; 175 GB/month vs 50–150 GB; about 12 days runway; 8–16 GB | measured / projected | progress snapshot of 18 Nov (collector checks on EC2); repo STATUS.md and D-015 to D-020 at 385fd4b | Snapshot 18 Nov 09:45 Sydney; the quota figure is projected until the 24 h report |
| Closing slide contact | 3812 (part of the GitHub user name in the repo link) | identifier | https://github.com/tuannm3812/sydney-transit-lakehouse | Not a data claim |
| Phase 0 checklist slide (appendix) | 15 of 19 done; 4 pending; 15 s / 30 s polling; 6 paths 200; 80 GB; 46%; 74%; 18 Nov 6 pm; 17 to 23 Nov; 24 to 25 Nov; 8 to 16 GB | measured / plan | repo STATUS.md at 385fd4b (checklist, 17 Nov); progress snapshot 18 Nov 09:45 | Checklist items paraphrased from STATUS.md |
| Draft task tags, Phases 1 to 4 (appendix) | weeks 2 to 3, 4 to 5, 6, 7 to 8; 8 to 16 GB; above 95%; 04:00; 7 straight days; 20 trips; 80%; 30-question; 2-minute | plan | sources/sydney-transit-lakehouse-plan.md (§Data quality, §Phased plan, §Portfolio deliverables); phased-plan figure | Drafts, not commitments |
| Phase 1 to 4 detailed plans (appendix) | weeks 2 to 3, 4 to 5, 6, 7 to 8; 8 to 16 GB; AUD 21; USD 50+; about 12 days on 80 GB; 1 GB of RAM; 17 Nov; above 95%; 150 km/h; minus 30 to plus 180 minutes; 3 standard deviations; 4 weeks; 3 hours; 60 s; 04:00; 7 straight days; 20 trips; 30-question; 80%; 2-minute | plan | sources/sydney-transit-lakehouse-plan.md; repo D-015, D-018, D-020 | Drafts, not commitments |
| Detailed architecture (slide 10, architecture-detail.png; README copy architecture-readme.png) | 15 s, 30 s, 60 s, 6 h cadences; 60,000 calls a day; 27,400 calls a day; t3.small; live since 17 Nov; 429 and 5xx backoff; 2 GB host; light worker + on-demand Redpanda/Spark benchmark; Iceberg on object storage; bronze raw + manifest; silver and gold table names | mixed | repo 83592ba docs/2_architecture.md, docs/7_data_model.md, D-014, D-016, D-019, D-023; rows above | Planned stages labelled by phase; storage provider left open (D-014 R2 vs AWS) |
| Appendix target design (arch-full, medallion; architecture-full.png, medallion-etl.png) | 15 s, 30 s, 60 s, 6 h; 60,000 and 27,400 calls a day; 429, 5xx; disk holds 7 days; capture SLA 99%; table and column names; dims dim_route, dim_trip, dim_stop, dim_date (proposed) | mixed | repo 83592ba docs/2_architecture.md, docs/7_data_model.md (Sources, Layers, Storage plan), D-019 to D-023; plan §Data model (route_reliability) | Target design, no phase labels; star-schema dimensions are a proposal |
| Appendix arch-full upkeep box | cheaper class after 30 days; 3 facts, 4 dimensions | days / count | repo 83592ba docs/7_data_model.md §Storage plan; fig_medallion.py star schema | Dimensions proposed |
| Medallion slide snapshot sizes and SLAs on arch-full | bus p50 162 kB; bus p50 2.7 MB; 466 kB; 287 MB; capture 99% an hour; queryable in 60 s; gold by 04:00 | kB / MB / % / s / time | repo 83592ba docs/7_data_model.md §Sources (17 Nov); plan §SLAs, §Data quality | Sizes measured 17 Nov; SLAs are targets |
| Phase 1 per D-023 (slides 3, 9, 10, 13, 14, 22, 25-27, 33) | light worker always on in 2 GB; Redpanda and Spark on demand as a benchmark; Spark 8 to 16 GB while running | GB | repo 83592ba docs/3_decisions.md D-023 (18 Nov), D-015, D-016 | Planned |

## 24-hour report update (18 Nov 2026)

Source for every row: repo PR #9, `docs/reports/quota-24h.md` and D-024 (commit e591b8f), window 17 Nov 07:12 to 18 Nov 07:12 UTC.

| Claim on the face | Value | Slides |
|---|---|---|
| Requests in 24 h, quota share | 27,339 (27,342/day), 46% of 60,000 | 6, 15, 25, 10, 31 (rounded to about 27,300) |
| Rate or quota rejections | 0 of 27,339 | 6, 15, 25 |
| On disk per day after gzip | 4,942.13 MB = 4.9 GB | 3, 4, 9, 10, 15, 17, 21, 27 |
| Received per day (new bytes) | 15,757.30 MB = 15.8 GB | 3, 15, 17, 21 |
| Gzip ratio overall | 15,757 / 4,942 = 3.2× | 17 |
| Bus trip updates raw per day | 11,848.92 MB = 11.8 GB; mean 4.1 MB × 2,881 | 17 |
| Bus trip updates on disk | 3,376.23 MB = 3.4 GB, 68% of 4,942 | 3, 4, 17, 21 |
| Bus trip updates p50 / p95 | 4.69 MB / 8.92 MB | 17, 32 |
| Other feeds raw per day | 15,757 − 11,849 = 3.9 GB; static timetable 0.86 GB | 17 |
| p50 sizes on slide 32 | bus VP 288.3 kB, bus TU 4.69 MB, alerts 467.0 kB, static 286.25 MB | 32 |
| Disk runway | 67 GB free ÷ 4.94 GB/day ≈ 13–14 days, about 1 Dec (D-024) | 3, 15, 17, 22, 27 |
| Capture and freshness | 100% all 8 feeds; p95 ≤ 14 s realtime, 86 s alerts (STATUS.md at e591b8f) | 3, 15 |
| Phase 0 checklist | 16 of 19 ticked (STATUS.md at e591b8f) | 25 |
| Day 2 live | 18 Nov is day 2 of the 7-day run | 14, 15 |

Kept as dated history: slide 16 still shows the first 10-minute sample (23 GB raw, 16–17 Nov) and labels it as the first sample; slide 35 keeps the configured 27,364 calls/day from the 17 Nov deploy.

## SCD2 explainer (slide 33, 18 Nov 2026)

| Claim on the face | Basis |
|---|---|
| Route R1, route_sk 101/102, Central/Town Hall, Dec 2026 dates | Illustrative example, labelled on the face; not a measurement |
| Raw snapshot files kept as landed (Type 0, live) | repo 83592ba docs/7_data_model.md, raw zone |
| Service alerts SCD2 (in plan) | project plan, D-020 row on the Phase 1 plan slide |
| Timetable versions (in plan) | docs/7_data_model.md: timetable_* per version keyed by zip sha256 |
| dim_route, dim_stop SCD2 (proposed) | This deck's proposed star schema (slide 32) |

## Layer detail slides (bronze, silver, gold; 18 Nov 2026)

| Claim on the face | Basis |
|---|---|
| Manifest columns (feed … headers) | repo 83592ba collector/landing.py PollRecord |
| raw/feed=/date=/hour=, UTC partitions, atomic writes, sha256 skip | landing.py, docs/2_architecture.md, D-006 |
| 15.8 GB received / 4.9 GB on disk per day | quota-24h.md, D-024 |
| Disk 7 days, object storage every file, cheaper after 30 days | docs/7_data_model.md storage plan |
| Silver tables, grain, keys, change-only rules, partition/sort, zstd | docs/7_data_model.md |
| TripDescriptor field 7 string | docs/7_data_model.md, D-020 |
| Gold tables, never-seen rule, ⅓ bunching threshold, lead buckets, "timetable honesty" | docs/7_data_model.md |
| route_reliability measures | project plan (as on slide 32) |
| fct_/dim_ names, dims, SCD2 dims, bronze table columns | deck proposal, dashed or noted as such |

## Layer slides v4 (18 Nov 2026)

| Claim on the face | Basis |
|---|---|
| Per-feed on disk MB/day: bus TU 3,376; static 860; bus VP 401; trains TU 85; trains VP 85; alerts 75; metro TU 52; metro VP 9 | quota-24h.md "on disk/day" column (D-024), rounded |
| Bus trip updates 3.4 GB/day, two thirds of disk | 3,376 / 4,942 = 68% |
| Change-only panel (08:00:00 to 08:01:30, 08:05/08:07) | Illustrative example, labelled on the face |

## Progress update 19 Nov 2026 (D-025, D-026)

| Claim on the face | Value | Source |
|---|---|---|
| 12 feeds, light rail (L1) and ferries live 18 Nov | 4 new feeds | D-025, repo 82e200b |
| Projected calls/day, 12 feeds | 41,764 = 27,364 + 14,400 (70% of 60,000) | D-025 |
| 80% guard | 48,000 calls/day | D-025 |
| Raw offload to S3 hourly since 18 Nov, Glacier IR after 30 days, prune off | | D-026, docs/8_offload.md; first upload reported by collector thread 18 Nov 15:01 UTC (513 objects, 6.13 GB; not on the face) |
| Gate 24 Nov (original 8), 25 Nov (new 4) | | STATUS.md 82e200b, D-022, D-025 |
| Phase 0 checklist 17 of 19 | | STATUS.md 82e200b |
| Day 3 live, 19 Nov | calendar | |

## Committed evidence reports (repo 34ec863, PR #13)

| Claim on the face | Value | Source |
|---|---|---|
| Change-only saving, train trip updates | 6.2× (8 am), 10.2× (2 pm), 27.4× (3 am) | docs/reports/profile-20261118.md |
| Change-only saving, bus trip updates | 2.0×, 3.4×, 5.8× (face: 2–3.4× by day) | same |
| Change-only saving, bus positions | 1.2×, 1.2×, 1.1× (face: 1.2×, keep all) | same |
| A delay change updates every later stop | stated as the likely cause in the report | same |
| First S3 upload | 513 objects, 6,128,977,423 bytes (6.13 GB), 0 failed, 18 Nov 14:57–15:01 UTC | docs/reports/offload-20261118.md |

## Status refresh 21 Nov 2026 (repo main 02a3e34; decisions D-027 to D-032)

| Claim on the face | Value | Source |
|---|---|---|
| Day 2 capture, lowest feed | 99.58% (service alerts); all 12 feeds ≥ 99% | STATUS.md daily log, day 2 (19 Nov UTC) |
| Day 1 dates on the tile | 17 Nov (partial) and the 24 h window to 18 Nov 07:12 UTC, 100% | STATUS.md daily log |
| 5-minute gaps on 4 feeds from a one-off 401 | gaps 315–360 s, 14:44–14:45 UTC 19 Nov | STATUS.md day 2; D-031 |
| Day 2 counts toward the gate | Mike, 21 Nov | D-031 |
| Offload so far | 36 hourly runs, 801 objects, 0 failed | STATUS.md day 2 row |
| Local prune keeps 3 days, from 22 Nov | scheduled, first run 22 Nov 01:40 UTC | D-026 (keep 3 days); schedule reported by the repo thread 21 Nov, not yet in a repo report |
| 95 tests | passing on main 8c82448 | reported by the repo thread; 93 test functions counted on main (parametrised cases make 95) |
| Server redeployed to main on 21 Nov | 9a8185f, 11:38 UTC | reported by the repo thread |
| 32 decisions | D-001 to D-032 | docs/3_decisions.md |
| Worker memory under a 900 MB cap | realtime about 530 MB, timetable about 737 MB | STATUS.md Phase 1 list |
| Replay identical | 30 of 30 table-hours | STATUS.md, R1-01 docs/reports/worker-dryrun-20261119.md |
| Bus stop predictions relative to trip delay | 55% of rows at peak | D-028 |
| Phase 1 tasks ticked as built | snapshot, vehicle_position, stop_prediction, alert, timetable, compaction/expiry, memory fit | STATUS.md Phase 1 list; D-027 to D-030, D-032 |

## Gate restart, 21 Nov 2026 (branch docs/day3-outage-gate 0703fdf, PR #18, not yet merged)

| Claim on the face | Value | Source |
|---|---|---|
| Day 3 lowest feed | 93.82% (bus TU); 10 of 12 feeds failed | STATUS.md day 3 row, PR #18 |
| TfNSW outage | 502s 14:26 to about 15:02 UTC 20 Nov, about 36 minutes | STATUS.md day 3; D-033 |
| Strict gate, clock restarts | Mike, 21 Nov | D-033 |
| Earliest pass | about 27 Nov 16:00 UTC = 28 Nov 3 am Sydney | STATUS.md gate line; D-033 |
| Day 4 so far | 99.97% lowest, 13 h, all 12 feeds pass | STATUS.md day 4 row |
| Restarted week tiles 21–27 Nov, "1 of 7" to "7 of 7" | day tiles approximate the window 20 Nov 16:00 to 27 Nov 16:00 UTC | derived from D-033 |
| 33 decisions | D-001 to D-033 | docs/3_decisions.md on the PR branch |
| Summary chart axis | 90–100%, labelled on the face | design choice; values from STATUS |

Rechecked 21 Nov 14:10 UTC: PR #18 merged unchanged from 0703fdf; the gate-restart figures above match main (ee5b924 and later). The only other change reconciles the D-032 compaction counts, which the deck does not use.

## Phase 2 groundwork and live alerts, 22 Nov 2026 (PR 22 branch claude/project-thread-f85f65 at 4e6c668, not yet merged; PR 21 merged, main 2ae606f)

| Claim on the face | Value | Source |
|---|---|---|
| dbt nodes pass | 33 of 33: 1 seed, 13 models, 19 tests | R2-01 docs/reports/marts-dryrun-20261121.md, Tables built |
| Timetable match, bus | 99.71% of 9,639 realtime trips, 18 Nov service day; bar 95% | R2-01 section 3.2; D-035 |
| Bus to stop at the observed arrival | median 48 m over 132,153 arrivals; 568 m at the timetabled time | R2-01 section 3.3 |
| Within 150 m | 95.9% | R2-01 section 3.3 and 3.7 |
| Delays within -30 to +180 min | 99.9% | R2-01 section 3.3 |
| Trip-left rows | 5,380 REMOVED rows, 4,716 last-stop arrivals; 664 = 5,380 − 4,716 (derived) | R2-01 section 3.7; D-036 |
| On time at last stop vs other stops | 49.4% vs 66.4%, 1 min early to 5 min late | R2-01 section 3.7 |
| Outcomes judged | 283 trips | R2-01 section 3.5 |
| Window | 17 Nov 16:00–17:00 and 21:00–22:00 UTC (3 am and 8 am Sydney), buses only | R2-01 front matter |
| trip_id risk lowered to Medium | deck judgement from R2-01 findings ("the top risk ... holds for buses") | R2-01 Findings |
| Push alert when a feed goes silent | checks watch every 5 min via cron (D-034); topic never shown | D-034, main 2ae606f |

## 22 Nov 2026 update (main d28b589)

| Claim on the face | Value | Source |
|---|---|---|
| Push alerts, check every 5 minutes, silent feed or low disk | live on the server since 22 Nov; test confirmed on Mike's phone 03:51 UTC | D-034; docs/10_incidents.md I-16 |
| Daily prune running since 22 Nov, keeps 3 days | first run 22 Nov 01:40 UTC | STATUS.md (approved 21 Nov); run figures (377 hours, 8.06 GB, 58 GB free) are server-log only and not on the face |
| Day 4 passed on all 12 feeds | full day reported by the repo thread (lowest 99.98%, not on the face); STATUS has 99.97% over the first 13 h, used in the summary chart | STATUS.md day 4 row; repo thread 22 Nov |
| Restarted week 2 of 7 on 22 Nov | calendar from D-033 | D-033 |

## 22 Nov 2026, server figures now in STATUS (main d4bec68, PR #24)

| Claim on the face | Value | Source |
|---|---|---|
| Day 4 lowest feed | 99.98% (light rail VP), all 12 feeds pass | STATUS.md day 4 row |
| Stuck-feed warning | light rail trip updates unchanged 27 min overnight, 21 Nov (warning, not a failure) | STATUS.md day 4 row |
| First daily prune | 377 hours, 8.06 GB freed, 0 failed, 58 GB free, 22 Nov 01:40 UTC | STATUS.md, server offload.log |

## Whole-deck sweep, 22 Nov 2026 (main d4bec68)

| Claim on the face | Value | Source |
|---|---|---|
| About 41,800 calls a day (slides 10, 32) | 41,764 rounded | D-025 projection, 12 feeds |
| 11 realtime feeds (slide 10) | 10 position and trip-update feeds plus service alerts; the 12th is the static timetable | D-025 feed list |
| VM disk keeps the last 3 days (slide 32) | daily prune | D-026; STATUS.md |
| SCD2 built for alerts and timetable versions (slide 37) | silver.alert type-2 history; timetable versions | D-029, D-030 |
| Built task tags (slide 26), milestone statuses (slide 9) | worker, bronze/silver, gold marts and tests | STATUS.md Phase 1 list; docs/11_phase2.md work items 1–7 (PR 22 branch 4e6c668) |
| Ghost-rate operator filter, regional NSW 45% | R2-01 Findings | docs/reports/marts-dryrun-20261121.md |

## Cost slide S3 line, 22 Nov 2026

| Claim on the face | Value | Source |
|---|---|---|
| S3 raw archive about USD 5 a month after 3 months (face: "by February") | estimate, raw to Glacier IR after 30 days | D-026 |
| Bar scale USD 33 = 28 now + 5 S3 estimate | derived | D-026, cost slide |
| 80 GB is enough with 3 days kept | 58 GB free after the first prune | STATUS.md, 22 Nov |

## Status update, 23 Nov 2026 (main 6451a62: PRs 22, 26, 27 merged)
| Claim on face | Slides | Source |
|---|---|---|
| Day 5 (22 Nov) 100% on all 12 feeds; gate 3 of 7, "2 clean days in" | 3, 14, 15 | STATUS.md daily log, day 5 row |
| Daily prune keeps 3 days, 0 failed, 59 GB free | 15 | STATUS.md day 5 row (prune 23 Nov) |
| Short TfNSW outages allowed, capped at 30 min a day (and 2 a week) | 15, 18, 41 | docs/3_decisions.md D-037; docs/10_incidents.md I-18 (23 Nov 02:35–02:52 UTC) |
| 37 decisions, to 23 Nov | 41 | docs/3_decisions.md, D-001 to D-037 |
| Server rehearsal on one real S3 hour, 23 Nov: replay peak 411 MB of a 700 MB cap | 27 | docs/10_incidents.md I-19 (verify OOM, fixed in PR 26; renumbered from a duplicate I-18 in PR 28, main a869ede) |
| Phase 1 worker and Phase 2 groundwork merged to main | 27, 28, 29 | git log origin/main: PR 22 b260b84, PR 26 88afe7f, PR 27 6451a62 |

Kept off the face (not in the repo yet): rehearsal 130 s and 1,719 files, compaction 132 to 4 files, verify about 115 MB on 5.6 M rows. Note: the coordinator relayed the 23 Nov outage as about 5 to 8 minutes; the repo records 02:35–02:52 UTC, so no duration is on the face.

## Gold review, 23 Nov 2026 (PR 30, commit 5e52b98, awaiting merge)
| Claim on face | Slides | Source |
|---|---|---|
| A review caught 4 bugs before the first full day; fixes awaiting merge | 29 | PR 30 commit 5e52b98 "fix four correctness bugs found in review (D-038)"; tests/test_gold_network.py |
| Light rail feed is Inner West only, ferry feed Sydney Ferries only; other operators not judged, never ghosts | 28, 29 | PR 30 docs/3_decisions.md D-038; docs/11_phase2.md |

Kept off the face: "125 tests pass" (relayed, not recorded in the repo). Recheck slides 28 and 29 when PR 30 merges (D-038 then makes 38 decisions on slide 41).

## Next-step roadmap (slide 22), 24 Nov 2026
All figures reuse registered claims: gate about 28 Nov (STATUS.md, D-033/D-037); 411 MB of a 700 MB cap (I-19); first marts on real bus hours (R2-01); 4 bugs found, fixes in review (PR 30, D-038); Spark 8 to 16 GB and credits to early March 2027 (cost slide); 2 GB host (t3.small, D-016).

- 24 Nov: PR 30 merged (main 15b8bfa); slide 29 "all now fixed", slide 41 "38 decisions" (docs/3_decisions.md D-001 to D-038).

## Revised plan, 24 Nov 2026 (main 46db24c, PR 32)
| Claim on face | Slides | Source |
|---|---|---|
| Launch about 20 Dec (was about 10 Jan); P0 gate ~28 Nov, P1 ~2 Dec, P2 ~9 Dec, P3 ~13 Dec | 9, 14, 22, 30, 31 | STATUS.md "Revised plan" section; D-039 to D-044 |
| Phase 2 clock starts at go-live; S3 backfill on deploy; benchmark one day ~3 Dec; Phase 3 now on replayed S3 hours; Evidence dashboard | 9, 14, 22, 27, 30, 41 | D-039, D-040, D-041, D-042, D-044 |
| 44 decisions | 41 | docs/3_decisions.md D-001 to D-044 |
Phase bar start dates for P2 (30 Nov), P3 (25 Nov) and P4 (7 Dec) come from the approved plan doc (https://claude.ai/artifact/BxXfaEARRBLeaJhvVQGAT9), not the repo.

## Phase 3 first real days, 24 Nov 2026 (R3-01 interim; branch claude/project-thread-okpzdc at 47a3307, gold 9928028, not yet merged)
| Claim on face | Slides | Source (docs/reports/phase3-realdays-20261124.md) |
|---|---|---|
| 166 of 45,521 judged trips missing Mon 23 Nov, 0.36% | 18, 31 | Summary; "Where the ghosts are" total row |
| 161 of 166 Busways North West | 18 | "Where the ghosts are" |
| Routes 293 23/24, 292 66/97, 523 23/47, 524 23/50, 513 15/34 | 18 | route table |
| Sunday 22 Nov: 3 trips missing network-wide | 18 | route section |
| 40 hand-check trips, 0 pipeline_miss | 18, 31 | hand-check table |
| 2,844 bunches Mon; 1,198 start 3 to 7 pm (42%); hourly counts 6 am to 7 pm | 18, 31 | bunching table and hourly chart |
| Ferries and metro no bunched gap | 18 | bunching section |
| Vanished 2,819 to 55 after D-047 | 18 | "Three rules fixed" |
| 48 Sydney hours, positions every 30 s | 31 | dashboard extract table |

- 25 Nov: R3-01 merged in PR 33 (main 5a1b918), report unchanged from 47a3307; Evidence dashboard built, not hosted (dashboard/ on main).

## Paid platform comparison (slides 40-41, v87; estimates, list prices read 24 Nov 2026)
| Face claim | Basis | Source |
|---|---|---|
| Budget stack about USD 33 | 28 now + 5 S3 estimate (cost slide) | D-026, cost slide |
| AWS-native USD 35 to 60 | VM 28 + S3 5 + Athena USD 5/TB on small scans; Glue USD 0.44/DPU-h, 2 DPU min, 1-min min (hourly Glue jobs about USD 21) | aws.amazon.com/athena/pricing, aws.amazon.com/glue/pricing |
| BigQuery USD 35 to 55 | VM + S3 + about USD 5-20: USD 6.25/TiB with 1 TiB/month free, batch loads free, storage about USD 0.023/GiB-month, 10 GiB free; cross-cloud egress not priced | cloud.google.com/bigquery/pricing |
| Snowflake USD 120 to 200 | about 42 credits x USD 2.75 (AWS Sydney Standard, XS 1 credit/h, 60 s min per resume) about USD 115 + storage USD 25/TB-month + VM + S3; Snowpipe excluded | snowflake.com/pricing/pricing-guide; docs cost-understanding-compute |
| Databricks USD 120 to 250 | about USD 115 in DBUs (Jobs serverless 0.35, SQL serverless 0.70, 2X-Small 4 DBU/h; AWS US East Premium) + VM + S3 | secondary sources (OWOX, Oct 2026; costanalyst.ai); official page script-rendered |
| "about 4 to 8 times" | 120/33 = 3.6; 250/33 = 7.6 | derived |
| 150 GB raw a month; about 5 GB a day | 4.9 GB/day x 30 | Phase 0 capture volume |
| 60 s per resume; first 1 TiB free; 2 DPU minimum; Glue catalog free to 1M objects | official pricing/docs pages above | as listed |

## R3-01 refresh (v89, 25 Nov 2026): D-048 on main e46133d, hand-check fixes D-052 in PR 39 (head cff027a, report tables at 8ae76fa)
| Face claim | Value | Source |
|---|---|---|
| Never appeared, Mon 23 Nov | 0.44%, 166 of 37,336 judged | R3-01 "Where the ghosts are" total row |
| Route shares | 293 23/25 92%; 292 66/98 67%; 523 23/43 53%; 524 23/46 50%; 513 15/30 50% | same table |
| Busways North West | 161 of 166 | R3-01 |
| Hand-check | 40 trips, 0 lost by the pipeline | R3-01, D-052 |
| Bunching 2,844 / 1,198 / 3 to 7 pm / 301 / 338 | PROVISIONAL, D-051 (PR 38) pending; marked provisional on face | R3-01 bunching section |

## Free offers (slide 42, v90; official pages read 25 Nov 2026)
| Face claim | Source |
|---|---|
| AWS USD 100 at sign-up, up to USD 100 more; plan ends 6 months after sign-up | aws.amazon.com whats-new 2025/07 free plan |
| "hosting paid to about mid-May, not early March" | derived: USD 200 / USD 28 a month exceeds the plan end, 6 months from 17 Nov 2026; assumes the extra USD 100 not yet claimed |
| Only free-tier instance types | D-016 |
| Databricks Free Edition no cost, no commercial use, daily quota | docs.databricks.com free-edition-limitations (updated 16 Nov 2026) |
| Databricks 14-day trial up to USD 400 | AWS Marketplace prodview-wtyi5lgtce6n6 |
| Snowflake 30-day trial, no card; AI features need a card | docs.snowflake.com admin-trial-account |
| BigQuery 1 TiB queries a month, 10 GiB, no card; sandbox tables expire 60 days; USD 300 trial needs a card | docs.cloud.google.com bigquery sandbox (10 Nov 2026), docs.cloud.google.com/free (13 Nov 2026) |

## Bunching final (v90; D-051 on main 0d324de, report at 9c3ff64, PR 39 head 858bc8f)
| Face claim | Value |
|---|---|
| Monday bunches | 3,184; 1,374 start 3 to 7 pm (43%); 1,770 include an overtake (56%) |
| Share of bus gaps bunched by hour, Mon | 6am 2.6 ... 8am 4.5, 4pm 5.4 (peak), 8pm 1.4 (%) |
| Supersedes provisional 2,844 / 1,198 | |

## Worked examples (slides 19-20, v91; gold export on PR 42, D-051/D-053/D-054, not merged when added; files copied to scripts/data/)
| Face claim | Value | Basis |
|---|---|---|
| Route 292 never appeared | 66 of 98 judged (67%) | ghost_route292_20261123.csv, computed by fig_examples.py |
| Last tracked City-bound trip | 8:58 am; all 25 judged trips after it never appeared | same |
| Hand-check | Mike agreed with all 40 readings | PR 39 (ec95b5f) |
| Route 309 pair | timetabled 20 min apart, left Port Botany 3 min apart; 43 shared stops, later bus ahead at 26 | bunching_route309_dir1_20261123.csv (refreshed 25 Nov), clamped points dropped |
| Redfern convoy | 5 buses in 9 min from 4:48 pm after 12 min with none | same, computed |

## R3-01 on D-053/D-054 (v92; PR 42 head 39fc8e2, report at 099131a, not merged when applied)
| Face claim | Value |
|---|---|
| Never appeared, Mon 23 Nov | 0.45%, 166 of 37,248 judged (routes unchanged) |
| Monday bunches | 2,274; 1,003 start 3 to 7 pm (44%); 1,083 include an overtake (48%) |
| Share of bus gaps bunched by hour, Mon (%) | 6am 0.9, 7am 2.8, 8am 3.9, 9am 3.2, 10am 1.8, 11am 1.3, 12pm 1.6, 1pm 1.8, 2pm 1.6, 3pm 3.2, 4pm 4.3, 5pm 4.2, 6pm 3.5, 7pm 1.5, 8pm 1.1 |
| Supersedes 0.44% / 37,336 and 3,184 / 1,374 | |

## Examples v2 with maps (v93; data: PR 42 gold 099131a, 23 Nov timetable stops/shapes; scripts/data/)
| Face claim | Value | Basis |
|---|---|---|
| Route 292 by outcome | To City 15 ran / 34 never / 13 not judged; To Marsfield 17 / 32 / 13 | ghost_route292_20261123.csv |
| Ran windows | City-bound 5:55 to 8:58 am; Marsfield-bound 2:35 to 8:38 pm | same |
| One service | all 66 in one timetabled service; 121 other trips of it ran | R3-01 section 3.5 (PR 42) |
| Route 309 bunching by stop | 15% (20/129, Port Botany) rising to 29% (35/122 Mandible St; 35/123 Green Square) | route309_dir1_bunching_by_stop_20261123.csv |
| Pair | left 3 min apart vs 20 timetabled; 43 shared stops; overtakes first at stop 17 | bunching_route309_dir1_20261123.csv |
| Redfern | 12 min gap, then 5 buses in 9 min | same |

## Days 6-8 (v95; STATUS.md on main 6625e13, PR 44)
| Face claim | Value |
|---|---|
| Day 6, 23 Nov | 99.31% lowest feed (bus TU), within D-037 allowance |
| Day 7, 24 Nov | 100.00% all 12 feeds |
| Day 8, 25 Nov | 100.00% capture; ferry feeds empty snapshot 16:22-18:35 UTC exempt from freshness (I-22, D-055), passes once deployed |
| "5 clean days", "days 4 to 8 passed" | days 4-8, 21-25 Nov |
| Gate about 3 am 28 Nov | earliest pass about 27 Nov 16:00 UTC |

## v96, 28 Nov 2026: Phase 0 gate passed (main c37969f, PR 51)

| Claim on the face | Source |
|---|---|
| Gate passed 28 Nov; all 12 feeds above 99%; lowest 99.84% (bus TU) | D-058; STATUS.md day 10 row; R0-02 docs/reports/phase0-gate-20261128.md; gate check 28 Nov 00:28 UTC over 21 Nov 00:28 – 28 Nov 00:28 UTC, exit 0 |
| Day 9, 26 Nov | 99.93% lowest feed (service alerts), STATUS.md |
| Day 10, 27 Nov | 99.58% lowest feed (service alerts), STATUS.md |
| "Days 4 to 10 all passed" | STATUS.md days 4-10, 21-27 Nov |
| Worker deployed 28 Nov; S3 history replays first from 17 Nov | fb2d0ae deploy (coordinator relay of Mike-approved deploy); D-056 oldest-first backfill |
| Replay 30 of 30 table-hours identical | STATUS.md Phase 1, R1-01 |
| 19 of 19 Phase 0 tasks done | STATUS.md checklist, gate rows ticked at c37969f |
| 57 decisions logged | docs/3_decisions.md at c37969f: D-001 to D-058, no D-050 |

## v98, 29 Nov 2026: Phase 1 live
| Claim on the face | Source |
|---|---|
| Light worker live 29 Nov; history back to 17 Nov; backfill no errors | Coordinator relay 28 Nov 22:31 UTC (server-side; repo record pending) |
| Nightly gold waits for the per-day build (D-060) | D-060 on main 835b881; relay: nightly build off until deployed |
| 59 decisions logged | docs/3_decisions.md at 835b881: D-001 to D-060, no D-050 |

## v100, 29 Nov 2026: data dictionary slide (PR 54, 61f3275; merged as 691dbe8, same file)
| Claim on the face | Source |
|---|---|
| 39 tables and files, 530 columns, six layers | docs/14_data_dictionary.md header and Tables at a glance (summed: 1+1+5+9+14+9 = 39; 13+15+89+76+221+116 = 530) |
| Landing 1 manifest 13; bronze 1 table 15; silver realtime 5 / 89; silver timetable 9 / 76; gold 14 / 221 (4 marts, 4 products, 6 quality); public 9 Parquet / 116 | same table |
| Type, unit, null rule, meaning, source field per column; generated; test fails on missing description | same file, header; tests/test_dictionary.py |
| Three rules | same file: D-028, D-036, D-059 sections |

## v101, 29 Nov 2026: first Phase 1 gate check (main ffe93ea, R1-02, D-061)
| Claim on the face | Source |
|---|---|
| Worker live 29 Nov; history back to 17 Nov | STATUS.md: backfill finished 28 Nov 17:14 UTC, worker started 22:23 UTC (now in the repo; was relay-only in v98) |
| First check: 54 replayed table-hours identical (before the OOM stop) | STATUS.md Phase 1, R1-02 |
| Two misses (memory, latency) fixed in code; rerun next | R1-02, D-061: compaction OOM at 650 MB (I-24), bus TU p95 62.0 s at 60 s loop; deploy pending |
| 60 decisions logged | docs/3_decisions.md: D-001 to D-061, no D-050 |

## v102, 30 Nov 2026: Phase 1 gate passed (main 666a2f0; R1-03, D-064)
| Claim on the face | Source |
|---|---|
| Phase 1 gate passed 29 Nov | D-064, R1-03 docs/reports/phase1-gate-pass-20261129.md, STATUS.md |
| 672 of 672 table-hours identical; replay peak 562 MB of a 650 MB cap | R1-03 summary |
| Gold builds one service day at a time | D-060 |
| Gate check judges every mode, every day | D-057, STATUS.md Phase 2 |
| Benchmark rehearsed on a real peak hour | D-062: 25 Nov 8 am hour, 28 of 28 table-hours identical |
| 67 decisions logged | docs/3_decisions.md at 666a2f0: D-001 to D-068, no D-050 |
| Held off the face (relay only): 697 M stop predictions; Monday-peak latency within 60 s; deployed at 666a2f0 | not in the repo at 666a2f0 (STATUS.md weekday-peak item still open) |

## v104, 7 Dec 2026: Spark benchmark day (PR 73, 5006c9f; R1-04, D-083)
| Claim on the face | Source |
|---|---|
| 2 Dec replayed on an 8 GB instance (m7i-flex.large) | R1-04 front matter |
| Flat-out replay: Spark 3.7 h, worker 47 min | R1-04 summary and section 3.2/3.3 |
| Peak memory: Spark 6.0 GB (6,030 MB), worker 789 MiB | R1-04 peak table and section 3.3 |
| Spark p95 broker-to-commit 8.2 to 19.4 s per feed at real time | R1-04 section 3.1 |
| Worker within 26.8 s at its gate | R1-03 / D-064 (pre-commit stamp; different instrument, noted in speaker notes) |
| 672 of 672 table-hours identical against both Spark runs | R1-04 section 3.4 |
| 50 snapshots a batch; 400 and 100 killed at 6 GiB | R1-04 section 3.2 |
| "6 times the memory" | R1-04 summary ("about 6 times the memory") |
| Light worker stays production; Spark stays a benchmark | D-083 |
| 82 decisions logged | docs/3_decisions.md on PR 73: D-001 to D-083, no D-050 |

## v105, 7 Dec 2026: Phase 2 gate (main 4343aac; R2-02, D-080, D-082, I-35)
| Claim on the face | Source |
|---|---|
| Phase 2 gate passed 7 Dec | D-082; R2-02 (gate ran 7 Dec 01:39 UTC = 12:39 pm Sydney) |
| 7 green days in a row, 30 Nov to 6 Dec | R2-02 summary; docs/reports/gold-gate-20261206.json |
| 5 modes checked every day | R2-02 summary (Bus, Ferries, Light rail, Metro, Trains) |
| 242 of 244 timed train rows were altered runs | D-080 (30 Nov to 5 Dec: REPLACEMENT or CANCELED before the pass); docs/reports/train-schedule-agree-20261206.md |
| Trains judged on unaltered runs only | D-080 (PR 72) |
| Cancelled trains no longer read as ghosts: 4 false flags fixed | I-35 (1 on 1 Dec, 3 on 3 Dec), PR 75 a2eba96 |
| Phase 3 gate: 20 ghost flags hand-checked, about 13 Dec | STATUS.md Phase 3 gate (D-046); target from D-039..D-044 plan |
| Analyst gate 80% of 30, launch about 20 Dec | STATUS.md targets (unchanged) |

## v106, 10 Dec 2026: public dashboard live (branch claude/project-thread-7qieiv 867803c)

| Claim | Source |
|---|---|
| Status 10 December 2026; the public dashboard is live | STATUS.md line 121 at 867803c; D-086 |
| Dashboard live since 10 Dec | STATUS.md at 867803c ("Dashboard live ... (10 Dec 2026)"); docs/12_phase3.md item 8 |
| Live 10 Dec at sydney-transit-lakehouse.pages.dev, rebuilt daily | STATUS.md at 867803c (rebuilt daily at 13:00 Sydney from the 01:00 UTC publish); D-086 (Cloudflare Pages free plan, built nightly from the public S3 copy) |
| We are here, 10 Dec; Phase 3 now with the dashboard live 10 Dec (slides 9, 15) | STATUS.md at 665875f; D-086 |
| Spark benchmark with Redpanda, done 7 Dec (slides 9, 30) | R1-04 docs/reports/spark-benchmark-20261207.md (Redpanda 25.2.10, Spark 4.1.4); D-083 |
| Phase 3 tags built: ghost-trip tracker, bunching hot spots, map replay, public dashboard; live bunching radar planned (slide 30) | docs/12_phase3.md items 1, 2, 4, 8 (built or live) and item 7 (planned) at 665875f |
| 86 decisions logged, to 10 December (slide 49) | docs/3_decisions.md at 665875f: D-001 to D-088, no D-050 or D-087 (`grep -c '^\| D-0'` = 86) |
| Dashboard on Cloudflare Pages, free; decided 9 Dec (slide 49) | D-086 (2026-12-09) |
| Phase 0 to 3 gates passed (summary subtitle) | D-087; R3-02 (PR 83, main a8a1608) |

## v107, 10 Dec 2026: Phase 3 gate passed (main 6c67d43, PR 83 a8a1608)

| Claim | Source |
|---|---|
| Phase 3 gate passed 9 Dec (slides 9, 15, 26, 30, 35) | D-087; R3-02 docs/reports/phase3-gate-20261209.md (status Final, verdict Pass, date 2026-12-09); STATUS.md Phase 3 at 6c67d43 |
| 20 of 20 hand-checked ghost trips held; none lost by the pipeline / none a pipeline miss (slides 15, 19, 26, 35) | R3-02 §The gate sheet (17 consistent vanish, 3 consistent ghost, 0 pipeline_miss, 0 no_raw; Mike agreed with all 20); docs/reports/handcheck-20261127-28.md |
| Sampled from 27 and 28 Nov (slides 19, 26, 35) | R3-02 window (service days Fri 27 and Sat 28 Nov 2026); D-087 |
| Two judging bugs found and fixed: trains still listed read as vanished; buses in a frozen feed (slides 26, 35) | I-41 docs/10_incidents.md; D-085; R3-02 §First run on 28 Nov (6 pipeline_miss, all Central Coast & Newcastle trains; 5 no_raw buses due 02:55 to 03:15 Sydney) |
| Phase 3 bar 25 Nov to 9 Dec; Phase 4 now, launch about 20 Dec (slides 9, 15) | STATUS.md Phase 3 started 2026-11-24; D-087 (gate 9 Dec); launch date unchanged from v106 |
| Live bunching radar and portfolio link still to do (slide 26) | STATUS.md Phase 3 at 6c67d43: "Live radar from the latest trip updates" and "Portfolio link to the dashboard" unticked |
| Hand-check sheet built (slide 30) | STATUS.md Phase 3 at 6c67d43 ("Hand-check sheet: seeded sample, raw snapshots searched for each trip id", ticked) |
| 87 decisions logged (slide 49) | docs/3_decisions.md at 6c67d43: D-001 to D-088, no D-050 (`grep -cE '^\| D-[0-9]{3} '` = 87) |
| Status 11 Dec; analyst built, eval next (slides 3, 9, 15, 25, 27, 31, 37) | PR 90 branch claude/project-thread-18hzf2 at b8677c8: `src/transit_lakehouse/analyst/` (CLI, read-only DuckDB, at most 200 rows and 20 s a query), `analyst/questions.yml` (30 questions), D-089, docs/15_phase4.md; eval score kept off the face until the rerun is committed on main |
| Phase 4 order and dates: ops 11 to 13 Dec, analyst 11 to 16 Dec, launch about 20 Dec, host by end of Jan 2027 (slides 26, 37) | docs/15_phase4.md §Recommended order (PR 90) |
| Phase 4 gate: one story across dashboard, README, report and demo; 30 days of disk on launch day (slides 15, 31, 37) | docs/15_phase4.md "Launch bar" (PR 90); replaces the plan's 80% eval bar, which D-089 does not set |
| Dashboard live since 10 Dec, free plan, publish 01:00 UTC, rebuild 13:00 Sydney, 7 replay days (slide 22) | STATUS.md Phase 3 at 2f4453b; D-086; .github/workflows/dashboard-deploy.yml (02:00 UTC = 13:00 Sydney in summer time); dashboard/README.md §Deploy |
| Train feed carries Sydney Trains and NSW TrainLink intercity lines (operator NSW Trains); TrainLink regional feed not collected (slide 6 note) | docs/7_data_model.md ("NSW TrainLink is configured but off"); O-03 docs/10_incidents.md; R3-02 and I-41 (Central Coast & Newcastle trains in the Sydney Trains feed); analyst eval q16 (PR 90) |
| Analyst eval 18, then 28, then 30 of 30; tuned on these questions (slides 3, 9, 15, 23, 28, 32, 38) | main 57d37ea: docs/reports/analyst-eval-20261210.md (18, b42be3b), analyst-eval-20261210-rerun.md (28, b8677c8), analyst-eval-20261211.md (30, 772333a); docs/15_phase4.md §2 ("quote all three"; held-out set is the honest next measure) |
| Run 1 misses: 10 top-5 lists, 3 reference bugs (slide 23) | docs/15_phase4.md §2 at 57d37ea |
| 98.8%, 296,152 of 299,802, 3,650; passenger question declined (slide 23) | analyst-eval-20261211.md q03 and q29 answers |
| Guardrails: read-only, public extract only, 200 rows, 20 s (slide 23) | D-089 at 57d37ea |
| 88 decisions logged, to 11 Dec (slide 51) | docs/3_decisions.md at 57d37ea: D-001 to D-089, no D-050 (`grep -cE '^\| D-[0-9]{3} '` = 88) |
| Disk 21 GB free of 77 GB on 11 Dec; 14 days of silver kept (slides 28, 38) | D-090 and docs/15_phase4.md §1 at e47adf6 |
| 89 decisions logged (slide 51) | docs/3_decisions.md at e47adf6: D-001 to D-090, no D-050 |

## v109, 16 Dec 2026: final edition (main 03586b5)

| Claim | Source |
|---|---|
| Status 16 Dec; all four gates passed; final report out; launch about 20 Dec (slides 3, 15) | D-058, D-064, D-082, D-087; R4-01 docs/reports/final-report-20261214.md (status Final, PR 113, 4d0f0e9); docs/15_phase4.md §Recommended order |
| 490,857 of 595,660 trips judged (about 82%), 400 ghost trips, 0.08% (under 1 in 1,000 judged trips), 356 vanished, 44 missing, 11 clean days 30 Nov to 10 Dec (slides 3, 19, 38) | R4-01 §Summary, §Volume, public extract at f5163d0 |
| Top ghost routes 10T1 NSBC 33 of 454 (7.3%), 350 28 of 2,509 (1.1%), 26T1 23 of 326 (7.1%), 10F3 16 of 500 (3.2%), 10T1 CDC 10 of 178 (5.6%); four of five school or charter (slide 19) | R4-01 §Ghost trips |
| 141 of the first 541 ghosts were feed habits, now not judged (slide 19) | R4-01 §Ghost trips, §Summary; D-094; I-46 |
| 27,076 bus bunching events; route 333 2,100 (slides 3, 19, 27) | R4-01 §Volume, §Bunching |
| Weekday bus bunched share by hour, 0.81% at 6 am to 4.94% at 4 and 5 pm, 2.78% at 7 am (slides 19, 27) | R4-01 §Bunching chart and table (by-hour table 29 Nov to 12 Dec) |
| Weekday peak latency at most 34.9 s to the committed row, Mon 14 Dec 7 to 10 am, under the 60 s SLA (slides 27, 28, 38) | R4-01 §Phase gates latency table (PR 110, 98b9902) |
| Every mode 99.6% or more of realtime trips in the timetable (slides 24, 27) | R4-01 §Volume (0.9999 bus, 0.9997 train and light rail, 0.9978 metro, 0.9960 ferry) |
| 129 false metro ghosts on 11 Dec from the empty feed (slide 24) | R4-01 §Feed faults; I-45; D-092 |
| AWS USD 37.58 to 13 Dec before credits: EC2 instances 24.87, EC2 other 8.00, VPC 3.43, S3 1.28; Nov 14.86, Dec 22.72; USD 82.42 of credits left; about 25 Jan at Dec rate, about 1 Mar at Nov rate; about USD 57 a month (slides 24, 27, 28, 45) | R4-01 §Cost |
| Paid AWS about USD 35 (AUD 54) a month or Hetzner about AUD 26 to 40, the AUD 26 plan maybe not orderable; prices checked 27 Dec; decide by mid-January 2027 (slides 26, 29, 47, 53) | docs/15_phase4.md §7; replaces USD 40 to 57 and AUD 7 of R4-01 §Next steps |
| No demo video at launch; portfolio card links the dashboard, repo and report, drafted 14 Dec (slides 22, 28, 32, 38, 51) | D-096 (PR 107); docs/16_portfolio_card.md |
| README rewrite done (slides 32, 38) | docs/15_phase4.md §4 (ticked; PR 97) |
| Redesign and daily brief page (slide 38) | D-091; PR 95 |
| Empty-feed alert live since 12 Dec (slides 24, 38) | D-093; R4-01 §Feed faults (PR 102) |
| Live gate green again from 12 Dec, earliest pass 18 Dec (slides 28, 38) | I-48 and I-49 rows, docs/10_incidents.md (15 Dec rebuilt and published 16 Dec 01:05 UTC; 4 of 7 green) |
| 96 decisions logged, to 14 Dec (slide 51) | docs/3_decisions.md at 03586b5: D-001 to D-097, no D-050 (`grep -o '^\| D-[0-9]*' \| sort -u \| wc -l` = 96) |
| 82% of scheduled trips judged; 0.08% ghost trips, about 1 in 1,200; 2.9% of bus gaps bunched (slide 19, percentage edition) | R4-01 §Volume ("About 82%"), 400 / 490,857 = 0.0815% (1 in 1,227); §Bunching table, bus 2.91% of 15,153,954 headways |
| Ghost rate by mode: bus 0.09%, trains 0.04%, light rail 0.03%, metro and ferries 0% (slide 19) | R4-01 §Ghost trips, by-mode table |
| Route ghost rates 89, 87, 69, 39 and 14 times the network rate; charter and school runs near 90 times (slide 19) | R4-01 §Ghost trips route table: share / 0.0815% |
| Morning peak 3.9% at 8 am (slide 19) | R4-01 §Bunching table (3.88% at 8 am) |
| Public quality page live with every build check; capture and freshness still to add (slides 9, 35) | dashboard/pages/quality.md on main (dbt model and test results; no capture or freshness yet); docs/11_phase2.md item 12 |

## v110, 16 Dec 2026: Strathfield case study (main 01f03d3, PR 118)

| Claim | Source |
|---|---|
| Strathfield towards Central, 15 Dec 10 pm to 1:30 am: 40 due, 22 ran (55%), 15 cancelled, 3 never seen (slide 20) | dashboard/pages/stories/strathfield-15-dec.md; docs/queries/WALKTHROUGH.md step 2 (gold at b38d354) |
| T1 plat 4 0 of 9 (9 cancelled); T9 plat 5 0 of 9 (6 cancelled, 3 never seen); T2 plat 7 11 of 11; T3 plat 7 5 of 5; Blue Mountains plat 1, 2 3 of 3; Central Coast plat 1 3 of 3; 0 of 18 on T1 and T9; 22 of 22 on the rest (slide 20) | same, "Trains towards Central, by line" and "What happened" |
| Every train from 10:45 pm by platform; platform 7 trains timetabled at most 15 min apart (slide 20) | same, "Every train from 10:45 pm" and "What a rider waited" |
| TfNSW alert 5:50 to 11:37 pm, "Now ending at Strathfield due to a tree blocking the track and damaging the overhead wiring at Waitara." (slide 20) | same, "What happened" (service alerts feed); news reports linked there agree |
| 98.8% of checked trips ran network-wide, daily brief 15 Dec (slide 20) | same, "How this was found" |

## v111, 16 Dec 2026: news sources for the Strathfield case study

| Claim | Source |
|---|---|
| Tree between Gordon and Hornsby suspended trains, 15 Dec 2026; 15,000 without power (slide 20 source line, Sources slide) | N Globe and News USA Today, both opened 16 Dec 2026; linked in docs/queries/WALKTHROUGH.md step 6 |
| The Watchers: about 50 mm of rain in an hour, storm only, no rail detail (Sources slide) | The Watchers, opened 16 Dec 2026 |

## v112, 17 Dec 2026: Strathfield timing correction (PR 121)

| Claim | Source |
|---|---|
| Feed gave a measured time at Strathfield for only 3 of the 22 trains that ran (slide 20) | PR 121: docs/queries/WALKTHROUGH.md step 2, `01_trains_between_stations.sql` re-run read-only 16 Dec 21:52 UTC (left_at filled for 4 of 40: 3 ran, 1 cancelled) |
| Platform 7 trains timetabled at most 15 minutes apart (slide 20) | WALKTHROUGH.md step 4 (timetabled gaps 15, 14, 13 min) |

## v113, 17 Dec 2026: terms slide and glossary

| Claim | Source |
|---|---|
| About 82% of timetabled trips judged; 400 of 490,857 checked trips (0.08%) ghosts; 2.9% of bus gaps bunched (slide 5) | R4-01, as registered for slide 19 in v109 |
| Bunched = gap under a third of the timetabled gap, overtakes count (slides 5, 20, glossary) | docs/14_data_dictionary.md fct_headway.bunched (bunching_ratio 1/3 of the absolute timetabled gap) |
| Vehicle positions polled every 15 to 30 s (ferries and NSW TrainLink 30 s, config/feeds.toml); 60,000 calls a day per key (glossary) | config/feeds.toml cadence; quota slide 7 sources (TfNSW FAQ) |
| Sydney Trains sends most trains as 0 min late, not counted as a measured time (glossary) | D-059; fct_stop_arrival.time_known in docs/14_data_dictionary.md |

- Slide 5 layer strip (17 Dec): "Newest 14 days kept" = silver realtime retention, D-090 (docs/7_data_model.md storage plan). "Every file kept on S3" = raw offload, D-026.
- Slide 5 layer strip example (17 Dec, Mike picked "both"): route 292 trip 2744542, timetabled 9:00-10:02 am Mon 23 Nov towards City Sussex St, outcome never_seen, confidence high (decks/lakehouse/scripts/data/ghost_route292_20261123.csv, same morning as the route 292 slide). Before the 30 Nov-10 Dec window, so not one of the 400.

## v114, 19 Dec 2026: live gate passed, launch readiness

| Claim | Source |
|---|---|
| Live gate passed 19 Dec: 12 to 18 Dec green, 7 days in a row (slides 3, 16, 30, 40) | STATUS.md Phase 2 section, "Live gate passed 19 Dec 2026 at b9380ad" (PR 127, main 183974b) |
| Site live about 12:25 pm Sydney, build started by the noon publish (slide 24) | docs/17_workflow.md; dashboard-deploy.yml runs 25 to 28 Dec finished 01:24 to 01:26 UTC; AEDT = UTC+11 |
| Map replay holds the last 7 days (slides 28, 38) | docs/17_workflow.md; dashboard replay page |
| Read-through fixes: 404 page, phone table hint, story menu, hour labels (slide 40) | PR 129, e3dd742 |
| Portfolio card text ready to paste 19 Dec with the live gate line (slides 30, 40) | docs/16_portfolio_card.md (PR 130, 66d0163) |
| 98 decisions logged to 18 Dec; unlisted metro ids counted apart (slide 53) | docs/3_decisions.md D-001 to D-099, no D-050; D-099 |

## v115, 26 Dec 2026: review fixes (poster thread review)

| Claim | Source |
|---|---|
| Live gate passed 19 Dec: 7 green days in a row, 12 to 18 Dec (slide 31) | STATUS.md, "Live gate passed 19 Dec 2026 at b9380ad"; still stands after 27 Dec failed on metro capture (I-55, PR 149, main 4431bf1). Do not give a current streak on a slide: it goes stale |
| Launch-ready 19 Dec, no launch date claimed (slides 3, 10, 16, 30, 40) | STATUS.md Phase 4 section and docs/15_phase4.md ticks; Mike picked "Not launched yet" on 26 Dec |
| Gold built nightly from 10:30 am Sydney (slides 14, 34, 41) | D-072, gold cron 23:30 UTC; builds took 856 to 1,091 s (STATUS.md) |
| Queryable p95 34.9 s, slowest feed, Mon 14 Dec 7 to 10 am peak; all 11 within 60 s (slide 14) | PR 110 (98b9902), peak latency check, as registered for slide 30 in v109 |
| 102 decisions logged to 21 Dec (slides 53, 54, 56) | docs/3_decisions.md D-001 to D-103, no D-050 (main efe5f31) |
| A failed nightly build now alerts and is not published (slide 40) | D-101 (PR 136), D-103 (PR 140) |
| The Spark benchmark ran Wednesday 2 Dec (bench slide) | docs/13_spark_benchmark.md; 2 Dec 2026 was a Wednesday |

## v117, 28 Dec 2026: content review, 38 slides

Slide numbers in the tables above are those of the version they were written for. The numbers below use v117.

| Claim | Source |
|---|---|
| 98.9% ran, 485,658 of 490,857; 1.0% cancelled, 4,799; 0.08% ghosts, 400 (356 vanished, 44 missing); cancelled plus ghost 5,199, 1.06%, "about 1%" (slides 3, 6) | R4-01 Volume and Ghost trips |
| 82% checked, 18% not; 595,660 scheduled (slides 6, 17) | R4-01 Volume, Limits |
| Out of 1,000 checked trips: 989 ran, 10 cancelled, 1 ghost (slide 3) | rounded from the row above |
| Cancelled share by mode: light rail 8.6%, trains 1.0%, bus 0.9%, metro 0.9%, ferries 0.2% (slide 6) | docs/reports/content-check-20261228.md |
| Ghost share by mode: 0.03%, 0.04%, 0.09%, 0% (slide 6) | R4-01 Ghost trips |
| 98 of the 400 ghosts not hand-checked (slides 6, 17) | R4-01 Next steps |
| 1 bus gap in 20 in the afternoon peak (slide 6) | 4.9% of weekday bus gaps at 4 and 5 pm, R4-01 Bunching |
| Route 309: 1,753 bunching events, 29 Nov to 27 Dec, fourth most (slide 9) | docs/reports/content-check-20261228.md |
| Route 292: 3,150 checked, 3,083 ran, 67 cancelled, 0 ghosts, 29 Nov to 27 Dec; 66 of 98 on 23 Nov (slide 29) | docs/reports/content-check-20261228.md |
| Site on 28 Dec: 1,160,696 checked, 99.1% ran, 991, 8 and 1 of 1,000; 29 days; 8 pages (slide 10) | screenshots in decks/tools/assets/shots, public extract of 28 Dec |
| 129 false metro ghosts on 11 Dec (slide 12) | R4-01 Feed faults; D-092 |
| 41,800 calls a day; 10 position and trip-update feeds plus 1 alerts feed; 14 days of silver (slide 11) | D-025, config/feeds.toml, D-090 |
| 15.8 GB raw, 4.9 GB gzipped, 68% bus trip updates; 12 feeds, 5 modes, 70% (slide 13) | docs/reports/quota-24h.md, D-024, D-025 |
| Latency bars from two runs: 8.2 to 19.4 s and 26.8 s (slide 14) | R1-04, R1-03 |
| 41 tables and files, 545 columns: 1/13, 1/15, 5/89, 9/76, 15/228, 10/124 (slide 23) | docs/14_data_dictionary.md, Tables at a glance |
| Table and column names, 7 dq tables (slides 22, 24 to 27) | docs/14_data_dictionary.md, docs/7_data_model.md |
| Page numbers 1 to 38; 18 main, 20 appendix | builder |
| Spark used about 7 times the worker's memory flat out (6,030 / 827 MB = 7.3) and 5.8 times paced (4,809 / 827 MB), so "6 to 7 times" (slides 14, 24, README) | R1-04 peak memory table; replaces "6 times the memory" |
| Snowflake USD 120 to 200 and Databricks USD 120 to 250 against our USD 33, about 4 to 8 times (3.6 to 7.6); AWS-native 35 to 60 and BigQuery 35 to 55 (slide 33) | list prices read 24 Nov 2026, sources.md Platform prices |
| Run 1 of the analyst eval: 12 of 30 missed, 11 on the row count and 1 on a column (slide 15) | docs/reports/analyst-eval-20261210.md, Questions table |
| 41,764 calls a day, 70%: 27,364 for the first 8 feeds plus 14,400 from the light rail and ferry schedule; both live since 18 Nov (slide 21) | D-025, config/feeds.toml |
| Phases 0 to 3 passed their gates on 28 and 29 Nov, 7 and 9 Dec; the live gate passed on 19 Dec (slide 31) | STATUS.md, D-058, D-064, D-087 |
| Weekday bus gaps bunched by hour, 3.9% and 4.9%: window 29 Nov to 12 Dec (slides 3, 6) | R4-01, Bunching and Limits |
| Vehicle positions every 15 to 30 s: ferries 30 s, the rest 15 s (architecture slide) | config/feeds.toml |

## v119, 31 Dec 2026: closing slide

No new number. Every claim on slide 18 is registered above; this table says where.

| Claim on slide 18 | Registered as |
|---|---|
| 99% of checked trips ran | v117 table, "98.9% ran, 485,658 of 490,857" (R4-01 Volume and Ghost trips) |
| 1 bus gap in 20 bunches in the afternoon peak | v117 table, "1 bus gap in 20 in the afternoon peak"; window in "Weekday bus gaps bunched by hour" |
| 490,857 trips checked over 11 days | "490,857 of 595,660 trips judged", 11 clean days, 30 Nov to 10 Dec (R4-01) |
| 82% of the timetable | v117 table, "82% checked, 18% not" |
| Long-term host by mid-January 2027 | "decide by mid-January 2027" (docs/15_phase4.md section 7) |
| Test the analyst on questions it has not seen | "Analyst eval 18, then 28, then 30 of 30; tuned on these questions"; same next step as slide 17 |
| The public site lets anyone check whether the bus turned up | title of slide 10 |
