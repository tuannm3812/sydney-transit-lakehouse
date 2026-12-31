# Generated slide brief

Edit brief-content.json, then rebuild.

## 1. Sydney Transport
Live Lakehouse

Layout: cover

Reader question: What is this project and where does it stand?

Message: Introduce the project.

Exact face text:

- 94693 BIG DATA ENGINEERING
- Sydney Transport / Live Lakehouse
- A continuous record of Sydney’s live transport feeds, used to check which timetabled trips / ran and where buses bunched.
- Manh Tuan Nguyen
- TD School, University of Technology Sydney
- December 2026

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
- 4
- On the street
- 5
- The gap
- 3
- Results
- 6–7
- Eleven days, terms
- 8–9
- Worked examples
- 10
- Public dashboard
- 4
- Design
- 11
- Architecture
- 12–13
- Data trust, lessons
- 14–15
- Spark, the analyst
- 5
- Next
- 16
- Cost and host
- 17
- Limits, next steps

## 3. 99% of checked trips ran, but buses still bunch every afternoon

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
- 99% of checked trips ran, but buses still bunch every afternoon
- Launch-ready since 19 December 2026. Results cover 11 clean service days, 30 November to 10 December
- Sydney Transport Live Lakehouse
- 3
- The problem
- TfNSW publishes live vehicle and trip feeds every 10–15 s but keeps no continuous public bus / history, so nobody can check reliability over time.
- The approach
- • A collector keeps every new snapshot from 12 feeds; a light worker cleans them / • dbt compares each timetabled trip with the feed, every night
- About 1% did not run as planned
- Of 490,857 checked trips, 4,799 were cancelled and / 400 were ghosts: no trace, or gone mid-route.
- Bunching peaks at 4 and 5 pm
- 4.9% of weekday bus gaps were bunched then, / against 3.9% at 8 am (29 Nov to 12 Dec).
- Capture held above 99%
- The lowest of 12 feeds reached 99.84% over the / gate week, after an outage on day 3 restarted it.
- Every layer can be rebuilt
- A replay of one full day from raw files matched 672 / of 672 live table-hours.
- NEXT STEP
- The dashboard is public. Next: choose the long-term host by mid-January 2027, before the AWS credits run out.
- Details: Phases, page 31 · Milestones, page 32

## 4. Riders see the problem every day, but no lasting public record is kept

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
- Riders see the problem every day, but no lasting public record is kept
- Three everyday scenes¹, each answered by one feed the project keeps
- Sydney Transport Live Lakehouse
- 4
- Bunching
- 5,760 position snapshots a day per feed, enough to / see every pair arrive
- Waiting
- Bus trip updates are 68% of the 4.9 GB landed each / day
- Only now
- No continuous public bus archive since 2022; ours / starts 17 Nov 2026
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
- Once a service departs, its record is gone, so this / project keeps the feed.
- Details: Live feeds, page 20

## 5. Sydney has no continuous public bus history after June 2022

Layout: figure_evidence

Reader question: What gap does the project fill?

Message: The **results are public** today. The raw archive is still private; the proposal is to offer it to **TfNSW Open Data**.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- CONTEXT
- The gap
- Sydney has no continuous public bus history after June 2022
- Research and dashboards worldwide run on months of kept realtime data; Sydney's public record has gaps
- Sydney Transport Live Lakehouse
- 5
- 
- TAKEAWAY
- The results are public today. The raw / archive is still private; the proposal is to / offer it to TfNSW Open Data.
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
- A hobby delay map keeps raw data 14 days; this / project keeps every new snapshot.

## 6. 99% of checked trips ran; bunching is the everyday problem

Layout: figure_evidence

Reader question: What did the headline products find on real data?

