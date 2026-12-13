---
id: R4-01
title: Sydney transit lakehouse final report
subtitle: What the live lakehouse built from Transport for NSW's realtime feeds, how each phase gate went, and what eleven clean service days show about ghost trips and bunching.
phase: 4
status: Draft
verdict: Info
date: 2026-12-12
window: collector live from 17 Nov 2026; product figures for service days 30 Nov to 10 Dec 2026 (Sydney), about 29 Nov 13:00 to 10 Dec 17:00 UTC
commit: cd2cf5b (gold build of 11 Dec and the 14:38 extract); 506e29f (gold build of the earlier days)
environment: AWS EC2 t3.small in ap-southeast-2 (Sydney), Docker Compose (D-015, D-016); public extracts published 12 Dec 09:08 UTC and, after the 11 Dec rebuild on D-092, 14:38 UTC, read with DuckDB on Mike's Mac; Python 3.12, DuckDB, dbt-core with dbt-duckdb, and PyIceberg at the versions pinned in pyproject.toml
decisions: D-002, D-023, D-026, D-037, D-038, D-045, D-046, D-057, D-058, D-064, D-083, D-085, D-086, D-087, D-089, D-090, D-092
evidence: R0-02, R1-03, R1-04, R2-02, R3-01, R3-02 and the analyst eval reports in docs/reports/; the public extract in object storage (public/, queries in the Appendix); docs/3_decisions.md; docs/10_incidents.md
---

# Sydney transit lakehouse final report

## Summary

> **Draft, figures to be re-run.** The 13 Dec hand-check found that at least 141 of the 541 ghost trips below are feed habits, not missing runs (I-46). Gold no longer judges them (D-094); the ghost figures will be re-run after the published days are rebuilt.

> The lakehouse works on live data end to end. Over the 11 clean service days from 30 Nov to 10 Dec 2026 it judged **490,998 trips**, found **541 ghost trips (0.11%)** and **27,076 bus bunching events**, and every phase gate passed, some only after fixes, rebuilds and documented exceptions.

- **Capture held above 99% on all 12 feeds for the 7-day Phase 0 gate,** with the lowest feed at 99.84% (section 3.1, R0-02).
- **A replayed day matched the live tables on 672 of 672 table-hours,** and the slowest feed's p95 fetch-to-row time was 26.8 s against a 60 s bar, measured over 1.6 off-peak hours and before commit time (section 3.1, R1-03).
- **Ghost trips are rare and concentrated.** 438 of the 541 left the feed early, and one intercity line (Blue Mountains, 62) and one bus route (410, 45) hold a fifth of them (section 3.3).
- **Bus bunching peaks in the afternoon.** On weekdays 4.9% of bus gaps were bunched at 4 and 5 pm, against 2.8% at 7 am (section 3.4).
- **Three upstream feed faults needed their own rules** (D-081, D-084 and D-085, D-092), or they would have produced false ghosts or wrongly unjudged trips. The last one, an empty metro feed from 11 Dec, is why 11 Dec is left out here (section 3.5, I-45).
- **AWS has cost USD 37.58 to date, all paid by credits,** but December's rate of about USD 57 a month is roughly three times the AUD 30 budget, and the USD 82.42 of credits left last only to about late January 2027, when the free-plan account closes unless upgraded (section 3.7).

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

### Volume

At 506e29f, public extract, service days 30 Nov to 10 Dec.

| Measure | Value |
|---|---:|
| Trips scheduled | 595,660 |
| Trips judged | **490,998** |
| Trips ran | 485,658 |
| Trips cancelled in the feed | 4,799 |
| Ghost trips, missing | 103 |
| Ghost trips, vanished | 438 |
| Bus bunching events | 27,076 |

Trips are judged only when capture covered their whole run and their operator was in the realtime feed that day (D-038, D-048). About 82% of scheduled trips were judged. Weekend days judge a larger share (91 to 93%), as fewer trips run outside realtime coverage.

The realtime feeds matched the timetable well: by mode, the mean daily share of realtime trips found in the timetable was 0.9999 for bus, 0.9997 for train and light rail, 0.9978 for metro and 0.9960 for ferry.

### Ghost trips

At 506e29f, public extract, service days 30 Nov to 10 Dec.

| Mode | Trips judged | Ghost trips | Share |
|---|---:|---:|---:|
| Bus | 444,538 | **466** | 0.10% |
| Trains | 31,591 | 74 | 0.23% |
| Light rail | 3,119 | 1 | 0.03% |
| Metro | 4,280 | 0 | 0.00% |
| Ferries | 7,470 | 0 | 0.00% |
| All modes | 490,998 | 541 | 0.11% |

| Route | Operator | Ghost trips | Trips judged | Share |
|---|---|---:|---:|---:|
| BMT (Blue Mountains line) | NSW Trains | **62** | 780 | 7.9% |
| 410 | Transit Systems | 45 | 1,766 | 2.5% |
| 10T1 | North Sydney Bus Charter | 33 | 454 | 7.3% |
| 350 | Transdev John Holland Buses | 28 | 2,509 | 1.1% |
| 26T1 | Near or Far Bus and Coach | 23 | 326 | 7.1% |

With 11 Dec added after its rebuild on D-092, 12 days give 633 ghost trips of 539,321 judged (0.12%); 22 of that day's 92 are one charter route, 62SC, which had 22 of its 25 trips missing and 3 run, which needs a hand-check before it is read as real. Metro on 11 Dec is judged only until the feed went empty at 18:07 Sydney.

A trip is **missing** when it was never seen in the feed, and **vanished** when it left the feed with more than two stops to go (D-045). The 541 are 93 missing trips with high confidence, 10 missing with low confidence and 438 vanished trips with medium confidence (D-045). Several of the top bus routes are school and charter runs (route codes ending in T1 or F3).

