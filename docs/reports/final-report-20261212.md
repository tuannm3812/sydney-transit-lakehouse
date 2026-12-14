---
id: R4-01
title: Sydney transit lakehouse final report
subtitle: What the live lakehouse built from Transport for NSW's realtime feeds, how each phase gate went, and what eleven clean service days show about ghost trips and bunching.
phase: 4
status: Draft
verdict: Info
date: 2026-12-12
window: collector live from 17 Nov 2026; product figures for service days 30 Nov to 10 Dec 2026 (Sydney), about 29 Nov 13:00 to 10 Dec 17:00 UTC
commit: f5163d0 (D-094; gold of 29 Nov to 12 Dec rebuilt and published 13 Dec 19:55 UTC)
environment: AWS EC2 t3.small in ap-southeast-2 (Sydney), Docker Compose (D-015, D-016); public extract published 13 Dec 19:55 UTC after every day was rebuilt on D-094, read with DuckDB on Mike's Mac; Python 3.12, DuckDB, dbt-core with dbt-duckdb, and PyIceberg at the versions pinned in pyproject.toml
decisions: D-002, D-023, D-026, D-037, D-038, D-045, D-046, D-057, D-058, D-064, D-083, D-085, D-086, D-087, D-089, D-090, D-092, D-094
evidence: R0-02, R1-03, R1-04, R2-02, R3-01, R3-02 and the analyst eval reports in docs/reports/; the public extract in object storage (public/, queries in the Appendix); docs/3_decisions.md; docs/10_incidents.md
---

# Sydney transit lakehouse final report

## Summary

> The lakehouse works on live data end to end. Over the 11 clean service days from 30 Nov to 10 Dec 2026 it judged **490,857 trips**, found **400 ghost trips (0.08%)** and **27,076 bus bunching events**, and every phase gate passed, some only after fixes, rebuilds and documented exceptions.

- **Capture held above 99% on all 12 feeds for the 7-day Phase 0 gate,** with the lowest feed at 99.84% (section 3.1, R0-02).
- **A replayed day matched the live tables on 672 of 672 table-hours,** and the slowest feed's p95 fetch-to-row time was 26.8 s against a 60 s bar off-peak (R1-03). In the Monday 14 Dec morning peak it was at most **34.9 s to the committed row** (section 3.1).
- **Ghost trips are rare, and most are school and charter runs.** 356 of the 400 left the feed early, and school and charter routes such as 10T1, 26T1 and 10F3 hold a fifth of them; these can run without tracking, so they are trips not seen in the feed rather than proof of a missing bus (section 3.3).
- **The hand-check removed a quarter of the first count.** 141 of the first 541 ghosts cannot be judged from this feed: bus trips the feed drops about two hours after their start, and Bathurst to Lithgow trains it never tracks. This does not show they ran; gold now leaves them not judged (section 3.5, D-094, I-46).
- **Bus bunching peaks in the afternoon.** On weekdays 4.9% of bus gaps were bunched at 4 and 5 pm, against 2.8% at 7 am (section 3.4).
- **Three upstream feed faults and two feed habits needed their own rules** (D-081, D-084 and D-085, D-092, D-094), or they would have produced ghosts the feed cannot support, or wrongly unjudged trips. The last one, an empty metro feed from 11 Dec, is why 11 Dec is left out here (section 3.5, I-45).
- **AWS has cost USD 37.58 to date, all paid by credits,** but December's rate of about USD 57 a month is roughly three times the AUD 30 budget, and the USD 82.42 of credits left run out between late January and the start of March 2027, when the free-plan account closes unless upgraded (section 3.7).

## Scope and method

This report closes the project before its public launch. It collects the gate results already reported in R0-02 to R3-02, and adds product figures from the public extract the dashboard serves.

```flow
source | TfNSW Open Data | 12 realtime and timetable feeds
raw | Collector | every poll in the manifest
store | Hour tars | object storage, replay source
silver | Silver tables | light worker, every 30 s
gold | Gold marts | dbt on DuckDB, one service day a night
check | Public extract | dashboard and analyst read only this
```

The product figures come from the public extract published on 12 Dec 09:08 UTC, built by the gold image at 506e29f, and were checked again on the 14:38 UTC extract published after 11 Dec was rebuilt at cd2cf5b: every figure for 30 Nov to 10 Dec was unchanged. They cover service days 30 Nov to 10 Dec 2026, the 11 days in a row that the live quality gate judged green. 29 Nov is left out because metro capture was red that day, and 11 Dec because the metro feeds went empty that evening (I-45). The queries are in the Appendix.

