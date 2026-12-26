# Generated slide brief

Edit brief-content.json, then rebuild.

## 1. Sydney Transport
Live Lakehouse

Layout: cover

Reader question: What is this project and where does it stand?

Message: Introduce the project and the purpose of this living deck.

Exact face text:

- 94693 BIG DATA ENGINEERING
- Sydney Transport / Live Lakehouse
- This project keeps every 15-second position poll from Sydney's buses, a record no public / archive has kept since June 2022.
- Manh Tuan Nguyen
- TD School, University of Technology Sydney
- November 2026

## 2. Agenda

Layout: agenda

Reader question: Which sections are in this deck, and where do they begin?

Message: Locate each chapter.

Exact face text:

- Sydney Transport Live Lakehouse
- 2
- Agenda
- 1
- Overview
- 3
- Project summary
- 2
- Context
- 4–5
- On the street, terms
- 6–7
- Live data
- 8–10
- Gap, audience
- 3
- Design
- 11–13
- Architecture
- 14
- Quality, SLAs
- 15
- Stack
- 4
- Tracker
- 16–17
- Plan and status
- 18–25
- Live findings
- 26
- Risks
- 5
- Ideas
- 27–28
- Product angles
- 29–30
- Questions, next step

## 3. Build the archive Sydney's realtime transit data doesn't have

Layout: research_summary

Reader question: What is the project, in one page?

Message: Give the whole project on one page.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- OVERVIEW
- Project summary
- Build the archive Sydney's realtime transit data doesn't have
- Status 26 December 2026: all four phase gates passed, and the live gate has 13 green days in a row (12 to 24 Dec)
- Sydney Transport Live Lakehouse
- 3
- The problem
- TfNSW publishes live vehicle and trip feeds every 10–15 s but keeps no continuous public / history (buses: 5 days of 2021), so nobody can measure reliability over time.
- The approach
- • An always-on collector lands raw files; a light worker builds Iceberg bronze and silver / • dbt builds reliability marts; products sit on top (Spark: benchmark only)
- Phase 0 gate passed on 28 Nov
- A TfNSW outage cut day 3 to 93.82%, so the 7-day / clock restarted. Days 4 to 10 all passed; lowest feed / over the week 99.84%.
- 4.9 GB a day on disk
- Measured over a full day; 68% is bus trip updates. / Raw files move to S3 every hour; 3 days stay on / disk.
- Every layer can be rebuilt
- Raw snapshots stay untouched, and a replay of a full / day rebuilt 672 of 672 silver table-hours identically.
- 400 ghost trips in 490,857
- Over 11 clean days the ghost-trip tracker flagged / 0.08% of judged trips; the bunching radar found / 27,076 bus bunches.
- NEXT STEP
- Launch-ready since 19 Dec: dashboard, README, final report and portfolio card. Next: pick the long-term host by mid-January 2027.

## 4. Riders see the problem every day, but nobody keeps the record

Layout: figure_evidence

Reader question: What problem does a rider actually see?

Message: Each everyday frustration becomes a **query** once the realtime feed is kept.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- On the street
- Riders see the problem every day, but nobody keeps the record
- Three everyday scenes¹, each answered by one feed the project keeps
- Sydney Transport Live Lakehouse
- 4
- Bunching
- 5,760 position snapshots a day per feed, enough to / see every pair arrive
- Waiting
- Bus trip updates are 68% of the 4.9 GB landed each / day
- Only now
- No public bus archive since 2022; ours keeps every / poll since 17 Nov
- Strip colours follow the feeds: blue for vehicle positions, plum for trip updates, slate for the raw archive.
- Note: ¹ Illustrative photos from York Street and Central station, not measurements; the 8:05 trip is an example.
- TAKEAWAY
- Each everyday frustration becomes a / query once the realtime feed is kept.
- 1
- 1
- Buses arrive in pairs
- Then nothing for a while: the bunching radar / measures how often, where and when.
- 2
- 2
- Did the 8:05 ever run?
- A scheduled trip that never appears is a ghost bus; / only the timetable joined to realtime shows it.
- 3
- 3
- Boards show only the next few
- Once a service departs, its record is gone, so the / archive is what this project adds.

## 5. Six terms to read the rest of this deck

Layout: full_width_figure

Reader question: What do ghost, judged and bunched mean here?

Message: Give readers the six words the results slides use before they meet them.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Terms
- Six terms to read the rest of this deck
- One route, one morning: what can happen to a timetabled trip, plain words first and the repo's term underneath
- Sydney Transport Live Lakehouse
- 5

## 6. The feeds are live, but they are snapshots you poll

Layout: figure_evidence

Reader question: Is this really live data, and what are its limits?

Message: The project turns a polled API into a **true event stream** and keeps what TfNSW does not.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Live data
- The feeds are live, but they are snapshots you poll
- TfNSW Open Data Hub, GTFS-realtime protobuf; cadences as configured on the collector
- Sydney Transport Live Lakehouse
- 6
- What a poller keeps, in a 3-minute slice¹
- Served, not kept (outlined)
- Landed snapshot (filled, colour by feed)
- Each row is one feed; filled marks are snapshots the collector lands, outlined marks are served but never kept.
- Source: TfNSW Open Data Hub FAQ and GTFS-R Implementation Specification v2 (June 2025).
- Note: ¹ Schematic, not to scale. Upstream feeds refresh every 10 to 15 s for buses and trains; the timetable is checked every 6 h.
- TAKEAWAY
- The project turns a polled API into a true / event stream and keeps what TfNSW / does not.
- 1
- 1
- No continuous public archive
- TfNSW keeps Metro and Ferry history; for buses / only 5 days of 2021 positions were released.
- 2
- 2
- History starts at the collector
- Ours started 17 Nov 2026; every earlier snapshot is / gone.
- 3
- 3
- The timetable is versioned too
- Past timetables can't be re-downloaded, so each / published version is kept.