Message: **About 1%** of checked trips were cancelled or ghosts¹; **1 bus gap in 20** bunches in the weekday afternoon peak.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- RESULTS
- Eleven days
- 99% of checked trips ran; bunching is the everyday problem
- Service days 30 November to 10 December 2026: 490,857 trips checked (82% of the timetable), 400 ghosts¹ (final report R4-01)
- Sydney Transport Live Lakehouse
- 6
- 
- Note: ¹ Ghost: a checked trip with no trace in the feed, or that left it with stops to go. Terms on slide 7.
- TAKEAWAY
- About 1% of checked trips were / cancelled or ghosts¹; 1 bus gap in 20 / bunches in the weekday afternoon peak.
- 1
- 1
- Nearly every trip ran
- 98.9% of the trips we could check ran to the end of / their route, or within two stops of it.
- 2
- 2
- Light rail was cancelled most
- 8.6% of its trips, against about 1% for trains, buses / and metro.
- 3
- 3
- Bunching is an afternoon problem
- Bus gaps bunched peak at 4.9% at 4 and 5 pm, / above 3.9% at 8 am.
- Details: Route 292, page 29

## 7. Six terms to read the rest of this deck

Layout: full_width_figure

Reader question: What do ghost, judged and bunched mean here?

Message: Give readers the six words the results slides use before they meet them.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- RESULTS
- Terms
- Six terms to read the rest of this deck
- One route, one morning: what can happen to a timetabled trip, plain words first and the repo's term underneath
- Sydney Transport Live Lakehouse
- 7
- Details: Glossary, page 35

## 8. A night at Strathfield: two platforms had no trains to Central

Layout: figure_evidence

Reader question: What does the network share hide on one night at one station?

Message: A **98.8%** day can hide a night with **no trains** on two platforms; the tables show it by station and hour.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- RESULTS
- One night
- A night at Strathfield: two platforms had no trains to Central
- Case study, Tuesday 15 December 2026: trains from Strathfield towards Central, 10 pm to 1:30 am, read from the gold tables¹
- Sydney Transport Live Lakehouse
- 8
- 
- Source: TfNSW service alert, 15 Dec 2026; the tree between Gordon and Hornsby also reported by N Globe and News USA Today (links in Sources).
- Note: ¹ Cancelled: the feed said so. Never seen: not in the feed at all. Terms on slide 7.
- TAKEAWAY
- A 98.8% day can hide a night with no / trains on two platforms; the tables show / it by station and hour.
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

## 9. Example: two route 309 buses 20 minutes apart ran as one

Layout: figure_evidence

Reader question: What does bunching look like?

Message: It repeats: **1,753 bunching events** on route 309 from 29 Nov to 27 Dec, the **fourth most** of any bus route.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- RESULTS
- One route
- Example: two route 309 buses 20 minutes apart ran as one
- Route 309 towards Redfern, Monday 23 November: where bunching happens, and one pair of buses from 4:10 pm
- Sydney Transport Live Lakehouse
- 9
- 
- TAKEAWAY
- It repeats: 1,753 bunching events on / route 309 from 29 Nov to 27 Dec, the / fourth most of any bus route.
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

## 10. The public site lets anyone check whether the bus turned up

Layout: figure_evidence

Reader question: Can someone outside the project use the results?

Message: The site shows **29 days**; the shares in this deck stay on the **11 days** of the final report.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- RESULTS
- Public site
- The public site lets anyone check whether the bus turned up
- sydney-transit-lakehouse.pages.dev, live since 10 December 2026; pages as they were on 28 December
- Sydney Transport Live Lakehouse
- 10
- 
- TAKEAWAY
- The site shows 29 days; the shares in this / deck stay on the 11 days of the final / report.
- 1
- 1
- Public, free to host
- No login; Cloudflare Pages’ free plan serves the / built site.
- 2
- 2
- Rebuilt every day
- A noon publish starts the build; the newest / complete day is live about 12:25 pm Sydney time.
- 3
- 3
- Watch an hour again
- The map replays any hour of the newest 7 days, / with bunched buses marked.
- Details: Product angles, page 30

## 11. One small collector feeds a bronze, silver and gold lakehouse

Layout: figure_evidence

Reader question: How does data flow from feed to product?