Cost comes from the AWS Billing pages Mike read on 13 Dec: the cost breakdown, before credits, and the free-plan balance (section 3.7). Out of scope: the long-term host decision (D-015), which is due by the end of January 2027.

## Results

### Phase gates

| Phase | Gate | Result | Report | Check |
|---|---|---|---|---|
| 0. Collect first | 7 days at 99% capture or more on every feed | lowest feed 99.84%, 21 to 28 Nov | R0-02 | Pass |
| 1. Build the lakehouse | a replayed day matches the live tables; p95 fetch to row within 60 s | 672 of 672 table-hours identical; slowest p95 26.8 s (Sunday night, to the pre-commit stamp) | R1-03 | Pass |
| 2. Reliability marts | 7 service days in a row with the quality checks green | 30 Nov to 6 Dec, with the short-outage allowance (D-081) | R2-02 | Pass |
| 3. Ghost trips and bunching | at least 18 of 20 sampled ghost trips hold up, no pipeline miss | **20 of 20**, 0 pipeline misses | R3-02 | Pass |

Phase 1 failed its first check on 29 Nov (R1-02): the replay ran out of memory and bus trip updates had a p95 of 62.0 s. Both were fixed the same day (D-061, D-063). Phase 2 passed only after several gold fixes and a rebuild of the window's days, and 6 Dec counts green under the short-outage allowance (D-081). Phase 3 failed its first hand-check on 8 Dec with 6 pipeline misses, which turned out to be 2 judging bugs, fixed in D-085. The Phase 3 hand-check compares each ghost trip with the raw feed snapshots, not with vehicles seen on the road.

R1-03 measured latency over 1.6 hours on a Sunday night, and only to the worker's stamp taken just before each commit. To close that gap, the same `worker latency` check ran read-only on the collector over the weekday morning peak, Monday 14 Dec 7 to 10 am Sydney (13 Dec 20:00 to 23:00 UTC), on 5,157 files, and added each pass's longest stamp-to-commit time from the worker log. The last column is therefore a ceiling on the time to a committed row, not an estimate. All 11 realtime feeds were within the 60 s bar.

| Feed | p95 to the stamp | p95 to the last commit, at most |
|---|---:|---:|
| Bus trip updates | 31.9 s | **34.9 s** |
| Bus positions | 30.7 s | 33.3 s |
| Metro positions | 29.6 s | 32.3 s |
| Light rail trip updates | 29.8 s | 32.2 s |
| Metro trip updates | 28.7 s | 32.0 s |
| Train positions | 28.6 s | 31.3 s |
| Ferry trip updates | 29.2 s | 30.9 s |
| Light rail positions | 25.9 s | 28.6 s |
| Train trip updates | 24.9 s | 27.6 s |
| Service alerts | 18.4 s | 21.2 s |
| Ferry positions | 12.7 s | 15.4 s |

At 08:50 Sydney the worker paused for about 50 s to load a new TfNSW timetable; 2 of the 5,157 files may have taken just over 60 s (61.5 s at most), and the next pass caught up.

### Volume

At f5163d0, public extract, service days 30 Nov to 10 Dec.

| Measure | Value |
|---|---:|
| Trips scheduled | 595,660 |
| Trips judged | **490,857** |
| Trips ran | 485,658 |
| Trips cancelled in the feed | 4,799 |
| Ghost trips, missing | 44 |
| Ghost trips, vanished | 356 |
| Bus bunching events | 27,076 |

Trips are judged only when capture covered their whole run and their operator was in the realtime feed that day (D-038, D-048). About 82% of scheduled trips were judged. Weekend days judge a larger share (91 to 93%), as fewer trips run outside realtime coverage.

The realtime feeds matched the timetable well: by mode, the mean daily share of realtime trips found in the timetable was 0.9999 for bus, 0.9997 for train and light rail, 0.9978 for metro and 0.9960 for ferry.

### Ghost trips

At f5163d0, public extract, service days 30 Nov to 10 Dec.

| Mode | Trips judged | Ghost trips | Share |
|---|---:|---:|---:|
| Bus | 444,459 | **387** | 0.09% |
| Trains | 31,529 | 12 | 0.04% |
| Light rail | 3,119 | 1 | 0.03% |
| Metro | 4,280 | 0 | 0.00% |
| Ferries | 7,470 | 0 | 0.00% |
| All modes | 490,857 | 400 | 0.08% |