## 7. Twelve feeds use 70% of the daily quota

Layout: figure_evidence

Reader question: Can we poll often enough without breaking the quota?

Message: The quota now holds **12 feeds at 70%**; other light rail lines need their paths and quota checked first.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Live data
- Twelve feeds use 70% of the daily quota
- Calls per day against TfNSW's 60,000 quota: 8 feeds measured over 24 hours, light rail and ferries added 18 Nov (projected)
- Sydney Transport Live Lakehouse
- 7
- Daily budget and per-second limit¹
- The collector polls each feed on its own cadence and staggers requests, so the daily total grows with feeds, not with traffic.
- Note: ¹ Calls a day = 86,400 s ÷ cadence per feed: 5,760 at 15 s, 2,880 at 30 s, 1,440 at 60 s, 4 for the 6-hourly timetable. / Trains: one feed carries Sydney Trains (suburban T lines) and NSW TrainLink's intercity lines (operator NSW Trains); NSW TrainLink's regional feed is not collected.
- TAKEAWAY
- The quota now holds 12 feeds at 70%; / other light rail lines need their paths and / quota checked first.
- 1
- 1
- 46% measured, 0 rejections in 24 h
- The original 8 feeds: buses, trains and metro, plus / alerts and the timetable.
- 2
- 2
- Light rail and ferries are live
- Enabled 18 Nov, they take use to 70%, under the / 80% guard.
- 3
- 3
- The real limit is per second
- Bursts get 429 after about 3 requests, so the / collector staggers to 1 a second.

## 8. Sydney's open bus history stops in 2022; this archive restarts it

Layout: figure_evidence

Reader question: What gap does the project fill?

Message: Offer the archive to **TfNSW Open Data** as Sydney's missing bus realtime history.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Gap, audience
- Sydney's open bus history stops in 2022; this archive restarts it
- Research and dashboards worldwide run on months of kept realtime data; Sydney's public record has gaps
- Sydney Transport Live Lakehouse
- 8
- 
- TAKEAWAY
- Offer the archive to TfNSW Open Data / as Sydney's missing bus realtime history.
- 1
- 1
- Models need history first
- Montreal's model needed 7 months of archived / positions before it could predict.
- 2
- 2
- Sydney's record has holes
- Buses: 5 days of 2021 positions; the 518 GB archive / ends June 2022.
- 3
- 3
- Live tools forget
- A hobby delay map keeps raw data 14 days; this / archive keeps every poll.

## 9. One live dataset, cut differently for each audience

Layout: figure_evidence

Reader question: Who is this for?

Message: Build the **gold marts once**; every audience is a view, not a new pipeline.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Gap, audience
- One live dataset, cut differently for each audience
- Is the network running as the timetable promises, and where does it break? Four readers ask it four ways
- Sydney Transport Live Lakehouse
- 9
- 
- TAKEAWAY
- Build the gold marts once; every / audience is a view, not a new pipeline.
- 1
- 1
- A fix reaches everyone
- All four views read the same gold marts, so one / corrected rule updates every view.
- 2
- 2
- Audiences feed each other
- A late bus for a rider is a bunched corridor for a / planner.
- 3
- 3
- Evidence, not anecdote
- Journalists and councils can cite numbers that / trace back to a raw snapshot.
- 4
- 4
- The build is the evidence
- Hiring managers judge the running system: repo, / SLAs and cost.

## 10. What this project proves, milestone by milestone

Layout: full_width_figure

Reader question: What does the project prove to a hiring manager?

Message: Tie the build to the roles Mike is targeting.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- Gap, audience
- What this project proves, milestone by milestone
- 
- Sydney Transport Live Lakehouse
- 10

## 11. One small collector feeds a bronze, silver and gold lakehouse

Layout: figure_evidence

Reader question: How does data flow from feed to product?

Message: Separating the tiny collector from heavy compute means **history keeps landing** when the worker, Spark or dbt is down.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Architecture
- One small collector feeds a bronze, silver and gold lakehouse
- The collector is live on AWS since 17 November; the Phase 1 light worker has run live since 29 November, with Redpanda and Spark as a benchmark¹
- Sydney Transport Live Lakehouse
- 11
- 
- Note: ¹ Bronze: raw feed bytes. Silver: cleaned rows. Gold: answer tables. Terms on slide 5.
- TAKEAWAY
- Separating the tiny collector from heavy / compute means history keeps landing / when the worker, Spark or dbt is down.
- 1
- 1
- The only part that must never stop
- Polls every 15 to 60 s, stamps fetch time and skips / unchanged snapshots by hash.
- 2
- 2
- A light path that never stops
- A small light worker builds the tables; Redpanda / and Spark run on demand.
- 3
- 3
- Medallion layers, written once
- The worker lands bronze and silver in Iceberg; dbt / builds gold marts for DuckDB.
- 4
- 4
- Nothing ships untested
- dbt tests and a freshness monitor gate the marts / before any product reads them.

## 12. One vehicle poll becomes a bronze row, a silver event and a headway

Layout: figure_evidence

Reader question: How does one poll become a reliability measure?

Message: Every layer is **live**: slide 5 follows one real ghost trip through raw, cleaned and answers.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Architecture
- One vehicle poll becomes a bronze row, a silver event and a headway
- Tables and rules from the project plan; all three layers are live, gold is built nightly
- Sydney Transport Live Lakehouse
- 12
- 
- TAKEAWAY
- Every layer is live: slide 5 follows one real / ghost trip through raw, cleaned and / answers.
- 1
- 1
- Keep the evidence untouched
- Raw protobuf lets a parser bug be fixed by / replay.
- 2
- 2
- Make polls into events
- The same vehicle seen twice is one event; a bus at / 150 km/h is quarantined.
- 3
- 3
- Measure against the promise
- Bunching is only visible when actual headway / meets the schedule.