Message: Because the collector is separate, **history keeps landing** when the worker or a nightly build is down.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Architecture
- One small collector feeds a bronze, silver and gold lakehouse
- As built: the collector has run on AWS since 17 November and the light worker since 29 November, on one small server¹
- Sydney Transport Live Lakehouse
- 11
- 
- Note: ¹ Bronze: a log of raw files read. Silver: cleaned rows. Gold: answer tables. Terms on slide 7.
- TAKEAWAY
- Because the collector is separate, / history keeps landing when the worker / or a nightly build is down.
- 1
- 1
- The only part that must never stop
- Polls every 15 to 60 s, stamps fetch time and skips / unchanged snapshots by hash.
- 2
- 2
- A light path, not a big engine
- A small light worker builds the tables; Spark was / only a one-day benchmark.
- 3
- 3
- Medallion layers, written once
- The worker writes bronze and silver in Iceberg; dbt / builds gold in DuckDB.
- 4
- 4
- Nothing ships untested
- dbt tests run every night: a failed build is not / published.
- Details: pages 21–28

## 12. The data met its targets, and the checks caught what went wrong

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
- Data trust
- The data met its targets, and the checks caught what went wrong
- Targets from the repo, measured on the live server from 17 November 2026
- Sydney Transport Live Lakehouse
- 12
- 
- TAKEAWAY
- Published SLAs: queryable within 60 s, / gold built nightly from 10:30 am / Sydney, 99% daily capture.
- 1
- 1
- The check did its job
- A 36-minute TfNSW outage on 20 Nov failed the / gate, so the 7-day clock restarted.
- 2
- 2
- Feed faults can look like ghosts
- An empty metro feed on 11 Dec made 129 false / ghosts; an empty or frozen feed is now not judged.
- 3
- 3
- The join holds for buses
- 99.7% of 9,639 realtime bus trips matched on real / data; every mode is now checked nightly.

## 13. Running it live changed four assumptions

Layout: figure_evidence

Reader question: What did running it live teach us?

Message: Each change follows a **measured limit** of the feed or the server, not a guess.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Live lessons
- Running it live changed four assumptions
- Measured on the live feeds, 16 to 18 November 2026; the right column is what runs today
- Sydney Transport Live Lakehouse
- 13
- 
- TAKEAWAY
- Each change follows a measured limit of / the feed or the server, not a guess.
- 1
- 1
- Limits are found, not read
- The gateway sends no rate-limit headers, so only / a live run could find the safe rate.
- 2
- 2
- One feed is the bill
- Bus trip updates resend the whole network every / 30 s, so size grows with polls, not events.
- 3
- 3
- Keep raw, parse later
- Because raw bytes are kept, a parser fix can / rebuild the history.

## 14. Spark matched the worker's tables, at about 7 times the memory

Layout: full_width_figure

Reader question: Was the light worker the right call over Spark?

Message: Show the architecture choice was tested, not assumed.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Engine choice
- Spark matched the worker's tables, at about 7 times the memory
- One real day, Wednesday 2 December, replayed through Spark on an 8 GB server and through the light worker
- Sydney Transport Live Lakehouse
- 14

## 15. Ask the network: 18 of 30 at first, 30 of 30 after tuning

Layout: figure_evidence

Reader question: Can a reader ask the data a question in plain words and trust the answer?

Message: Answers come in plain words with the SQL behind them; **30 of 30** is on tuned questions, so a held-out set comes next.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- DESIGN
- Ask the network
- Ask the network: 18 of 30 at first, 30 of 30 after tuning
- Claude writes read-only DuckDB SQL over the public extract, graded by execution match on 30 Nov to 6 Dec data
- Sydney Transport Live Lakehouse
- 15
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

## 16. AWS has cost USD 37.58 so far, all paid by credits

Layout: figure_evidence

Reader question: What does it cost to run?

Message: Choose the host **by mid-January 2027**: the AWS credits run out **between late January and early March**.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- NEXT
- Cost and host
- AWS has cost USD 37.58 so far, all paid by credits
- AWS Billing, read 13 December 2026: 17 November to 13 December, before credits¹ (R4-01); the budget is AUD 30 a month
- Sydney Transport Live Lakehouse
- 16
- 
- Note: ¹ Before credits; the free plan's USD 120 of credits pay all of it. December includes the Spark benchmark host, so the always-on rate is likely lower.
- TAKEAWAY
- Choose the host by mid-January 2027: / the AWS credits run out between late / January and early March.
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
- Staying on AWS costs about AUD 54 a month, / nearly twice the AUD 30 budget.
- Details: Paid platforms, page 33