| Route | Operator | Ghost trips | Trips judged | Share |
|---|---|---:|---:|---:|
| 10T1 | North Sydney Bus Charter | **33** | 454 | 7.3% |
| 350 | Transdev John Holland Buses | 28 | 2,509 | 1.1% |
| 26T1 | Near or Far Bus and Coach | 23 | 326 | 7.1% |
| 10F3 | CDC Charter | 16 | 500 | 3.2% |
| 10T1 | CDC Charter | 10 | 178 | 5.6% |

With 11 Dec added, 12 days give 477 ghost trips of 539,165 judged (0.09%); 22 of that day's 77 are one charter route, 62SC, which had 22 of its 25 trips missing and 3 run. The hand-check found all 22 absent from the raw feed, so the pipeline lost nothing, but a charter bus can run without tracking, so they are unproven. Metro on 11 Dec is judged only until the feed went empty at 18:07 Sydney.

A trip is **missing** when it was never seen in the feed, and **vanished** when it left the feed with more than two stops to go (D-045). The 400 are 34 missing trips with high confidence, 10 missing with low confidence and 356 vanished trips with medium confidence (D-045). Four of the top five routes are school or charter runs (route codes ending in T1 or F3), so the dashboard words them as "not seen in the feed", not "did not run".

The first count, before D-094, was 541. The 13 Dec hand-check of its top routes against the raw feed (I-46) found 79 bus trips timetabled for over two hours that the feed stopped listing at about 120 minutes, with stops to go (routes 410, 2451, S908, 57, 6302, S913 and 847), and 62 four-stop Bathurst to Lithgow trains of the Blue Mountains line that never have a trip update (3 of them had a vehicle position only). The feed cannot say whether these trips ran, so they are not judged rather than counted as ran. Rebuilt on D-094, the ran, cancelled and scheduled counts did not change on any day; only these 141 ghosts became not judged, and no new ghost appeared.

### Bunching

At f5163d0, public extract. The by-hour table holds every day of the publish window, 29 Nov to 12 Dec; the per-mode shares are for 30 Nov to 10 Dec.

| Mode | Headways | Bunched share |
|---|---:|---:|
| Bus | 15,153,954 | **2.91%** |
| Trains | 116,368 | 0.35% |
| Ferries | 7,285 | 0.23% |
| Metro | 45,017 | 0.00% |

```chart
title: Share of weekday bus gaps bunched by hour, 29 Nov to 12 Dec
unit: %
6 am: 0.81
7 am: 2.78
8 am: 3.88
9 am: 3.32
10 am: 2.19
11 am: 1.91
12 pm: 2.15
1 pm: 2.42
2 pm: 2.50
3 pm: 4.11
4 pm: 4.94
5 pm: 4.94
6 pm: 4.84
7 pm: 2.92
8 pm: 1.64
```

| Hour (Sydney) | 6 am | 7 am | 8 am | 9 am | 10 am | 11 am | 12 pm | 1 pm | 2 pm | 3 pm | 4 pm | 5 pm | 6 pm | 7 pm | 8 pm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bunched share, % | 0.81 | 2.78 | 3.88 | 3.32 | 2.19 | 1.91 | 2.15 | 2.42 | 2.50 | 4.11 | 4.94 | 4.94 | 4.84 | 2.92 | 1.64 |

A gap is bunched when the observed gap between two vehicles is under a third of the timetabled gap, and a **bunching event** is two consecutive vehicles of a route and direction bunched at 3 or more stops (D-045). Light rail has no bunching figures, as its feed gives no stop arrivals (O-04). Route 333 had 2,100 of the 27,076 bus bunching events, more than twice the next route (390X, 883). The top 10 routes hold 8,406, or 31%.

### Feed faults the rules had to absorb

| When (UTC) | Feed fault | Effect without a rule | Rule |
|---|---|---|---|
| 6 Dec 02:43 | 6-minute TfNSW outage, every feed | capture 0.70 to 0.79 in every mode | D-081 (short outages bridged) |
| 28 Nov 14:51 | bus feeds served the same bytes for 2.8 hours | every bus due then never seen | D-084, D-085 (frozen feed not judged) |
| 11 Dec 07:07 | both metro feeds answered empty, for at least 19 hours | **129 false metro ghosts** | D-092 (empty feed not judged) |
| every day | bus feed stops listing a trip about 120 minutes after its timetabled start | **79 bus ghosts the feed cannot support** (30 Nov to 10 Dec) | D-094 (listing cap not judged) |
| every day | four-stop Bathurst to Lithgow trains never in the trip updates | **62 train ghosts the feed cannot support** | D-094 (untracked train runs not judged) |