## 13. A data dictionary covers every column, generated from the code

Layout: figure_evidence

Reader question: Can someone else query the lakehouse without asking?

Message: Anyone can query the lakehouse without asking: **530 columns**, each with its type, unit and source.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Architecture
- A data dictionary covers every column, generated from the code
- Tables and columns per layer, what each column records, and the rules readers most often get wrong
- Sydney Transport Live Lakehouse
- 13
- 
- TAKEAWAY
- Anyone can query the lakehouse without / asking: 530 columns, each with its type, / unit and source.
- 1
- 1
- Raw to public, one page
- 39 tables and files, from the poll manifest to the / Parquet files the dashboard reads.
- 2
- 2
- It can't drift from the code
- Built from the schemas and dbt YAML; a test fails / on any undocumented column.
- 3
- 3
- Written where readers trip
- Each rule links to the decision that made it, so a / query writer can see why.

## 14. Freshness and the timetable join beat their SLAs; one outage broke capture

Layout: figure_evidence

Reader question: How do we know the data can be trusted?

Message: Published SLAs: queryable **within 60 s**, gold built **nightly from 10:30 am** Sydney, **99%** daily capture.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Quality, SLAs
- Freshness and the timetable join beat their SLAs; one outage broke capture
- SLAs from the repo; measured on EC2 from 17 November 2026
- Sydney Transport Live Lakehouse
- 14
- 
- TAKEAWAY
- Published SLAs: queryable within 60 s, / gold built nightly from 10:30 am / Sydney, 99% daily capture.
- 1
- 1
- The check did its job
- A 36-minute TfNSW outage on 20 Nov failed the / gate, so the 7-day clock restarted.
- 2
- 2
- Severity follows ownership
- A frozen upstream warns; a fault in our pipeline / fails the check.
- 3
- 3
- The join holds for buses
- 99.7% of 9,639 realtime bus trips matched on real / data; every mode is now checked nightly.

## 15. Each layer picks the cheap open tool that still scales

Layout: figure_evidence

Reader question: Why these tools?

Message: Open formats keep the **managed upgrade** a configuration change.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Stack and cost
- Each layer picks the cheap open tool that still scales
- Decided stack, with the rejected alternative kept for the write-up
- Sydney Transport Live Lakehouse
- 15
- 
- TAKEAWAY
- Open formats keep the managed / upgrade a configuration change.
- 1
- 1
- Fits a small VM
- Redpanda speaks the Kafka API in 1 GB, so the / benchmark path starts on demand without / ZooKeeper.
- 2
- 2
- Storage outlives engines
- Iceberg tables are read by Spark, DuckDB and / Trino, so engines swap without moving data.
- 3
- 3
- Scale is a swap, not a rewrite
- Each tool has a managed equivalent, at roughly 10 / to 50 times the single-VM cost.

## 16. Four gated phases, then launch-ready on 19 December

Layout: full_width_figure

Reader question: What is the plan, and where are we in it?

Message: Show the phase plan and the current position.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Plan and status
- Four gated phases, then launch-ready on 19 December
- Plan revised 24 November, status at 26 December 2026: all four gates passed; the live gate has 13 green days in a row
- Sydney Transport Live Lakehouse
- 16

## 17. Phase 0 passed: a clean week on all 12 feeds after a restart

Layout: figure_evidence

Reader question: What is happening in Phase 0 right now?

Message: The restarted run passed on **28 Nov**: all 12 feeds above 99%, lowest **99.84%**; Phase 1 has started.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Plan and status
- Phase 0 passed: a clean week on all 12 feeds after a restart
- Collect first: status at 28 November 2026
- Sydney Transport Live Lakehouse
- 17
- 
- TAKEAWAY
- The restarted run passed on 28 Nov: all / 12 feeds above 99%, lowest 99.84%; / Phase 1 has started.
- 1
- 1
- Watched, not just tested
- A check every 5 minutes pushes a phone alert / when a feed goes silent or the disk runs low.
- 2
- 2
- Measured, then confirmed
- The 24-hour report confirmed 46% of the quota / with zero rejections.
- 3
- 3
- Strict on purpose
- A 36-minute TfNSW outage restarted the clock. / Short outages are now allowed, and empty / overnight ferry feeds no longer count as stale.

## 18. Running it live changed four assumptions

Layout: figure_evidence

Reader question: What did running it live teach us?

Message: These trade-offs are the **write-up's best material**: each one is a measured constraint, not a guess.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Running it live changed four assumptions
- What the first runs on a Mac and on EC2 showed, 16–17 November 2026
- Sydney Transport Live Lakehouse
- 18
- 
- TAKEAWAY
- These trade-offs are the write-up's best / material: each one is a measured / constraint, not a guess.
- 1
- 1
- Limits are found, not read
- The gateway sends no rate-limit headers, so only / a live run could find the safe rate.
- 2
- 2
- Storage broke first
- The first sample showed 23 GB a day raw; even the / full-day 15.8 GB forced the move to S3, now live.
- 3
- 3
- Keep raw, parse later
- Because raw bytes are kept, a tolerant parser can / rebuild the alerts history later.

## 19. Bus trip updates dominate a 15.8 GB day

Layout: figure_evidence

Reader question: How much data does the network produce?