## 17. What the results cannot say yet, and what comes next

Layout: full_width_figure

Reader question: What should a reader not conclude, and what happens next?

Message: State the limits plainly and the step that answers each.

Exact face text:

- 1
- 2
- 3
- 4
- 5
- NEXT
- Limits and next steps
- What the results cannot say yet, and what comes next
- Limits and next steps from the final report; host prices checked 27 December 2026
- Sydney Transport Live Lakehouse
- 17
- Details: Decisions, page 34

## 18. The public site lets anyone check whether the bus turned up

Layout: closing_summary

Reader question: What did we find, what supports it and what comes next?

Message: Close the main deck: result, evidence, next step, and where to find the work.

Exact face text:

- Thank you
- Questions, ideas and code reviews welcome
- The public site lets anyone check / whether the bus turned up
- Result
- 99% of checked trips ran
- On weekdays at 4 and 5 pm, 1 bus gap in 20 bunched (29 Nov to 12 Dec)
- Evidence
- 490,857 trips checked over 11 days, 82% of the timetable
- The dashboard, code and report are public
- Next
- Choose the long-term host by mid-January 2027
- Then test the analyst on questions it has not seen
- sydney-transit-lakehouse.pages.dev
- Code and report on GitHub
- Manh Tuan Nguyen
- TD School, University of Technology Sydney
- github.com/tuannm3812/sydney-transit-lakehouse

## 19. Appendix: the detail behind the story

Layout: appendix_contents

Reader question: Where is the supporting detail?

Message: Signpost the appendix after the close.

Exact face text:

- APPENDIX
- Contents
- Appendix: the detail behind the story
- The method, the design in detail, the plan and the sources
- Sydney Transport Live Lakehouse
- 19
- 20
- What the live feeds are
- 21
- Twelve feeds inside the daily quota
- 22
- One poll through three layers
- 23
- Data dictionary
- 24
- The full lakehouse
- 25
- Bronze layer in detail
- 26
- Silver layer in detail
- 27
- Gold layer in detail
- 28
- Why these tools
- 29
- Route 292: a ghost day set aside
- 30
- Eight product angles
- 31
- Five phases and their gates
- 32
- Milestones and skills
- 33
- Paid platforms: estimated cost
- 34
- Decisions so far
- 35
- Glossary
- 36
- Sources
- 37
- Sources: storm, prior work, prices
- 38
- Image credits

## 20. The feeds are live, but they are snapshots you poll

Layout: figure_evidence

Reader question: Is this really live data, and what are its limits?

Message: The project turns a polled API into a **true event stream** and keeps what TfNSW does not.

Exact face text:

- APPENDIX
- On the street › Live feeds
- The feeds are live, but they are snapshots you poll
- A 3-minute slice¹ of what the collector keeps; TfNSW Open Data Hub, GTFS-realtime protobuf, cadences as configured
- Sydney Transport Live Lakehouse
- 20
- 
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
- ← Back to page 4

## 21. Twelve feeds use 70% of the daily quota

Layout: figure_evidence

Reader question: Can we poll often enough without breaking the quota?

Message: The quota now holds **12 feeds at 70%**; other light rail lines need their paths and quota checked first.

Exact face text:

- APPENDIX
- Architecture › Quota
- Twelve feeds use 70% of the daily quota
- Calls a day¹ against TfNSW's 60,000 quota: 8 feeds measured over 24 hours; light rail and ferries live since 18 Nov, from their schedule
- Sydney Transport Live Lakehouse
- 21
- 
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
- ← Back to page 11

## 22. One vehicle poll becomes a bronze row, a silver event and a headway

Layout: figure_evidence

Reader question: How does one poll become a reliability measure?

Message: Every layer is **live**: the same three steps turn every poll into raw, cleaned and answers.

Exact face text:

- APPENDIX
- Architecture › One record
- One vehicle poll becomes a bronze row, a silver event and a headway
- The real tables and rules; bronze and silver update all day, gold is built nightly
- Sydney Transport Live Lakehouse
- 22
- 
- TAKEAWAY
- Every layer is live: the same three steps / turn every poll into raw, cleaned and / answers.
- 1
- 1
- Keep the evidence untouched
- Raw protobuf lets a parser bug be fixed by / replay.
- 2
- 2
- Make polls into events
- The same vehicle seen twice is one event; a bus / over 150 km/h is quarantined.
- 3
- 3
- Measure against the promise
- Bunching is only visible when actual headway / meets the schedule.
- ← Back to page 11

## 23. A data dictionary covers every column, generated from the code

Layout: figure_evidence

Reader question: Can someone else query the lakehouse without asking?

Message: Anyone can read what a column means without asking: **545 columns**, each with its type, unit and source.

Exact face text:

- APPENDIX
- Architecture › Data dictionary
- A data dictionary covers every column, generated from the code
- Tables and columns per layer, what each column records, and the rules readers most often get wrong
- Sydney Transport Live Lakehouse
- 23
- 
- TAKEAWAY
- Anyone can read what a column means / without asking: 545 columns, each with / its type, unit and source.
- 1
- 1
- Raw to public, one page
- 41 tables and files, from the poll manifest to the / Parquet files the dashboard reads.
- 2
- 2
- It can't drift from the code
- Built from the schemas and dbt YAML; a test fails / on any undocumented column.
- 3
- 3
- Written where readers trip
- Each rule links to the decision that made it, so a / query writer can see why.
- ← Back to page 11

## 24. The full lakehouse as built, from feeds to public products

Layout: full_width_figure

Reader question: What runs in production, end to end?

Message: Show the whole target system in one picture, without phase labels.

Exact face text:

- APPENDIX
- Architecture › Full diagram
- The full lakehouse as built, from feeds to public products
- 
- Sydney Transport Live Lakehouse
- 24
- ← Back to page 11

## 25. Bronze: keep every byte exactly as it arrived

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Raw files are **append only**, partitioned by feed, date and hour in UTC, and every one is kept in S3.

Exact face text:

- APPENDIX
- Architecture › Bronze
- Bronze: keep every byte exactly as it arrived
- What lands from TfNSW, how it is written, and the table that logs it
- Sydney Transport Live Lakehouse
- 25
- 
- TAKEAWAY
- Raw files are append only, partitioned by / feed, date and hour in UTC, and every / one is kept in S3.
- 1
- 1
- Why keep raw bytes?
- Nothing is parsed at ingest, so a parser bug is fixed / by replaying raw, not by losing data.
- 2
- 2
- Why log every poll?
- Failures and repeats get a line too, so capture rate / and quota are measured, not guessed.
- 3
- 3
- Why hash each snapshot?
- A repeat is not stored twice; bus trip updates still / land 3.4 GB a day, two thirds of the disk.
- ← Back to page 11

## 26. Silver: one row per fact, written only when it changes

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Silver is **trusted and rebuildable**; bus predictions are the next thing to slim.

Exact face text:

- APPENDIX
- Architecture › Silver
- Silver: one row per fact, written only when it changes
- How snapshots become change-only facts, table by table
- Sydney Transport Live Lakehouse
- 26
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
- ← Back to page 11

## 27. Gold: small answer tables the products read

Layout: figure_evidence

Reader question: What happens in this layer, table by table?

Message: Facts keep events at their **natural grain**; marts roll them up by route, hour and day for the products.

Exact face text:

- APPENDIX
- Architecture › Gold
- Gold: small answer tables the products read
- Three fact tables at their natural grain, and the marts and product tables built from them
- Sydney Transport Live Lakehouse
- 27
- 
- TAKEAWAY
- Facts keep events at their natural grain; / marts roll them up by route, hour and day / for the products.
- 1
- 1
- Why not say the bus did not run?
- A tracker can fail, so never seen carries a / confidence level built from the evidence.
- 2
- 2
- Why three facts, three grains?
- One question per grain: / • trip × day: did it run? / • trip × stop: was it on time? / • bus pair × stop: bunched?
- 3
- 3
- Why keep every test result?
- The public quality page reads them, and a failed / build is not published.
- ← Back to page 11