Every poll succeeded in the last four cases, so capture held. The live watch then checked only that polls arrive and are fresh, so it did not alert on either (I-45); an alert for a feed that stays empty in service hours has been live since 12 Dec (D-093, PR 102). The short-outage rule fixed trips that would otherwise not have been judged; the frozen-feed and empty-feed rules removed false ghosts, 129 of them on 11 Dec for the empty metro feed.

### Ask the network

The command-line analyst (D-089) answers questions with SQL over the same public extract. On a 30-question eval over 30 Nov to 6 Dec, graded by whether its query returns the reference result, it scored 18 of 30 on the first strict run, 28 of 30 after fixing reference bugs and the answer-query rule, and **30 of 30** after an external review's fixes, at about USD 0.59 a run (`analyst-eval-20261211.md`).

### Cost

AWS has cost **USD 37.58 so far, before credits**: USD 14.86 for 17 to 30 Nov and USD 22.72 for December to date (AWS Billing cost breakdown, read 13 Dec). The account holds only this project, and the free-plan credits pay all of it: USD 120 granted (D-015 expected up to 200), **USD 82.42 left** on 13 Dec, with the plan period running to 17 May 2027.

| Service | November | December to date | Total |
|---|---:|---:|---:|
| EC2 instances | 8.69 | 16.18 | 24.87 |
| EC2 other (mostly EBS volumes) | 4.17 | 3.83 | 8.00 |
| VPC (likely the public IPv4 address) | 1.65 | 1.78 | 3.43 |
| S3 (raw hour tars, public extract) | 0.35 | 0.93 | 1.28 |
| Other services | 0.00 | 0.00 | 0.00 |
| **Total** | **14.86** | **22.72** | **37.58** |

December runs at about USD 1.90 a day against about USD 1.05 in November. It includes the Spark benchmark host (3 to 9 Dec, D-083), so the always-on rate after the benchmark is likely lower, but this bill does not separate it. At December's rate a full month is about USD 57, roughly AUD 85, which is well over the AUD 30 a month budget (D-011). Cloudflare Pages and Stadia map tiles are on free tiers, and Claude API calls for the analyst eval (about USD 0.59 a run) are billed separately and are not in these figures.

At December's rate the credits left last about 43 days, to about 25 Jan 2027; at November's rate, to about 1 March. December includes the Spark benchmark host, so the likely date falls between the two, late January to the start of March. A free-plan account closes when its credits run out, and AWS keeps its resources and data for 90 days unless the account is upgraded to a paid plan ([AWS Billing docs](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)), so the collector would stop at that point.

## Findings

- **A small always-on worker is enough for a city's realtime feeds.** It fits in about 900 MB, kept the slowest feed's p95 from fetch to committed row at or under 34.9 s in a weekday morning peak (14 Dec), and replays a day in 47 minutes. Spark built identical tables with lower latency, but needed about six times the memory (R1-04, D-083).
- **Ghost trips are under one in a thousand judged trips,** and nearly nine in ten of them are trips that left the feed early rather than never appearing (section 3.3).
- **A ghost count needs a hand-check of why trips left the feed, not only that they did.** The Phase 3 check (20 of 20) confirmed the flags match the raw feed; the 13 Dec check of the top routes showed a quarter of them were the feed's own habits (D-094, I-46). The top routes now are school and charter runs, which can run untracked.
- **Bunching is an afternoon problem.** The weekday bus share rises from 2.8% at 7 am to 4.8 to 4.9% in the 4, 5 and 6 pm hours, then drops to 2.9% at 7 pm, and one route, 333, accounts for 8% of all bus bunching events (section 3.4).
- **The host decision is due sooner than planned.** AWS has cost USD 37.58 so far, all paid by credits, but December's rate (about USD 57 a month) is about three times the AUD 30 budget, and the USD 82.42 left runs out between late January and the start of March 2027, when the free-plan account would close (section 3.7).
- **Most hard work went into telling a feed fault from a missing bus.** The rules for briefly failing, frozen and empty feeds (D-081, D-084, D-085, D-092) each handled a fault the quality bars alone did not catch: the empty-feed rule removed 129 false metro ghosts, and the short-outage rule kept trips judgeable (section 3.5).

## Limits