Message: Volume, not compute, was the first scale limit: it is why **raw data moved to S3** early.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Bus trip updates dominate a 15.8 GB day
- Measured on EC2 over a full 24 hours, 17 to 18 November 2026, including the night
- Sydney Transport Live Lakehouse
- 19
- 
- TAKEAWAY
- Volume, not compute, was the first scale / limit: it is why raw data moved to S3 / early.
- 1
- 1
- One feed is the bill
- Bus trip updates are 68% of what lands; trimming / them matters more than any other feed.
- 2
- 2
- Polling, not change
- Each 30 s poll resends the whole network, so size / grows with polls, not with events.
- 3
- 3
- The disk is no longer the deadline
- Raw files now go to S3 every hour (D-026), ahead / of the 1 Dec disk limit.

## 20. Eleven clean days: 0.08% of trips were ghosts; 2.9% of bus gaps bunched

Layout: figure_evidence

Reader question: What did the headline products find on real data?

Message: Ghost trips are **under 1 in 1,000** judged trips; bunching, not missing buses, is the everyday problem.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Eleven clean days: 0.08% of trips were ghosts; 2.9% of bus gaps bunched
- Ghost tracker¹ and bunching radar over service days 30 November to 10 December 2026, from the public extract (final report R4-01)
- Sydney Transport Live Lakehouse
- 20
- 
- Note: ¹ Ghost: a checked trip that went missing or vanished. Bunched: a gap under a third of the timetabled gap. Terms on slide 5.
- TAKEAWAY
- Ghost trips are under 1 in 1,000 judged / trips; bunching, not missing buses, is the / everyday problem.
- 1
- 1
- Not seen is not proof
- Charter and school runs reach 7%, near 90 times / the network rate, but can run untracked.
- 2
- 2
- Bunching is an afternoon problem
- Weekday bus bunching peaks at 4.9% of gaps at 4 / and 5 pm, above the 3.9% morning peak.
- 3
- 3
- The hand-check cut a quarter
- 141 of the first 541 ghosts were feed habits, now / not judged (D-094).

## 21. A night at Strathfield: two platforms had no trains to Central

Layout: figure_evidence

Reader question: What does the network share hide on one night at one station?

Message: A **98.8%** day can hide a night with **no trains** on two platforms; the lakehouse finds it by station and hour.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- A night at Strathfield: two platforms had no trains to Central
- Case study, Tuesday 15 December 2026: trains from Strathfield towards Central, 10 pm to 1:30 am, read from the gold tables¹
- Sydney Transport Live Lakehouse
- 21
- 
- Source: TfNSW service alert, 15 Dec 2026; the tree between Gordon and Hornsby also reported by N Globe and News USA Today (links in Sources).
- Note: ¹ Cancelled: the feed said so. Never seen: not in the feed at all. Terms on slide 5.
- TAKEAWAY
- A 98.8% day can hide a night with no / trains on two platforms; the lakehouse / finds it by station and hour.
- 1
- 1
- The average hides the night
- The network ran 98.8% of checked trips that day; / here only 55% of trains to Central ran.
- 2
- 2
- The feed said why
- TfNSW's own alert named the cause: a tree at / Waitara ended T1 and T9 trains at Strathfield.
- 3
- 3
- One night, not a trend
- A storm made this night; the same queries work for / any station and night the lakehouse has built.

## 22. Example: route 292 went dark towards the City after 8:58 am

Layout: figure_evidence

Reader question: What does a ghost trip look like?

Message: The tracker finds **where** service went missing, down to the trip; next is whether it **repeats** across days.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Example: route 292 went dark towards the City after 8:58 am
- Route 292, Busways North West, Monday 23 November: where it runs, every timetabled trip, and what the realtime feed showed
- Sydney Transport Live Lakehouse
- 22
- 
- TAKEAWAY
- The tracker finds where service went / missing, down to the trip; next is whether / it repeats across days.
- 1
- 1
- 67% here, 0.45% overall
- One route lost two in three judged trips while the / network lost under 1%.
- 2
- 2
- Only peak trips showed up
- Outside the peaks every judged trip was missing; / worth raising with the operator or TfNSW.
- 3
- 3
- Checked by hand
- Sampled trips were absent from every raw / snapshot; a second reader agreed with all 40.

## 23. Example: two route 309 buses 20 minutes apart ran as one

Layout: figure_evidence

Reader question: What does bunching look like?

Message: Bunching wastes **two buses' capacity** and leaves a **long gap** behind; the radar finds where it starts.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Example: two route 309 buses 20 minutes apart ran as one
- Route 309 towards Redfern, Monday 23 November: where bunching happens, and one pair of buses from 4:10 pm
- Sydney Transport Live Lakehouse
- 23
- 
- TAKEAWAY
- Bunching wastes two buses' capacity / and leaves a long gap behind; the radar / finds where it starts.
- 1
- 1
- 20 minutes became 3
- Timetabled 20 min apart, they left Port Botany 3 / min apart and stayed close for all 43 stops.
- 2
- 2
- Worse towards the city
- About 15% of gaps bunch near Port Botany, rising / to 29% around Green Square.
- 3
- 3
- What riders feel
- A 12-minute wait, then 5 buses in 9 minutes: two / buses' capacity doing one bus's job.

## 24. The public dashboard is live: anyone can check if the bus turned up

Layout: figure_evidence

Reader question: Can someone outside the project use the results?