## 28. Each layer picks the cheap open tool that still scales

Layout: figure_evidence

Reader question: Why these tools?

Message: Open formats keep the **managed upgrade** a configuration change.

Exact face text:

- APPENDIX
- Architecture › Tools
- Each layer picks the cheap open tool that still scales
- What runs today, with the alternative we did not pick struck through
- Sydney Transport Live Lakehouse
- 28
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
- Each tool has a managed equivalent that reads the / same open tables.
- ← Back to page 11

## 29. Checked and set aside: route 292’s missing day did not repeat

Layout: figure_evidence

Reader question: How do we tell a finding from a one-off?

Message: One striking day is a **lead to check**, not a finding; route 309’s bunching repeats, this did not.

Exact face text:

- APPENDIX
- Eleven days › Route 292
- Checked and set aside: route 292’s missing day did not repeat
- Route 292, Busways North West, Monday 23 November: a one-day anomaly, more likely in the timetable or the feed than on the road
- Sydney Transport Live Lakehouse
- 29
- 
- TAKEAWAY
- One striking day is a lead to check, not a / finding; route 309’s bunching repeats, / this did not.
- 1
- 1
- A striking first result
- On one Monday 66 of 98 checked trips never / appeared, so it looked like the story to tell.
- 2
- 2
- Then it went away
- From 29 Nov to 27 Dec: 0 ghosts. All 66 sat in one / timetable service.
- 3
- 3
- Not our capture
- Sampled trips were absent from every raw / snapshot, checked by hand by the author.
- ← Back to page 6

## 30. Eight product angles, mapped by effort and archive needed

Layout: full_width_figure

Reader question: Which ideas are worth building, and when?

Message: Brainstorm map of all angles.

Exact face text:

- APPENDIX
- Public site › Product angles
- Eight product angles, mapped by effort and archive needed
- Effort from the plan; archive need from its notes on which angles come almost free once the lakehouse exists
- Sydney Transport Live Lakehouse
- 30
- ← Back to page 10

## 31. Five phases, each with a gate, and launch-ready on 19 December

Layout: full_width_figure

Reader question: What is the plan, and where are we in it?

Message: Show the phase plan and the current position.

Exact face text:

- APPENDIX
- Project summary › Phases
- Five phases, each with a gate, and launch-ready on 19 December
- Plan revised 24 November, status at 28 December 2026: Phases 0 to 3 passed their gates; the live gate has 13 green days in a row
- Sydney Transport Live Lakehouse
- 31
- ← Back to page 3

## 32. What this project proves, milestone by milestone

Layout: full_width_figure

Reader question: What does the project prove to a hiring manager?

Message: Tie the build to the roles Mike is targeting.

Exact face text:

- APPENDIX
- Project summary › Milestones
- What this project proves, milestone by milestone
- 
- Sydney Transport Live Lakehouse
- 32
- ← Back to page 3

## 33. Snowflake or Databricks would cost about 4 to 8 times our stack

Layout: figure_evidence

Reader question: What would Databricks or Snowflake cost?

Message: At **5 GB a day**, budget wins; paid pays off with **more data, users or streaming**.

Exact face text:

- APPENDIX
- Cost and host › Paid platforms
- Snowflake or Databricks would cost about 4 to 8 times our stack
- Estimated USD a month for the same workload¹, from list prices read 24 November 2026; AWS-native and BigQuery stay close to ours
- Sydney Transport Live Lakehouse
- 33
- 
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
- ← Back to page 16

## 34. 102 decisions logged; the long-term host is still open

Layout: full_width_figure

Reader question: What still needs deciding?

Message: Track decisions. Mirror rows in the repo's docs/decisions log with D-NNN numbers.

Exact face text:

- APPENDIX
- Limits and next steps › Decisions
- 102 decisions logged; the long-term host is still open
- Logged in the repo's docs/3_decisions.md, to 21 December 2026
- Sydney Transport Live Lakehouse
- 34
- ← Back to page 17

## 35. Glossary: every term the deck uses

Layout: full_width_figure