- **The peak latency is one weekday morning,** 14 Dec, not a guarantee for every peak; a timetable reload can pause the worker for about 50 s.
- **Never seen is not proof that a trip did not run.** A vehicle can run without realtime tracking; the dashboard says "timetable honesty" for this reason.
- **The figures cover 11 days in late spring and early summer** (10 of them in December), with no public holidays and no school holidays. They are not a seasonal average.
- **About 18% of scheduled trips were not judged,** mostly trips of operators or times without realtime coverage. Ghost shares are over judged trips only.
- **The bunching by-hour table is not cut to the 11 days.** It holds the whole publish window, 29 Nov to 12 Dec, and its ferry headways differ from the per-mode count (6,306 against 9,094 over the same 14 days; 7,285 over the 11 days in the table above), probably because the by-hour table skips gaps with a timetabled headway of zero (`gold/publish.py`); this is not yet confirmed.
- **Train timetable agreement is measured on 0 to 14 arrivals a day,** as the train feed sends delays and not times (D-059, D-080), so the quality bar is only a warning for trains.
- **At ten times the load, gold is the likely first limit, though this was not tested.** A one-day build peaked at 695 of its 900 MiB cap on the 2 GB host, and a two-day rebuild at 781 MiB (R2-02), and the worker uses one core. More feeds or a bigger city would likely need a bigger host or gold built in parts before any streaming engine (R1-04).
- **The untracked-train rule could hide a whole run pattern that disappears for a day.** It judges a train trip only when another trip of its route between the same two end stops was tracked that day, and until D-097 is deployed it matches stops by platform, so a platform change could also hide a trip. From 30 Nov to 11 Dec it affected only the Bathurst to Lithgow trains. The bus listing-cap rule now applies only between 115 and 125 minutes after the start (D-095), so a long bus that really stops later is judged once that change is deployed (Codex review, 14 Dec).
- **Not done yet:** light rail bunching (no stop arrivals in its feed), the live bunching radar from the latest trip updates (bunching is built nightly), and the four-week volume test (STATUS).
- **The analyst eval questions were tuned against,** so 30 of 30 overstates what a fresh question set would score.

## Next steps

- **Check the 98 bus ghosts that left the feed before their timetabled start** (30 Nov to 10 Dec), the part of the 400 the 13 Dec hand-check did not cover.
- **Decks, poster and demo video** quote this report once Mike marks it Final (docs/15_phase4.md).
- **Decide the long-term host by mid-January 2027** (D-015), before the credits run out (late January to the start of March): upgrade the AWS account to a paid plan (about USD 40 to 57 a month), or move to a cheaper host such as Hetzner (about AUD 7 a month), which fits the budget. Track the credit balance weekly until then.

## Appendix

Figures from `public/*.parquet` in object storage, published 13 Dec 19:55 UTC at f5163d0, read with DuckDB.

```
-- Window totals
select count(*) as days, sum(trips_scheduled), sum(trips_judged),
  sum(trips_ran), sum(trips_missing), sum(trips_vanished),
  sum(trips_cancelled)
from 'public/service_days.parquet'
where service_date between date '2026-11-30' and date '2026-12-10';

-- Ghost trips by mode, and top routes with trips judged
select mode, count(*) from 'public/ghost_trips.parquet'
where service_date between date '2026-11-30' and date '2026-12-10'
group by mode;

with g as (
  select mode, route_short_name, agency_name, count(*) as ghosts
  from 'public/ghost_trips.parquet'
  where service_date between date '2026-11-30' and date '2026-12-10'
  group by all order by ghosts desc limit 10
), h as (
  select mode, route_short_name, agency_name,
    sum(trips_judged) as trips_judged
  from 'public/route_honesty.parquet'
  where service_date between date '2026-11-30' and date '2026-12-10'
  group by all
)
select g.*, h.trips_judged from g left join h using
  (mode, route_short_name, agency_name) order by ghosts desc;

-- Trips judged and bunched share by mode
select mode, sum(trips_judged), sum(headways),
  sum(bunched_share * headways)
    / sum(headways) filter (where bunched_share is not null)
from 'public/route_hour.parquet'
where service_date between date '2026-11-30' and date '2026-12-10'
group by mode;

-- Weekday bus bunching by hour (whole publish window)
select local_hour, bunched / headways
from 'public/bunching_by_hour.parquet'
where mode = 'bus' and day_type = 'weekday' order by local_hour;

-- Bunching events by route
select route_short_name, count(*) from 'public/bunching_events.parquet'
where mode = 'bus'
  and service_date between date '2026-11-30' and date '2026-12-10'
group by all order by 2 desc limit 10;

-- Trip match by mode
select mode, avg(match_share) from 'public/trip_match.parquet'
where service_date between date '2026-11-30' and date '2026-12-10'
group by mode;
```