Message: The tracker is **public**; the analyst CLI, the final report and the portfolio card complete the launch set.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- The public dashboard is live: anyone can check if the bus turned up
- sydney-transit-lakehouse.pages.dev, live since 10 December 2026: overview page on a desktop, ghost trips on a phone
- Sydney Transport Live Lakehouse
- 24
- 
- TAKEAWAY
- The tracker is public; the analyst CLI, the / final report and the portfolio card / complete the launch set.
- 1
- 1
- Public, free to host
- No login; Cloudflare Pages' free plan serves the / built site.
- 2
- 2
- Rebuilt every day
- The host publishes at 01:00 UTC; the site rebuilds / at 1:37 and 5:43 pm Sydney with the newest / complete day.
- 3
- 3
- Built for a phone too
- Every page has a phone layout; the map replay / keeps the newest 7 days.

## 25. Ask the network: the analyst went from 18 to 30 of 30 on its eval

Layout: figure_evidence

Reader question: Can a reader ask the data a question in plain words and trust the answer?

Message: Answers come in plain words with the SQL behind them; **30 of 30** is on tuned questions, so a held-out set comes next.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Live findings
- Ask the network: the analyst went from 18 to 30 of 30 on its eval
- Claude writes read-only DuckDB SQL over the public extract, graded by execution match on 30 Nov to 6 Dec data
- Sydney Transport Live Lakehouse
- 25
- 
- TAKEAWAY
- Answers come in plain words with the / SQL behind them; 30 of 30 is on tuned / questions, so a held-out set comes next.
- 1
- 1
- Three runs, same questions
- 18, then 28, then 30 of 30: each run fixed what the / last one exposed.
- 2
- 2
- One query behind each answer
- The answer cites the one query that produced it, / and that query must run. No public endpoint at / launch.
- 3
- 3
- Says when it can't answer
- The data has no ridership, so it declines instead of / guessing.

## 26. Host cost is now the top risk; feed faults need their own rules

Layout: figure_evidence

Reader question: What could stop the project?

Message: Host cost is the one **High** risk left: choose paid AWS or Hetzner **by mid-January 2027**.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- TRACKER
- Decisions, risks
- Host cost is now the top risk; feed faults need their own rules
- Quota, disk and the timetable join are retired; the first AWS bill made host cost High (R4-01, bill read 13 December)
- Sydney Transport Live Lakehouse
- 26
- 
- TAKEAWAY
- Host cost is the one High risk left: / choose paid AWS or Hetzner by / mid-January 2027.
- 1
- 1
- Three times the budget
- December runs at about USD 57 a month against / an AUD 30 budget; credits run out late Jan to / early March.
- 2
- 2
- Feed faults look like ghosts
- An empty metro feed on 11 Dec made 129 false / ghosts before the empty-feed rule (D-092).
- 3
- 3
- History can't be refetched
- Every lost poll is gone for good; a 36-minute / TfNSW outage on 20 Nov restarted the gate.

## 27. Eight product angles, mapped by effort and archive needed

Layout: full_width_figure

Reader question: Which ideas are worth building, and when?

Message: Brainstorm map of all angles.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- IDEAS
- Product angles
- Eight product angles, mapped by effort and archive needed
- Effort from the plan; archive need from its notes on which angles come almost free once the lakehouse exists
- Sydney Transport Live Lakehouse
- 27

## 28. The MVP is three angles plus the AI analyst

Layout: figure_evidence

Reader question: What did the first release include?

Message: All four MVP angles **shipped**; anything else stays **stretch** after launch.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- IDEAS
- Product angles
- The MVP is three angles plus the AI analyst
- Angles that come almost free once the lakehouse exists
- Sydney Transport Live Lakehouse
- 28
- 
- TAKEAWAY
- All four MVP angles shipped; anything / else stays stretch after launch.
- 1
- 1
- Honesty needs the join
- Ghost trips only show when realtime meets the / timetable; buses already match 99.7%.
- 2
- 2
- No archive needed
- Bunching works on live positions alone, so it never / waits for history.
- 3
- 3
- The analyst reads public data only
- It queries the same extract as the dashboard, / read-only, so it can show nothing the site does not.

## 29. Seven questions answered with evidence; two decisions stay open

Layout: figure_evidence

Reader question: What do we want to learn from the data?

Message: Move a question to **Answered** only with its evidence; add new ones freely.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- IDEAS
- Open questions
- Seven questions answered with evidence; two decisions stay open
- Brainstorm list, updated 16 December 2026; answered items keep their evidence
- Sydney Transport Live Lakehouse
- 29
- 
- TAKEAWAY
- Move a question to Answered only with / its evidence; add new ones freely.
- 1
- 1
- Measured beats assumed
- Each answer changed the build, from throttling to / S3 and the daily prune.
- 2
- 2
- Answered on live data
- Latency, bunching and ghosts were each answered / from the final report, not a sample.
- 3
- 3
- Decisions with a deadline
- The host choice must land by mid-January, before / the credits run out.

## 30. Next: pick the long-term host by mid-January 2027

Layout: full_width_figure

Reader question: What happens next?

Message: Close on the next concrete action.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- IDEAS
- Next step
- Next: pick the long-term host by mid-January 2027
- Order from the Phase 4 launch checklist; the long-term host is due by mid-January 2027
- Sydney Transport Live Lakehouse
- 30

## 31. Thank you

Layout: ending_story

Reader question: How can a reader follow or contribute?

Message: Close the main deck and point to the repo.

Exact face text:

- Thank you
- Questions, ideas and code reviews welcome
- Manh Tuan Nguyen
- github.com/tuannm3812/sydney-transit-lakehouse
- 31

## 32. Appendix: the detail behind the story

Layout: full_width_figure

Reader question: Where is the supporting detail?

Message: Signpost the appendix after the close.

Exact face text:

- APPENDIX
- Contents
- Appendix: the detail behind the story
- Supporting slides for progress, target design, cost, decisions and sources
- Sydney Transport Live Lakehouse
- 32