### Bunching

At 506e29f, public extract. The by-hour table holds every day of the publish window, 29 Nov to 11 Dec; the per-mode shares are for 30 Nov to 10 Dec.

| Mode | Headways | Bunched share |
|---|---:|---:|
| Bus | 15,153,956 | **2.91%** |
| Trains | 116,368 | 0.35% |
| Ferries | 7,285 | 0.23% |
| Metro | 45,017 | 0.00% |

```chart
title: Share of weekday bus gaps bunched by hour, 29 Nov to 11 Dec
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

Every poll succeeded in the last two cases, so capture held. The live watch then checked only that polls arrive and are fresh, so it did not alert on either (I-45); an alert for a feed that stays empty in service hours was added on 12 Dec (D-093, PR 102). The short-outage rule fixed trips that would otherwise not have been judged; the frozen-feed and empty-feed rules removed false ghosts, 129 of them on 11 Dec for the empty metro feed.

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

At December's rate the credits left last about 43 days, to about 25 Jan 2027; at November's rate, to about mid-March. A free-plan account closes when its credits run out, and AWS keeps its resources and data for 90 days unless the account is upgraded to a paid plan ([AWS Billing docs](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)), so the collector would stop at that point.

## Findings

- **A small always-on worker is enough for a city's realtime feeds.** It fits in about 900 MB, kept p95 fetch-to-row under 27 s in an off-peak window (to the pre-commit stamp; a weekday peak run is still to come), and replays a day in 47 minutes. Spark built identical tables with lower latency, but needed about six times the memory (R1-04, D-083).
- **Ghost trips are about one in a thousand judged trips,** and four in five of them are trips that left the feed early rather than never appearing (section 3.3).
- **The top ghost line needs a second look before it is quoted.** The Blue Mountains intercity line (62 of 780) is from the same operator whose Central Coast trains caused D-085's stale-listing rule, and routes 2451 and S908 each have one 06:40 trip flagged vanished on every weekday (10 of 10 with 11 Dec), which looks like a feed or timetable quirk rather than real ghosts.
- **Bunching is an afternoon problem.** The weekday bus share rises from 2.8% at 7 am to 4.8 to 4.9% in the 4, 5 and 6 pm hours, then drops to 2.9% at 7 pm, and one route, 333, accounts for 8% of all bus bunching events (section 3.4).
- **The host decision is due sooner than planned.** AWS has cost USD 37.58 so far, all paid by credits, but December's rate (about USD 57 a month) is about three times the AUD 30 budget, and the USD 82.42 left runs out around late January 2027, when the free-plan account would close (section 3.7).
- **Most hard work went into telling a feed fault from a missing bus.** The rules for briefly failing, frozen and empty feeds (D-081, D-084, D-085, D-092) each handled a fault the quality bars alone did not catch: the empty-feed rule removed 129 false metro ghosts, and the short-outage rule kept trips judgeable (section 3.5).

## Limits

- **Never seen is not proof that a trip did not run.** A vehicle can run without realtime tracking; the dashboard says "timetable honesty" for this reason.
- **The figures cover 11 days in late spring and early summer** (10 of them in December), with no public holidays and no school holidays. They are not a seasonal average.
- **About 18% of scheduled trips were not judged,** mostly trips of operators or times without realtime coverage. Ghost shares are over judged trips only.
- **The bunching by-hour table is not cut to the 11 days.** It holds the whole publish window, 29 Nov to 11 Dec, and its ferry headways differ from the per-mode count (5,956 against 8,546 over the same 13 days; 7,285 over the 11 days in the table above), probably because the by-hour table skips gaps with a timetabled headway of zero (`gold/publish.py`); this is not yet confirmed.
- **Train timetable agreement is measured on 0 to 14 arrivals a day,** as the train feed sends delays and not times (D-059, D-080), so the quality bar is only a warning for trains.
- **At ten times the load, gold is the likely first limit, though this was not tested.** A one-day build peaked at 695 of its 900 MiB cap on the 2 GB host, and a two-day rebuild at 781 MiB (R2-02), and the worker uses one core. More feeds or a bigger city would likely need a bigger host or gold built in parts before any streaming engine (R1-04).
- **Not done yet:** light rail bunching (no stop arrivals in its feed), the live bunching radar from the latest trip updates (bunching is built nightly), and the four-week volume test (STATUS).
- **The analyst eval questions were tuned against,** so 30 of 30 overstates what a fresh question set would score.

## Next steps

- **Measure a weekday peak to the committed row** (Monday 7 to 10 am Sydney), as R1-03 asked.
- **Rebuild the published days with D-094 and re-run the ghost figures** (I-46). The 13 Dec hand-check of the Blue Mountains line, 62SC, 2451 and S908 found 79 bus trips cut by the feed's two-hour listing cap and 62 Bathurst to Lithgow trains the feed never tracks; 62SC on 11 Dec is unproven (a charter route, absent from the raw feed).
- **Check the 98 bus ghosts that left the feed before their timetabled start.**
- **Deploy the empty-feed watch alert** (D-093, merged in PR 102) so a feed stuck at zero trips in service hours raises an alert (I-45).
- **Decks, poster and demo video** quote this report once Mike marks it Final (docs/15_phase4.md).
- **Decide the long-term host by mid-January 2027** (D-015), before the credits run out around late January: upgrade the AWS account to a paid plan (about USD 40 to 57 a month), or move to a cheaper host such as Hetzner (about AUD 7 a month), which fits the budget. Track the credit balance weekly until then.

## Appendix

Figures from `public/*.parquet` in object storage, published 12 Dec 09:08 UTC, read with DuckDB.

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