Reader question: What does each term mean?

Message: Full glossary for readers of the appendix.

Exact face text:

- APPENDIX
- Terms › Glossary
- Glossary: every term the deck uses
- Plain words first, the repo's own name beside it in small caps, as in docs/14_data_dictionary.md
- Sydney Transport Live Lakehouse
- 35
- ← Back to page 7

## 36. Sources

Layout: references

Reader question: Where are the sources?

Message: Source list.

Exact face text:

- APPENDIX
- Sources
- Sources
- Public sources and the project repository; provenance in sources.md
- Sydney Transport Live Lakehouse
- 36
- Project repo, slides 3 to 34: code, STATUS, 102 decisions, reports R0-01 to R4-01 and the 28 Dec content check (commit 5b39c0d)
- Feed terms, slide 20: TfNSW Open Data Hub FAQ, for API keys, quotas and the CC BY 4.0 licence
- Feed format, slides 20 and 22: TfNSW GTFS and GTFS-R Implementation Specification v2 (June 2025)
- Feed limits, slide 21: Open Data Forum thread 1006 on quota 503s, why polling stays at 1 call a second
- Prior work, slide 5: Boudabbous et al. (2026), Montreal delay prediction from 7 months of positions
- Prior work, slide 5: Sun et al. (2016), Nashville Transit-Hub, realtime and predictive analytics
- Prior work, slide 5: Moreira-Matias et al., Porto bunching alerts from streaming data
- Standards and archives, slide 5: GTFS-realtime launch (Google, 22 Aug 2011); TransitMatters dashboard (Streetsblog, 11 Aug 2020); Cal-ITP data-infra

## 37. Sources: the storm, Sydney prior work and platform prices

Layout: references

Reader question: What backs the Strathfield case, the Sydney prior work and the price estimates?

Message: Sources for the Strathfield case study.

Exact face text:

- APPENDIX
- Sources
- Sources: the storm, Sydney prior work and platform prices
- The Strathfield case study (slide 8), earlier work on Sydney (slide 5) and the cost estimates (slide 33)
- Sydney Transport Live Lakehouse
- 37
- Main source: the Strathfield case study, with TfNSW’s service alert of 15 Dec 2026 (“Now ending at Strathfield due to a tree … at Waitara”)
- Method: the query walkthrough, with the SQL and real output behind slide 8
- News, backs the tree: N Globe, Sydney severe thunderstorm, 15,000 without power, 15 Dec 2026 (trains suspended, Gordon to Hornsby)
- News, backs the trains: News USA Today, Severe storm slams Sydney, cuts power to 15,000 homes and halts trains, 15 Dec 2026
- News, weather only: The Watchers, Sydney severe thunderstorm, 50 mm of rain in an hour, 15 Dec 2026 (storm only, no rail detail)
- Sydney prior work, slide 5: Xian et al. (2024), Nature Scientific Data 11
- Sydney archives, slide 5: Open Data Forum thread 2052 on historical GTFS and GTFS-realtime
- Platform prices, slide 33: Snowflake pricing guide; BigQuery, Athena, Glue and Databricks pages are listed in sources.md (read 24 Nov 2026)

## 38. Image credits

Layout: references

Reader question: Who took the photos?

Message: 

Exact face text:

- APPENDIX
- Image credits
- Image credits
- Photos via Wikimedia Commons, crops under the same licence. Mode symbols and logo © State of New South Wales (Transport for NSW).
- Sydney Transport Live Lakehouse
- 38
- Slide 1, cover: Nick-D, Bus stops in front of the QVB (December 2021), CC BY-SA 4.0, cropped
- Slide 4, bunching: -wuppertaler, AUS Sydney, Central Business District, York Street 002, CC BY 4.0, cropped
- Slide 4, waiting: -wuppertaler, AUS Sydney, Central Business District, York Street 008, CC BY 4.0, cropped
- Slide 4, only now: MDRX, Central Station Departures Board Sydney, CC BY-SA 4.0, cropped
- Slide 18, closing photo: -wuppertaler, AUS Sydney, Central Business District, Druitt Street 004, CC BY 4.0, cropped