## 33. Phase 0: all 19 tasks done; the gate passed on 28 Nov

Layout: full_width_figure

Reader question: What is done in Phase 0, and what is still pending?

Message: Detailed Phase 0 tracking: the STATUS.md checklist, pending tasks and what each needs.

Exact face text:

- APPENDIX
- Phase 0 progress
- Phase 0: all 19 tasks done; the gate passed on 28 Nov
- STATUS.md checklist grouped by part of Phase 0, as of 28 November 2026
- Sydney Transport Live Lakehouse
- 33

## 34. Phases 1 to 4: task tags, with the built ones marked

Layout: full_width_figure

Reader question: What work does each later phase hold?

Message: Draft task list for the later phases, to turn into STATUS.md checklists as each phase starts.

Exact face text:

- APPENDIX
- Later phases
- Phases 1 to 4: task tags, with the built ones marked
- The same grouping as Phase 0, drafted from the project plan; teal tags are built and tested ahead of their phase
- Sydney Transport Live Lakehouse
- 34

## 35. Phase 1 passed its gate: a replayed day matched the live tables

Layout: full_width_figure

Reader question: What does this phase involve, task by task?

Message: Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Exact face text:

- APPENDIX
- Later phases
- Phase 1 passed its gate: a replayed day matched the live tables
- Live since 29 November with history back to 17 November; gate passed 29 November
- Sydney Transport Live Lakehouse
- 35

## 36. Spark matched the worker's tables, at 6 times the memory

Layout: full_width_figure

Reader question: Was the light worker the right call over Spark?

Message: Show the architecture choice was tested, not assumed.

Exact face text:

- APPENDIX
- Later phases
- Spark matched the worker's tables, at 6 times the memory
- Benchmark day: Wednesday 2 December replayed from S3 on an 8 GB instance, Spark against the light worker
- Sydney Transport Live Lakehouse
- 36

## 37. Phase 2 passed its gate: 7 green days in a row, 30 Nov to 6 Dec

Layout: full_width_figure

Reader question: What does this phase involve, task by task?

Message: Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Exact face text:

- APPENDIX
- Later phases
- Phase 2 passed its gate: 7 green days in a row, 30 Nov to 6 Dec
- Nightly gold for buses, trains, metro, light rail and ferries; gate passed 7 December (R2-02)
- Sydney Transport Live Lakehouse
- 37

## 38. Phase 2 groundwork: the first gold marts pass on real bus data

Layout: figure_evidence

Reader question: Does the gold layer work on real data?

Message: Gold works on **two bus hours**; a review then caught **4 bugs** before the first full day, all now fixed.

Exact face text:

- APPENDIX
- Later phases
- Phase 2 groundwork: the first gold marts pass on real bus data
- dbt on DuckDB over silver, built from two real bus hours on 17 November (3 am and 8 am Sydney)
- Sydney Transport Live Lakehouse
- 38
- 
- TAKEAWAY
- Gold works on two bus hours; a review / then caught 4 bugs before the first full / day, all now fixed.
- 1
- 1
- Why trust the arrival times?
- Positions are an independent check: the bus was / within 150 m at 95.9% of arrivals.
- 2
- 2
- Not every operator is in the feed
- Light rail is Inner West only and ferries are Sydney / Ferries only, so other operators are not judged, / never ghosts.
- 3
- 3
- Why record a trip leaving?
- Without it the last stop of every trip had no arrival.

## 39. Phase 3 passed its gate: 20 of 20 hand-checked ghost trips held

Layout: full_width_figure

Reader question: What does this phase involve, task by task?

Message: Detailed draft plan for a later phase; becomes the STATUS.md checklist when the phase starts.

Exact face text:

- APPENDIX
- Later phases
- Phase 3 passed its gate: 20 of 20 hand-checked ghost trips held
- Ghost trips sampled from 27 and 28 November; the first run caught two judging bugs, fixed before the gate
- Sydney Transport Live Lakehouse
- 39

## 40. Phase 4 is launch-ready: every checklist part is done but the poster

Layout: full_width_figure

Reader question: What does this phase involve, task by task?

Message: Show what Phase 4 holds and what is already done.

Exact face text:

- APPENDIX
- Later phases
- Phase 4 is launch-ready: every checklist part is done but the poster
- Launch checklist by part, status at 26 December 2026; the gate is one consistent story, not a single score
- Sydney Transport Live Lakehouse
- 40

## 41. The full lakehouse: from TfNSW feeds to public products

Layout: full_width_figure

Reader question: What does the finished system look like end to end?

Message: Show the whole target system in one picture, without phase labels.

Exact face text:

- APPENDIX
- Target design
- The full lakehouse: from TfNSW feeds to public products
- 
- Sydney Transport Live Lakehouse
- 41

## 42. Medallion architecture: how raw snapshots become answers

Layout: full_width_figure

Reader question: How does the data change form from raw snapshot to gold?

Message: Explain the medallion ETL and the gold model.

Exact face text:

- APPENDIX
- Target design
- Medallion architecture: how raw snapshots become answers
- 
- Sydney Transport Live Lakehouse
- 42

## 43. Bronze: keep every byte exactly as it arrived

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Bronze is **append only**: partitioned by feed, date and hour in UTC, every file kept in S3.

Exact face text:

- APPENDIX
- Target design
- Bronze: keep every byte exactly as it arrived
- What lands from TfNSW, how it is written, and the tables it becomes
- Sydney Transport Live Lakehouse
- 43
- 
- TAKEAWAY
- Bronze is append only: partitioned by / feed, date and hour in UTC, every file / kept in S3.
- 1
- 1
- Why keep raw bytes?
- Nothing is parsed at ingest, so a parser bug is fixed / by replaying raw, not by losing data.
- 2
- 2
- Why log every poll?
- Failures and repeats get a manifest line too, so / capture rate and quota are measured, not / guessed.
- 3
- 3
- Why hash each snapshot?
- A repeat is not stored twice; bus trip updates still / land 3.4 GB a day, two thirds of the disk.

## 44. Silver: one row per fact, written only when it changes

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Silver is **trusted and rebuildable**; bus predictions are the next thing to slim.

Exact face text:

- APPENDIX
- Target design
- Silver: one row per fact, written only when it changes
- How snapshots become change-only facts, table by table
- Sydney Transport Live Lakehouse
- 44
- 
- TAKEAWAY
- Silver is trusted and rebuildable; bus / predictions are the next thing to slim.
- 1
- 1
- Why a custom parser?
- TfNSW puts a string in TripDescriptor field 7, / which breaks the standard bindings.
- 2
- 2
- Why store changes only?
- Measured 18 Nov: train predictions shrink 6–27×, / bus predictions only 2–3.4× by day, likely because / a delay updates every later stop.
- 3
- 3
- Why keep every timetable?
- Trips join on (trip_id, start_date) to the timetable / live that day; trip_id alone repeats daily.

## 45. Gold: small answer tables the products read

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Facts keep events at their **natural grain**; marts roll them up by route, hour and day for the products.

Exact face text:

- APPENDIX
- Target design
- Gold: small answer tables the products read
- Three fact tables at their natural grain, rolled up into two marts
- Sydney Transport Live Lakehouse
- 45
- 
- TAKEAWAY
- Facts keep events at their natural grain; / marts roll them up by route, hour and day / for the products.
- 1
- 1
- Why three facts, three grains?
- One question per grain: / • trip × day: did it run? / • trip × stop × lead time: was the prediction right? / • bus pair × stop: bunched?
- 2
- 2
- Why not say the bus did not run?
- A tracker can fail, so never seen carries a / confidence level built from the evidence.
- 3
- 3
- Why separate dimensions?
- Routes and stops change; as SCD2 each fact joins / the version true that day (slide 41).

## 46. SCD Type 2: keep every version so past days stay true

Layout: full_width_figure

Reader question: What is SCD2, and where does the project use it?

Message: Explain SCD Type 2 with one example and show where the project uses it.

Exact face text:

- APPENDIX
- Target design
- SCD Type 2: keep every version so past days stay true
- 
- Sydney Transport Live Lakehouse
- 46

## 47. AWS has cost USD 37.58 so far, all paid by credits

Layout: figure_evidence

Reader question: What does it cost to run?

Message: December runs at about **three times the budget**: choose the host **by mid-January 2027**.

Exact face text:

- APPENDIX
- Stack and cost
- AWS has cost USD 37.58 so far, all paid by credits
- AWS Billing, read 13 December 2026: 17 November to 13 December, before credits (R4-01); the budget is AUD 30 a month
- Sydney Transport Live Lakehouse
- 47
- The bill so far, the credit runway and the host after it¹
- Note: ¹ Before credits; the free plan's USD 120 of credits pay all of it. December includes the Spark benchmark host, so the always-on rate is likely lower.
- TAKEAWAY
- December runs at about three times the / budget: choose the host by / mid-January 2027.
- 1
- 1
- Compute is two thirds of the bill
- EC2 instances cost USD 24.87; S3 holds every raw / hour for only USD 1.28.
- 2
- 2
- A deadline, not a budget
- At December's rate the credits run out about 25 / Jan; the account then closes unless upgraded.
- 3
- 3
- The host decision is due
- December's rate is about USD 57 a month, about / three times the AUD 30 budget.

## 48. Paid platforms would cost about 4 to 8 times our stack today

Layout: figure_evidence

Reader question: What would Databricks or Snowflake cost?

Message: At **5 GB a day**, budget wins; paid pays off with **more data, users or streaming**.

Exact face text:

- APPENDIX
- Stack and cost
- Paid platforms would cost about 4 to 8 times our stack today
- Estimated monthly cost for the same workload, from list prices read 24 November 2026
- Sydney Transport Live Lakehouse
- 48
- Estimated monthly cost, same workload, USD¹
- Note: ¹ Estimates from list prices read 24 Nov 2026; Databricks rates from secondary sources.
- TAKEAWAY
- At 5 GB a day, budget wins; paid pays / off with more data, users or streaming.
- 1
- 1
- Cheap upgrades exist
- Athena or BigQuery add only a few dollars / because their free tiers cover our size.
- 2
- 2
- Minimums drive the bill
- Snowflake bills 60 s per resume; hourly small loads / pay for idle time.

## 49. Each paid platform fits a different next step, not today's size

Layout: full_width_figure

Reader question: When would a paid platform make sense?

Message: Show tool judgement: the budget stack now, and the trigger for each paid option.

Exact face text:

- APPENDIX
- Stack and cost
- Each paid platform fits a different next step, not today's size
- Strengths, weaknesses at about 5 GB a day, and when each would be worth it
- Sydney Transport Live Lakehouse
- 49

## 50. Free credits can pay for every comparison; only the host costs money

Layout: full_width_figure

Reader question: Which free offers can we use?

Message: Show how to try the paid platforms without paying, and the one free offer that extends our own runway.

Exact face text:

- APPENDIX
- Stack and cost
- Free credits can pay for every comparison; only the host costs money
- Free tiers, trials and credits per tool, read from official pages on 25 November 2026, and how we would use each
- Sydney Transport Live Lakehouse
- 50

## 51. Deploying new feeds safely: gated rollout on the EC2 collector

Layout: full_width_figure

Reader question: How do we ship collector changes without losing capture?

Message: Show the gated rollout.

Exact face text:

- APPENDIX
- Deploy
- Deploying new feeds safely: gated rollout on the EC2 collector
- Runbook for commit 1b25b97, deployed 17 November 2026; capture never pauses during a deploy
- Sydney Transport Live Lakehouse
- 51

## 52. What the deploy adds: the timetable, alerts and a stuck-feed warning

Layout: full_width_figure

Reader question: What does commit 1b25b97 change?

Message: Explain D-019.

Exact face text:

- APPENDIX
- Deploy
- What the deploy adds: the timetable, alerts and a stuck-feed warning
- Deployed 17 November 2026; the two new feeds reach a full 7-day window one day after the original six
- Sydney Transport Live Lakehouse
- 52

## 53. 102 decisions logged; the long-term host is the one still open

Layout: full_width_figure

Reader question: What still needs deciding?

Message: Track decisions. Mirror rows in the repo's docs/decisions log with D-NNN numbers.

Exact face text:

- APPENDIX
- Decisions, risks
- 102 decisions logged; the long-term host is the one still open
- Logged in the repo's docs/3_decisions.md, to 21 December 2026
- Sydney Transport Live Lakehouse
- 53

## 54. Practices worth carrying over from earlier projects

Layout: full_width_figure

Reader question: What should this project borrow from earlier work?

Message: Brainstorm: reuse proven working methods.

Exact face text:

- APPENDIX
- Past lessons
- Practices worth carrying over from earlier projects
- Treat each gate like a frozen experiment: evidence first, then the claim
- Sydney Transport Live Lakehouse
- 54

## 55. Glossary: every term the deck uses

Layout: full_width_figure

Reader question: What does each term mean?

Message: Full glossary for readers of the appendix.

Exact face text:

- APPENDIX
- Glossary
- Glossary: every term the deck uses
- Plain words first, the repo's own name beside it in small caps, as in docs/14_data_dictionary.md
- Sydney Transport Live Lakehouse
- 55

## 56. Sources

Layout: references

Reader question: Where are the sources?

Message: Source list.

Exact face text:

- APPENDIX
- Sources
- Sources
- Public sources and the project repository; provenance in sources.md
- Sydney Transport Live Lakehouse
- 56
- Project repo, slides 3 to 54: code, STATUS, 102 decisions and reports R0-01 to R4-01 (commit efe5f31, 26 Dec 2026)
- Feed terms, slide 6: TfNSW Open Data Hub FAQ, for API keys, quotas and the CC BY 4.0 licence
- Feed format, slides 6 and 12: TfNSW GTFS and GTFS-R Implementation Specification v2 (June 2025)
- Feed limits, slide 7: Open Data Forum thread 1006 on quota 503s, why polling stays at 1 call a second
- Prior work, slide 8: Boudabbous et al. (2026), Montreal delay prediction from 7 months of positions
- Prior work, slide 8: Sun et al. (2016), Nashville Transit-Hub, realtime and predictive analytics
- Prior work, slide 8: Moreira-Matias et al., Porto bunching alerts from streaming data
- Standards and archives, slide 8: GTFS-realtime launch (Google, 22 Aug 2011); TransitMatters dashboard (Streetsblog, 11 Aug 2020); Cal-ITP data-infra

## 57. Sources: the 15 December storm

Layout: references

Reader question: What backs the Strathfield case study?

Message: Sources for the Strathfield case study.

Exact face text:

- APPENDIX
- Sources
- Sources: the 15 December storm
- The Strathfield case study (slide 20): TfNSW’s own alert is the main source; news reports back it
- Sydney Transport Live Lakehouse
- 57
- Main source: the Strathfield case study, with TfNSW’s service alert of 15 Dec 2026 (“Now ending at Strathfield due to a tree … at Waitara”)
- Method: the query walkthrough, with the SQL and real output behind slide 20
- News, backs the tree: N Globe, Sydney severe thunderstorm, 15,000 without power, 15 Dec 2026 (trains suspended, Gordon to Hornsby)
- News, backs the trains: News USA Today, Severe storm slams Sydney, cuts power to 15,000 homes and halts trains, 15 Dec 2026
- News, weather only: The Watchers, Sydney severe thunderstorm, 50 mm of rain in an hour, 15 Dec 2026 (storm only, no rail detail)

## 58. Image credits

Layout: references

Reader question: Who took the photos?

Message: 

Exact face text:

- APPENDIX
- Image credits
- Image credits
- Photos via Wikimedia Commons, crops under the same licence. Mode symbols and logo © State of New South Wales (Transport for NSW).
- Sydney Transport Live Lakehouse
- 58
- Slide 1, cover: Nick-D, Bus stops in front of the QVB (December 2021), CC BY-SA 4.0, cropped
- Slide 4, bunching: -wuppertaler, AUS Sydney, Central Business District, York Street 002, CC BY 4.0, cropped
- Slide 4, waiting: -wuppertaler, AUS Sydney, Central Business District, York Street 008, CC BY 4.0, cropped
- Slide 4, only now: MDRX, Central Station Departures Board Sydney, CC BY-SA 4.0, cropped
- Slide 9, journalists: Michal Bělka, BBC Broadcasting House newsroom 2013, CC BY-SA 4.0, cropped and tinted
- Slide 9, commuters: Purplecubeinc, 130 and 140 bus line overcrowding Image 2, CC BY-SA 4.0, cropped and tinted
- Slide 9, planners: AccuCities, 2019 City of London 3D model, CC BY-SA 4.0, cropped and tinted
- Slide 31, closing photo: -wuppertaler, AUS Sydney, Central Business District, Druitt Street 004, CC BY 4.0, cropped
