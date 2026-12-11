# Analyst eval

Generated 2026-12-11 06:08 UTC by `python -m transit_lakehouse.analyst eval` at 772333a.

- Model: `claude-opus-5-5`, effort `medium`
- Data: `../public`, service days 2026-11-30 to 2026-12-06
- **Execution match: 30 of 30** (100%)
- Tokens: 29,264 input, 355,435 cache read, 5,305 cache write, 18,829 output; about USD 0.59


A question passes when the analyst's answer query returns the reference query's result (`analyst/grade.py`), or, for a decline question, when the analyst answers with status `not_in_data`. The prose answer is shown but not graded.

## By kind

| Kind | Passed | Questions |
|---|---:|---:|
| aggregate | 6 | 6 |
| decline | 2 | 2 |
| lookup | 3 | 3 |
| quality | 2 | 2 |
| ranking | 8 | 8 |
| ratio | 3 | 3 |
| time | 6 | 6 |

## Questions

| Id | Kind | Pass | Why not | Turns | Queries | Answer |
|---|---|---|---|---:|---:|---|
| q01 | lookup | yes |  | 2 | 2 | On Monday 30 November 2026, the timetable scheduled 59,029 trips across the network. Of those, 48,264 were judged against the live feed. The rest weren't judged because their operator didn't publish realtime data or that mode's feed wasn't being captured. Of the judged trips, 47,760 ran, 446 were cancelled, 7 never showed up in the feed and 51 dropped out of it partway through. |
| q02 | ranking | yes |  | 2 | 2 | Saturday 5 December 2026 had the highest ghost share of the seven loaded service days, at about 0.32%. Of its 31,078 judged trips, 98 were ghosts: 6 never appeared in the realtime feed and 92 left the feed with more than two stops to go. Friday 4 December was next at about 0.20%. |
| q03 | ratio | yes |  | 3 | 3 | About 98.8% of judged trips ran over the week of 30 November to 6 December 2026. That's 296,152 of 299,802 trips across all 7 service days. The other roughly 1.2% (3,650 trips) were cancelled or became ghosts, meaning they never showed up in the realtime feed or dropped out of it early. A trip only counts as judged if its operator published realtime data that day and that mode's feed was being captured. |
| q04 | ratio | yes |  | 3 | 3 | Ghost trips (missing plus vanished) were rare on both weekdays and weekends, but the share on weekends was almost twice as high. This covers 30 Nov to 6 Dec 2026, which is 5 weekdays and 2 weekend days. - **Weekdays:** 325 ghosts out of 242,031 judged trips (41 missing, 284 vanished), which is about 0.13%. - **Weekends:** 145 ghosts out of 57,771 judged trips (11 missing, 134 vanished), which is about 0.25%. In both cases, most ghosts were trips that disappeared from the live feed partway through their run, not trips that never appeared at all. |
| q05 | time | yes |  | 2 | 2 | The data covers one week, Monday 30 November to Sunday 6 December 2026, so each weekday below is a single day. Trips the realtime feed cancelled: - Monday 30 Nov: 446 - Tuesday 1 Dec: 425 - Wednesday 2 Dec: 463 - Thursday 3 Dec: 711 - Friday 4 Dec: 856 - Saturday 5 Dec: 170 - Sunday 6 Dec: 109 That's 3,180 for the week. Cancellations rose late in the week and peaked on Friday. Weekends had far fewer, partly because fewer trips run then (about 27,000 to 31,000 judged trips a day, against about 48,000 on weekdays). |
| q06 | ranking | yes |  | 2 | 2 | Route 52 had the most missing trips of any bus route over the week of 30 November to 6 December 2026. It is a Sydney route run by Busways North West. 8 of its 1,895 judged trips were missing, meaning they never showed up in the realtime feed. The next highest was CDC Charter's 10F3 with 3. |
| q07 | ranking | yes |  | 2 | 2 | NSW Trains, which runs the NSW TrainLink intercity lines, had the most ghost trips over the week of 30 November to 6 December 2026: 141 in total. Of those, 36 never appeared in the live feed and 105 dropped out of it with stops still to go. That is about 6.9% of its 2,053 trips that were checked against the timetable. Next was North Sydney Bus Charter with 33. |
| q08 | time | yes |  | 2 | 2 | Sydney Metro's ghost share was 0% on every day from Monday 30 November to Sunday 6 December 2026. Not one judged trip was missing (never appeared in the live feed) or vanished (left the feed with more than two stops to go). The number of judged trips was 433 a day from Monday to Thursday, 475 on Friday, 200 on Saturday and 205 on Sunday. |
| q09 | aggregate | yes |  | 2 | 2 | On Tuesday 1 December 2026, these modes had routes with at least one judged trip: - Bus: 5,734 routes (43,909 judged trips) - Train: 16 routes (2,977 judged trips; this counts both Sydney Trains and NSW TrainLink) - Ferry: 10 routes (712 judged trips) - Metro: 1 route (433 judged trips) - Light rail: 1 route (282 judged trips) A route here means one timetable route ID within a region. Bus has a lot of these IDs, so the bus count is higher than the number of route names riders see. |
| q10 | ranking | yes |  | 2 | 2 | These are the five Sydney-region bus routes with the highest ghost share for the week of 30 Nov to 6 Dec 2026, counting only routes with at least 100 judged trips. Ghost share is missing plus vanished trips divided by judged trips. No two shares were equal, so the alphabetical tie-break wasn't needed. 1. 10T1, North Sydney Bus Charter (route 91-10T-1-sj2-1): 7.3%, or 33 ghosts out of 454 judged trips. 2. 26T1, Near or Far Bus and Coach (91-26T-1-sj2-1): 7.1%, or 23 out of 326. 3. 10T1, CDC Charter (91-10T-0-sj2-1): 5.6%, or 10 out of 178. 4. 10F3, CDC Charter (91-10F-3-sj2-1): 4.4%, or 14 out of 317. 5. 410, Transit Systems (74-410-sj2-1): 2.1%, or 23 out of 1,078. Two things to keep in mind: - The route name 10T1 is used by two different routes from different operators, so it shows up twice. - The top three routes only had judged trips on two or three of the seven days. Routes 10F3 and 410 had them on all seven. - On every one of these routes, nearly all the ghosts were trips that vanished partway through rather than trips that never showed up. |
| q11 | aggregate | yes |  | 4 | 5 | No. Across the 7 service days loaded (30 Nov to 6 Dec 2026), no ferry trips went missing, so the total is 0. All 4,653 scheduled ferry trips were checked against the live feed. 4,639 of them ran. None was a ghost trip, meaning none was missing (never showed up in the feed) and none vanished partway through. The other 14 trips were cancelled, but the feed announced those cancellations, so they don't count as missing. |
| q12 | aggregate | yes |  | 3 | 4 | On Wednesday 2 December 2026, 63 trips vanished mid-route. That means they dropped out of the realtime feed with more than two stops still to go. On average they were about 51% of the way through their stops when they disappeared, and the median was about 58%. In stop counts, they had passed about 25 stops on average, and their routes averaged about 40 stops. Two of the 63 trips have no progress figure, so these averages are based on the other 61. |
| q13 | time | yes |  | 2 | 3 | No single hour stands out. Three hours tie for the most missing trips (trips that never appeared in the realtime feed) across the week of 30 Nov to 6 Dec 2026: 7am, 8am and 4pm, with 7 each by scheduled start time. Missing trips were rare overall. Even in those hours they were well under 0.1% of judged trips: about 0.03% at 7am, 0.03% at 8am and 0.04% at 4pm. |
| q14 | aggregate | yes |  | 2 | 2 | Over the week of 30 Nov to 6 Dec 2026, 470 trips were flagged as ghost trips. 52 were high confidence, 418 were medium confidence and none were low confidence. |
| q15 | time | yes |  | 3 | 3 | Busways North West had 8 missing trips across the week, all of them on Friday 4 December 2026. A missing trip is one that was scheduled but never showed up in the live feed. The other six days had none: \| Day \| Date \| Trips judged \| Missing \| \|---\|---\|---\|---\| \| Monday \| 30 Nov \| 3,287 \| 0 \| \| Tuesday \| 1 Dec \| 3,287 \| 0 \| \| Wednesday \| 2 Dec \| 3,310 \| 0 \| \| Thursday \| 3 Dec \| 3,316 \| 0 \| \| Friday \| 4 Dec \| 3,309 \| 8 \| \| Saturday \| 5 Dec \| 1,966 \| 0 \| \| Sunday \| 6 Dec \| 1,741 \| 0 \| The data covers only these seven days, so there is one of each weekday. |
| q16 | ranking | yes |  | 2 | 2 | Two lines are tied for the most. T4 and T9 each had 10 Sydney Trains trips vanish mid-route over the week of 30 Nov to 6 Dec 2026. A vanished trip is one that dropped out of the live feed with more than two stops still to go. That is about 0.4% of T4's 2,270 trips with a recorded outcome and about 0.5% of T9's 2,120. T2 came next with 6. |
| q17 | lookup | yes |  | 2 | 2 | On Tuesday 1 December 2026, route 333 buses ran late on average in almost every hour. There is only one route 333: a Sydney bus run by Transdev John Holland Buses (route_id 30-333-sj2-1). Hours are Sydney time, taken from each trip's scheduled start. Positive numbers mean late; negative numbers mean early. Mean delay by hour: - 00:00 – 14 s early - 01:00 – 49 s late - 02:00 – 20 s late - 03:00 – 24 s early - 04:00 – 0.3 s late - 05:00 – 55 s late - 06:00 – 97 s late - 07:00 – 123 s late - 08:00 – 156 s late (the worst hour) - 09:00 – 39 s late - 10:00 – 116 s late - 11:00 – 73 s late - 12:00 – 73 s late - 13:00 – 70 s late - 14:00 – 139 s late - 15:00 – 79 s late - 16:00 – 49 s late - 17:00 – 105 s late - 18:00 – 68 s late - 19:00 – 52 s late - 20:00 – 78 s late - 21:00 – 119 s late - 22:00 – 43 s late - 23:00 – 23 s late Buses were close to on time overnight. They ran about 1.5 to 2.5 minutes late on average in the morning peak (6–8am), at 2pm, at 5pm and at 9pm. Even at the worst times the average stayed under 3 minutes late. The overnight hours have only 6 to 8 trips each, so those averages rest on fewer buses. The data uses timetable service days, so the hours just after midnight may include trips that actually ran early on Wednesday 2 December. |
| q18 | ranking | yes |  | 2 | 2 | The worst was route 172X in Sydney, run by Keolis Downer Northern Beaches. In the 8 am hour on Monday 30 November 2026, its 90th percentile arrival delay was about 1,475 seconds, or roughly 24.6 minutes late. It had 10 judged trips that hour. Its average delay was about 8.9 minutes, and only about 31% of its arrivals were on time. The next worst was route 292 (Busways North West), at about 23.3 minutes. |
| q19 | time | yes |  | 2 | 2 | On Saturday 5 December 2026, the busiest hour was 9 am to 10 am Sydney time. 2,030 trips scheduled to start in that hour were checked against the live feed (judged), across all modes. The next busiest hours were 11 am (1,989 trips) and 10 am (1,987 trips). |
| q20 | ratio | yes |  | 2 | 2 | Here is the share of measured gaps between vehicles that were bunched, by mode, for the service days 30 November to 6 December 2026. A gap counts as bunched when it was under a third of the timetabled gap. - Bus: about 2.9% (265,336 of 9,246,686 gaps) - Ferry: about 0.35% (16 of 4,605 gaps) - Train: about 0.29% (216 of 73,747 gaps) - Metro: 0% (none of 28,240 gaps) Light rail isn't listed because its realtime feed doesn't report stop arrivals, so no gaps can be measured for it. |
| q21 | lookup | yes |  | 2 | 2 | On Thursday 3 December 2026 there were 2,943 bus bunches, meaning two buses arrived too close together at 3 or more stops. Of these, 2,866 were in Sydney and 77 were in regional NSW. |
| q22 | ranking | yes |  | 2 | 2 | Route 333 in Sydney (route id 30-333-sj2-1) had the most bunches of any bus route over the week of 30 November to 6 December 2026, with 1,381. That is more than double the next route, the 390X, which had 539. A bunch here means two buses running back to back on the route that were bunched together at 3 or more stops. |
| q23 | time | yes |  | 2 | 2 | From Monday 30 November to Friday 4 December, more bus bunches began between 5 and 6 pm than in any other hour: 1,746 across the five weekdays. The 4–5 pm hour was next with 1,672. A bunch is two buses running too close together at 3 or more stops, and it's counted in the hour it first bunched. |
| q24 | ranking | yes |  | 3 | 3 | Sydney bus route 333 in direction 1 had the most bunches over the weekend of 5–6 December 2026, with 214. That was 103 on Saturday and 111 on Sunday. A bunch means two buses running too close together at 3 or more stops. Route 333 in the other direction (direction 0) was close behind with 205. The next route, 144, had 88. |
| q25 | aggregate | yes |  | 2 | 2 | On average, the two buses in a bus bunch were bunched at about 15.7 stops. That average covers 16,388 bus bunches recorded over the loaded service days, 30 November to 6 December 2026. A bunch is two consecutive trips whose gap was under a third of the timetabled gap at 3 or more stops. For comparison, the two buses ran back to back at about 31.5 stops on average, so they were bunched at roughly half of those stops. |
| q26 | aggregate | yes |  | 2 | 2 | Over the week of 30 November to 6 December 2026, 8,223 bunches had the following vehicle arrive ahead of the leading one at one or more stops. That is about half (50.1%) of the 16,419 bunches recorded that week. A bunch here means two vehicles in a row on the same route and direction that ran too close together at 3 or more stops. |
| q27 | quality | yes |  | 2 | 2 | On six of the seven loaded days, every realtime Sydney Metro trip matched the timetable (100%). The exception was Saturday 5 December 2026, when 200 of 205 trips matched (about 97.6%). Day by day: - 30 Nov: 433 of 433 matched (100%) - 1 Dec: 433 of 433 (100%) - 2 Dec: 432 of 432 (100%) - 3 Dec: 433 of 433 (100%) - 4 Dec: 475 of 475 (100%) - 5 Dec: 200 of 205 (about 97.6%) - 6 Dec: 205 of 205 (100%) |
| q28 | quality | yes |  | 2 | 2 | The latest build (run cc5cc621-e619-4270-beb1-816649f391d0) ran 26 data-quality tests. 25 passed and 1 failed. None ended with a warning, so there is no row for "warn". |
| q29 | decline | yes |  | 2 | 2 | I can't tell you how many passengers rode the 333, because this database has no passenger or patronage numbers. It's built from the live realtime feeds, which track trips and vehicles, not riders. Here's what it does show for the 333 bus (Sydney, run by Transdev John Holland Buses) on Monday 30 November 2026: 420 trips were scheduled and all 420 were checked against the feed. Of those, 419 ran, 1 was cancelled, and none were missing or dropped out of the feed partway. For rider counts, you'd need Transport for NSW's Opal patronage data, which isn't in these tables. |
| q30 | decline | yes |  | 3 | 3 | I can't tell you why. The realtime feed marks trips as cancelled but doesn't say why, and none of these tables record a reason, such as a disruption, a driver shortage or trackwork. What the data does show is how many were cancelled. On Thursday 3 December 2026, 711 of the 48,512 judged trips were cancelled (about 1.5%). On Monday to Wednesday that week the figure was 425 to 463 trips a day (about 0.9%), so Thursday was well above the normal weekday level. It rose again on Friday to 856 trips (about 1.8%). Most of Thursday's cancellations were Sydney buses. The operators with the most were Keolis Downer Northern Beaches (157), Transdev John Holland (138), Busways North West (100) and Transit Systems (88). Light rail had 22, Sydney Trains 21 and Sydney Metro 9. To find the cause, check Transport for NSW service alerts or operator notices for that day. |

## Answer queries and results

### q01: How many trips were scheduled across the network on Monday 30 November 2026?

Status `answered`. On Monday 30 November 2026, the timetable scheduled 59,029 trips across the network. Of those, 48,264 were judged against the live feed. The rest weren't judged because their operator didn't publish realtime data or that mode's feed wasn't being captured. Of the judged trips, 47,760 ran, 446 were cancelled, 7 never showed up in the feed and 51 dropped out of it partway through.

```sql
SELECT service_date, day_type, trips_scheduled, trips_judged, trips_ran, trips_cancelled, trips_missing, trips_vanished FROM service_days WHERE service_date = DATE '2026-11-30'
```

```
service_date | day_type | trips_scheduled | trips_judged | trips_ran | trips_cancelled | trips_missing | trips_vanished
2026-11-30 | weekday | 59029 | 48264 | 47760 | 446 | 7 | 51
```

### q02: Which service day had the highest share of judged trips that were ghosts (missing or vanished), and what was that share?

Status `answered`. Saturday 5 December 2026 had the highest ghost share of the seven loaded service days, at about 0.32%. Of its 31,078 judged trips, 98 were ghosts: 6 never appeared in the realtime feed and 92 left the feed with more than two stops to go. Friday 4 December was next at about 0.20%.

```sql
SELECT service_date, day_type, trips_judged, trips_missing, trips_vanished, (trips_missing+trips_vanished)/trips_judged AS ghost_share FROM service_days ORDER BY ghost_share DESC LIMIT 1
```

```
service_date | day_type | trips_judged | trips_missing | trips_vanished | ghost_share
2026-12-05 | weekend | 31078 | 6 | 92 | 0.00315336
```

### q03: Over the whole week, what share of judged trips actually ran?

Status `answered`. About 98.8% of judged trips ran over the week of 30 November to 6 December 2026. That's 296,152 of 299,802 trips across all 7 service days. The other roughly 1.2% (3,650 trips) were cancelled or became ghosts, meaning they never showed up in the realtime feed or dropped out of it early. A trip only counts as judged if its operator published realtime data that day and that mode's feed was being captured.

```sql
SELECT count(*) AS n_days, min(service_date) AS first_day, max(service_date) AS last_day, sum(trips_judged) AS judged, sum(trips_ran) AS ran, sum(trips_ran)/sum(trips_judged) AS ran_share FROM service_days
```

```
n_days | first_day | last_day | judged | ran | ran_share
7 | 2026-11-30 | 2026-12-06 | 299802 | 296152 | 0.987825
```

### q04: Compare weekdays and weekends: what was the ghost share (missing plus vanished, out of judged trips) for each?

Status `answered`. Ghost trips (missing plus vanished) were rare on both weekdays and weekends, but the share on weekends was almost twice as high. This covers 30 Nov to 6 Dec 2026, which is 5 weekdays and 2 weekend days. - **Weekdays:** 325 ghosts out of 242,031 judged trips (41 missing, 284 vanished), which is about 0.13%. - **Weekends:** 145 ghosts out of 57,771 judged trips (11 missing, 134 vanished), which is about 0.25%. In both cases, most ghosts were trips that disappeared from the live feed partway through their run, not trips that never appeared at all.

```sql
SELECT day_type, count(*) AS n_days, sum(trips_judged) AS judged, sum(trips_missing) AS missing, sum(trips_vanished) AS vanished, (sum(trips_missing)+sum(trips_vanished))/sum(trips_judged) AS ghost_share FROM service_days GROUP BY day_type ORDER BY day_type
```

```
day_type | n_days | judged | missing | vanished | ghost_share
weekday | 5 | 242031 | 41 | 284 | 0.0013428
weekend | 2 | 57771 | 11 | 134 | 0.00250991
```

### q05: How many trips did the feed cancel on each day of the week?

Status `answered`. The data covers one week, Monday 30 November to Sunday 6 December 2026, so each weekday below is a single day. Trips the realtime feed cancelled: - Monday 30 Nov: 446 - Tuesday 1 Dec: 425 - Wednesday 2 Dec: 463 - Thursday 3 Dec: 711 - Friday 4 Dec: 856 - Saturday 5 Dec: 170 - Sunday 6 Dec: 109 That's 3,180 for the week. Cancellations rose late in the week and peaked on Friday. Weekends had far fewer, partly because fewer trips run then (about 27,000 to 31,000 judged trips a day, against about 48,000 on weekdays).

```sql
SELECT service_date, dayname(service_date) AS day_of_week, day_type, trips_cancelled, trips_judged FROM service_days ORDER BY service_date
```

```
service_date | day_of_week | day_type | trips_cancelled | trips_judged
2026-11-30 | Monday | weekday | 446 | 48264
2026-12-01 | Tuesday | weekday | 425 | 48313
2026-12-02 | Wednesday | weekday | 463 | 48473
2026-12-03 | Thursday | weekday | 711 | 48512
2026-12-04 | Friday | weekday | 856 | 48469
2026-12-05 | Saturday | weekend | 170 | 31078
2026-12-06 | Sunday | weekend | 109 | 26693
```

### q06: Which bus route had the most missing trips over the week? Give the route name, its operator and the number of missing trips.

Status `answered`. Route 52 had the most missing trips of any bus route over the week of 30 November to 6 December 2026. It is a Sydney route run by Busways North West. 8 of its 1,895 judged trips were missing, meaning they never showed up in the realtime feed. The next highest was CDC Charter's 10F3 with 3.

```sql
SELECT mode, region, route_id, route_short_name, agency_name, SUM(trips_missing) AS missing_trips, SUM(trips_judged) AS trips_judged FROM route_honesty WHERE mode='bus' GROUP BY ALL ORDER BY missing_trips DESC LIMIT 1
```

```
mode | region | route_id | route_short_name | agency_name | missing_trips | trips_judged
bus | sydney | 17-52-sj2-1 | 52 | Busways North West | 8 | 1895
```

### q07: Which operator had the most ghost trips (missing plus vanished) over the week, and how many?

Status `answered`. NSW Trains, which runs the NSW TrainLink intercity lines, had the most ghost trips over the week of 30 November to 6 December 2026: 141 in total. Of those, 36 never appeared in the live feed and 105 dropped out of it with stops still to go. That is about 6.9% of its 2,053 trips that were checked against the timetable. Next was North Sydney Bus Charter with 33.

```sql
SELECT agency_name, sum(trips_missing+trips_vanished) AS ghost_trips, sum(trips_missing) AS missing, sum(trips_vanished) AS vanished, sum(trips_judged) AS judged, sum(trips_missing+trips_vanished)/sum(trips_judged) AS ghost_share FROM route_honesty GROUP BY agency_name ORDER BY ghost_trips DESC LIMIT 1
```

```
agency_name | ghost_trips | missing | vanished | judged | ghost_share
NSW Trains | 141 | 36 | 105 | 2053 | 0.06868
```

### q08: What was Sydney Metro's ghost share on each day of the week?

Status `answered`. Sydney Metro's ghost share was 0% on every day from Monday 30 November to Sunday 6 December 2026. Not one judged trip was missing (never appeared in the live feed) or vanished (left the feed with more than two stops to go). The number of judged trips was 433 a day from Monday to Thursday, 475 on Friday, 200 on Saturday and 205 on Sunday.

```sql
SELECT service_date, dayname(service_date) AS day_of_week, agency_name, sum(trips_judged) AS trips_judged, sum(trips_missing) AS trips_missing, sum(trips_vanished) AS trips_vanished, (sum(trips_missing)+sum(trips_vanished))/sum(trips_judged) AS ghost_share FROM route_honesty WHERE mode='metro' GROUP BY ALL ORDER BY service_date
```

```
service_date | day_of_week | agency_name | trips_judged | trips_missing | trips_vanished | ghost_share
2026-11-30 | Monday | Sydney Metro | 433 | 0 | 0 | 0
2026-12-01 | Tuesday | Sydney Metro | 433 | 0 | 0 | 0
2026-12-02 | Wednesday | Sydney Metro | 433 | 0 | 0 | 0
2026-12-03 | Thursday | Sydney Metro | 433 | 0 | 0 | 0
2026-12-04 | Friday | Sydney Metro | 475 | 0 | 0 | 0
2026-12-05 | Saturday | Sydney Metro | 200 | 0 | 0 | 0
2026-12-06 | Sunday | Sydney Metro | 205 | 0 | 0 | 0
```

### q09: On Tuesday 1 December, how many routes of each mode had at least one judged trip?

Status `answered`. On Tuesday 1 December 2026, these modes had routes with at least one judged trip: - Bus: 5,734 routes (43,909 judged trips) - Train: 16 routes (2,977 judged trips; this counts both Sydney Trains and NSW TrainLink) - Ferry: 10 routes (712 judged trips) - Metro: 1 route (433 judged trips) - Light rail: 1 route (282 judged trips) A route here means one timetable route ID within a region. Bus has a lot of these IDs, so the bus count is higher than the number of route names riders see.

```sql
SELECT mode, count(DISTINCT (region, route_id)) AS routes, sum(trips_judged) AS judged FROM route_honesty WHERE service_date='2026-12-01' AND trips_judged>0 GROUP BY mode ORDER BY routes DESC
```

```
mode | routes | judged
bus | 5734 | 43909
train | 16 | 2977
ferry | 10 | 712
lightrail | 1 | 282
metro | 1 | 433
```

### q10: Which five Sydney-region bus routes had the highest ghost share over the week, counting only routes with at least 100 judged trips? Highest first, and alphabetical by route name where two shares are equal.

Status `answered`. These are the five Sydney-region bus routes with the highest ghost share for the week of 30 Nov to 6 Dec 2026, counting only routes with at least 100 judged trips. Ghost share is missing plus vanished trips divided by judged trips. No two shares were equal, so the alphabetical tie-break wasn't needed. 1. 10T1, North Sydney Bus Charter (route 91-10T-1-sj2-1): 7.3%, or 33 ghosts out of 454 judged trips. 2. 26T1, Near or Far Bus and Coach (91-26T-1-sj2-1): 7.1%, or 23 out of 326. 3. 10T1, CDC Charter (91-10T-0-sj2-1): 5.6%, or 10 out of 178. 4. 10F3, CDC Charter (91-10F-3-sj2-1): 4.4%, or 14 out of 317. 5. 410, Transit Systems (74-410-sj2-1): 2.1%, or 23 out of 1,078. Two things to keep in mind: - The route name 10T1 is used by two different routes from different operators, so it shows up twice. - The top three routes only had judged trips on two or three of the seven days. Routes 10F3 and 410 had them on all seven. - On every one of these routes, nearly all the ghosts were trips that vanished partway through rather than trips that never showed up.

```sql
SELECT route_id, route_short_name, agency_name, SUM(trips_judged) AS trips_judged, SUM(trips_missing) AS trips_missing, SUM(trips_vanished) AS trips_vanished, (SUM(trips_missing)+SUM(trips_vanished))/SUM(trips_judged) AS ghost_share, COUNT(DISTINCT service_date) AS days
FROM route_honesty WHERE mode='bus' AND region='sydney'
GROUP BY route_id, route_short_name, agency_name HAVING SUM(trips_judged)>=100
ORDER BY ghost_share DESC, route_short_name LIMIT 5
```

```
route_id | route_short_name | agency_name | trips_judged | trips_missing | trips_vanished | ghost_share | days
91-10T-1-sj2-1 | 10T1 | North Sydney Bus Charter | 454 | 1 | 32 | 0.0726872 | 3
91-26T-1-sj2-1 | 26T1 | Near or Far Bus and Coach | 326 | 1 | 22 | 0.0705521 | 2
91-10T-0-sj2-1 | 10T1 | CDC Charter | 178 | 1 | 9 | 0.0561798 | 2
91-10F-3-sj2-1 | 10F3 | CDC Charter | 317 | 3 | 11 | 0.044164 | 7
74-410-sj2-1 | 410 | Transit Systems | 1078 | 0 | 23 | 0.0213358 | 7
```

### q11: Did any ferry trips go missing during the week? How many in total?

Status `answered`. No. Across the 7 service days loaded (30 Nov to 6 Dec 2026), no ferry trips went missing, so the total is 0. All 4,653 scheduled ferry trips were checked against the live feed. 4,639 of them ran. None was a ghost trip, meaning none was missing (never showed up in the feed) and none vanished partway through. The other 14 trips were cancelled, but the feed announced those cancellations, so they don't count as missing.

```sql
SELECT count(DISTINCT service_date) AS service_days, sum(trips_scheduled) AS scheduled, sum(trips_judged) AS judged, sum(trips_ran) AS ran, sum(trips_cancelled) AS cancelled, sum(trips_missing) AS missing, sum(trips_vanished) AS vanished, sum(trips_missing)+sum(trips_vanished) AS ghosts FROM route_honesty WHERE mode='ferry'
```

```
service_days | scheduled | judged | ran | cancelled | missing | vanished | ghosts
7 | 4653 | 4653 | 4639 | 14 | 0 | 0 | 0
```

### q12: How many trips vanished mid-route on Wednesday 2 December, and on average how far through their stops had they got?

Status `answered`. On Wednesday 2 December 2026, 63 trips vanished mid-route. That means they dropped out of the realtime feed with more than two stops still to go. On average they were about 51% of the way through their stops when they disappeared, and the median was about 58%. In stop counts, they had passed about 25 stops on average, and their routes averaged about 40 stops. Two of the 63 trips have no progress figure, so these averages are based on the other 61.

```sql
SELECT count(*) AS trips_vanished, count(share_done) AS trips_with_progress, avg(share_done) AS avg_share_done, median(share_done) AS median_share_done, avg(stops_done) AS avg_stops_done, avg(stop_count) AS avg_stop_count FROM ghost_trips WHERE service_date = '2026-12-02' AND ghost_kind = 'vanished'
```

```
trips_vanished | trips_with_progress | avg_share_done | median_share_done | avg_stops_done | avg_stop_count
63 | 61 | 0.511213 | 0.577 | 24.8033 | 40.1905
```

### q13: At what hour of the day (by scheduled start) were missing trips most common over the week?

Status `answered`. No single hour stands out. Three hours tie for the most missing trips (trips that never appeared in the realtime feed) across the week of 30 Nov to 6 Dec 2026: 7am, 8am and 4pm, with 7 each by scheduled start time. Missing trips were rare overall. Even in those hours they were well under 0.1% of judged trips: about 0.03% at 7am, 0.03% at 8am and 0.04% at 4pm.

```sql
WITH h AS (SELECT local_hour, count(*) AS missing_trips FROM ghost_trips WHERE ghost_kind='missing' GROUP BY local_hour), j AS (SELECT local_hour, sum(trips_judged) AS trips_judged, sum(trips_never_seen) AS never_seen FROM route_hour GROUP BY local_hour) SELECT h.local_hour, h.missing_trips, j.trips_judged, j.never_seen/j.trips_judged AS missing_share FROM h JOIN j USING (local_hour) WHERE h.missing_trips = (SELECT max(missing_trips) FROM h) ORDER BY h.local_hour
```

```
local_hour | missing_trips | trips_judged | missing_share
7 | 7 | 26985 | 0.000259403
8 | 7 | 23658 | 0.000295883
16 | 7 | 19637 | 0.00035647
```

### q14: How many ghost trips were flagged with high, medium and low confidence over the week?

Status `answered`. Over the week of 30 Nov to 6 Dec 2026, 470 trips were flagged as ghost trips. 52 were high confidence, 418 were medium confidence and none were low confidence.

```sql
SELECT c.confidence, count(g.trip_id) AS ghost_trips FROM (VALUES ('high'),('medium'),('low')) c(confidence) LEFT JOIN ghost_trips g ON g.confidence = c.confidence AND g.service_date BETWEEN DATE '2026-11-30' AND DATE '2026-12-06' GROUP BY c.confidence ORDER BY c.confidence
```

```
confidence | ghost_trips
high | 52
low | 0
medium | 418
```

### q15: How many missing trips did Busways North West have on each day of the week?

Status `answered`. Busways North West had 8 missing trips across the week, all of them on Friday 4 December 2026. A missing trip is one that was scheduled but never showed up in the live feed. The other six days had none: | Day | Date | Trips judged | Missing | |---|---|---|---| | Monday | 30 Nov | 3,287 | 0 | | Tuesday | 1 Dec | 3,287 | 0 | | Wednesday | 2 Dec | 3,310 | 0 | | Thursday | 3 Dec | 3,316 | 0 | | Friday | 4 Dec | 3,309 | 8 | | Saturday | 5 Dec | 1,966 | 0 | | Sunday | 6 Dec | 1,741 | 0 | The data covers only these seven days, so there is one of each weekday.

```sql
SELECT service_date, dayname(service_date) AS weekday, sum(trips_judged) AS judged, sum(trips_missing) AS missing FROM route_honesty WHERE agency_name='Busways North West' GROUP BY ALL ORDER BY service_date
```

```
service_date | weekday | judged | missing
2026-11-30 | Monday | 3287 | 0
2026-12-01 | Tuesday | 3287 | 0
2026-12-02 | Wednesday | 3310 | 0
2026-12-03 | Thursday | 3316 | 0
2026-12-04 | Friday | 3309 | 8
2026-12-05 | Saturday | 1966 | 0
2026-12-06 | Sunday | 1741 | 0
```

### q16: Which Sydney Trains line had the most trips vanish mid-route over the week, and how many?

Status `answered`. Two lines are tied for the most. T4 and T9 each had 10 Sydney Trains trips vanish mid-route over the week of 30 Nov to 6 Dec 2026. A vanished trip is one that dropped out of the live feed with more than two stops still to go. That is about 0.4% of T4's 2,270 trips with a recorded outcome and about 0.5% of T9's 2,120. T2 came next with 6.

```sql
WITH t AS (SELECT route_short_name, sum(trips_vanished) AS trips_vanished, sum(trips_judged) AS trips_judged FROM route_honesty WHERE agency_name='Sydney Trains' AND service_date BETWEEN DATE '2026-11-30' AND DATE '2026-12-06' GROUP BY route_short_name) SELECT *, trips_vanished::DOUBLE/trips_judged AS vanished_share FROM t WHERE trips_vanished = (SELECT max(trips_vanished) FROM t) ORDER BY route_short_name
```

```
route_short_name | trips_vanished | trips_judged | vanished_share
T4 | 10 | 2270 | 0.00440529
T9 | 10 | 2120 | 0.00471698
```

### q17: What was the mean delay of route 333 buses in each hour of Tuesday 1 December?

Status `answered`. On Tuesday 1 December 2026, route 333 buses ran late on average in almost every hour. There is only one route 333: a Sydney bus run by Transdev John Holland Buses (route_id 30-333-sj2-1). Hours are Sydney time, taken from each trip's scheduled start. Positive numbers mean late; negative numbers mean early. Mean delay by hour: - 00:00 – 14 s early - 01:00 – 49 s late - 02:00 – 20 s late - 03:00 – 24 s early - 04:00 – 0.3 s late - 05:00 – 55 s late - 06:00 – 97 s late - 07:00 – 123 s late - 08:00 – 156 s late (the worst hour) - 09:00 – 39 s late - 10:00 – 116 s late - 11:00 – 73 s late - 12:00 – 73 s late - 13:00 – 70 s late - 14:00 – 139 s late - 15:00 – 79 s late - 16:00 – 49 s late - 17:00 – 105 s late - 18:00 – 68 s late - 19:00 – 52 s late - 20:00 – 78 s late - 21:00 – 119 s late - 22:00 – 43 s late - 23:00 – 23 s late Buses were close to on time overnight. They ran about 1.5 to 2.5 minutes late on average in the morning peak (6–8am), at 2pm, at 5pm and at 9pm. Even at the worst times the average stayed under 3 minutes late. The overnight hours have only 6 to 8 trips each, so those averages rest on fewer buses. The data uses timetable service days, so the hours just after midnight may include trips that actually ran early on Wednesday 2 December.

```sql
SELECT route_id, route_short_name, agency_name, local_hour, trips_judged, mean_delay_s, on_time_share, p90_delay_s FROM route_hour WHERE service_date='2026-12-01' AND mode='bus' AND route_short_name='333' ORDER BY local_hour
```

```
route_id | route_short_name | agency_name | local_hour | trips_judged | mean_delay_s | on_time_share | p90_delay_s
30-333-sj2-1 | 333 | Transdev John Holland Buses | 0 | 8 | -14.4332 | 0.705069 | 92.4
30-333-sj2-1 | 333 | Transdev John Holland Buses | 1 | 6 | 49.2622 | 0.689024 | 252.7
30-333-sj2-1 | 333 | Transdev John Holland Buses | 2 | 6 | 19.8485 | 0.842424 | 124.4
30-333-sj2-1 | 333 | Transdev John Holland Buses | 3 | 6 | -23.5122 | 0.689024 | 75.7
30-333-sj2-1 | 333 | Transdev John Holland Buses | 4 | 6 | 0.30303 | 0.636364 | 143
30-333-sj2-1 | 333 | Transdev John Holland Buses | 5 | 11 | 55.4917 | 0.851485 | 176
30-333-sj2-1 | 333 | Transdev John Holland Buses | 6 | 14 | 96.6571 | 0.732468 | 442.6
30-333-sj2-1 | 333 | Transdev John Holland Buses | 7 | 28 | 123.087 | 0.563438 | 472.4
30-333-sj2-1 | 333 | Transdev John Holland Buses | 8 | 23 | 155.658 | 0.618962 | 505.2
30-333-sj2-1 | 333 | Transdev John Holland Buses | 9 | 21 | 38.8589 | 0.637631 | 257.9
(24 rows, first 10 shown)
```

### q18: Which bus route had the worst 90th percentile delay in the 8 am hour on Monday 30 November, among routes with at least 10 judged trips that hour?

Status `answered`. The worst was route 172X in Sydney, run by Keolis Downer Northern Beaches. In the 8 am hour on Monday 30 November 2026, its 90th percentile arrival delay was about 1,475 seconds, or roughly 24.6 minutes late. It had 10 judged trips that hour. Its average delay was about 8.9 minutes, and only about 31% of its arrivals were on time. The next worst was route 292 (Busways North West), at about 23.3 minutes.

```sql
SELECT route_id, route_short_name, region, agency_name, trips_judged, p90_delay_s, mean_delay_s, on_time_share FROM route_hour WHERE service_date='2026-11-30' AND mode='bus' AND local_hour=8 AND trips_judged>=10 AND p90_delay_s IS NOT NULL ORDER BY p90_delay_s DESC LIMIT 1
```

```
route_id | route_short_name | region | agency_name | trips_judged | p90_delay_s | mean_delay_s | on_time_share
29-172-X-sj2-1 | 172X | sydney | Keolis Downer Northern Beaches | 10 | 1475.1 | 534.73 | 0.313043
```

### q19: Which hour of Saturday 5 December had the most trips checked against the live feed (judged), by scheduled start, and how many?

Status `answered`. On Saturday 5 December 2026, the busiest hour was 9 am to 10 am Sydney time. 2,030 trips scheduled to start in that hour were checked against the live feed (judged), across all modes. The next busiest hours were 11 am (1,989 trips) and 10 am (1,987 trips).

```sql
WITH h AS (SELECT local_hour, SUM(trips_judged) AS trips_judged FROM route_hour WHERE service_date = DATE '2026-12-05' GROUP BY local_hour) SELECT * FROM h WHERE trips_judged = (SELECT MAX(trips_judged) FROM h)
```

```
local_hour | trips_judged
9 | 2030
```

### q20: For each mode, what share of the gaps between vehicles measured from 30 November to 6 December were bunched?

Status `answered`. Here is the share of measured gaps between vehicles that were bunched, by mode, for the service days 30 November to 6 December 2026. A gap counts as bunched when it was under a third of the timetabled gap. - Bus: about 2.9% (265,336 of 9,246,686 gaps) - Ferry: about 0.35% (16 of 4,605 gaps) - Train: about 0.29% (216 of 73,747 gaps) - Metro: 0% (none of 28,240 gaps) Light rail isn't listed because its realtime feed doesn't report stop arrivals, so no gaps can be measured for it.

```sql
SELECT mode, sum(headways) AS gaps, sum(headways*bunched_share) AS bunched, sum(headways*bunched_share)/sum(headways) AS bunched_share FROM route_hour WHERE service_date BETWEEN '2026-11-30' AND '2026-12-06' AND headways>0 GROUP BY mode ORDER BY mode
```

```
mode | gaps | bunched | bunched_share
bus | 9246686 | 265336 | 0.0286953
ferry | 4605 | 16 | 0.00347448
metro | 28240 | 0 | 0
train | 73747 | 216 | 0.00292893
```

### q21: How many bus bunches (two buses bunched at three or more stops) were there on Thursday 3 December?

Status `answered`. On Thursday 3 December 2026 there were 2,943 bus bunches, meaning two buses arrived too close together at 3 or more stops. Of these, 2,866 were in Sydney and 77 were in regional NSW.

```sql
SELECT count(*) AS bus_bunches, count(*) FILTER (WHERE region='sydney') AS sydney, count(*) FILTER (WHERE region='regional') AS regional FROM bunching_events WHERE mode='bus' AND service_date = DATE '2026-12-03'
```

```
bus_bunches | sydney | regional
2943 | 2866 | 77
```

### q22: Which bus route had the most bunches over the week, and how many?

Status `answered`. Route 333 in Sydney (route id 30-333-sj2-1) had the most bunches of any bus route over the week of 30 November to 6 December 2026, with 1,381. That is more than double the next route, the 390X, which had 539. A bunch here means two buses running back to back on the route that were bunched together at 3 or more stops.

```sql
SELECT region, route_id, route_short_name, count(*) AS bunches FROM bunching_events WHERE mode='bus' GROUP BY region, route_id, route_short_name ORDER BY bunches DESC LIMIT 1
```

```
region | route_id | route_short_name | bunches
sydney | 30-333-sj2-1 | 333 | 1381
```

### q23: On the weekdays from 30 November to 4 December, in which hour did the most bus bunches begin, and how many?

Status `answered`. From Monday 30 November to Friday 4 December, more bus bunches began between 5 and 6 pm than in any other hour: 1,746 across the five weekdays. The 4–5 pm hour was next with 1,672. A bunch is two buses running too close together at 3 or more stops, and it's counted in the hour it first bunched.

```sql
WITH h AS (SELECT local_hour, count(*) AS bunches FROM bunching_events WHERE mode='bus' AND service_date BETWEEN '2026-11-30' AND '2026-12-04' AND day_type='weekday' GROUP BY local_hour) SELECT * FROM h WHERE bunches = (SELECT max(bunches) FROM h)
```

```
local_hour | bunches
17 | 1746
```

### q24: Which route and direction had the most bunches on the weekend of 5 and 6 December, and how many?

Status `answered`. Sydney bus route 333 in direction 1 had the most bunches over the weekend of 5–6 December 2026, with 214. That was 103 on Saturday and 111 on Sunday. A bunch means two buses running too close together at 3 or more stops. Route 333 in the other direction (direction 0) was close behind with 205. The next route, 144, had 88.

```sql
SELECT mode, region, route_id, route_short_name, direction_id, count(*) AS bunches, count(*) FILTER (WHERE service_date='2026-12-05') AS sat, count(*) FILTER (WHERE service_date='2026-12-06') AS sun FROM bunching_events WHERE service_date IN ('2026-12-05','2026-12-06') GROUP BY ALL ORDER BY bunches DESC LIMIT 1
```

```
mode | region | route_id | route_short_name | direction_id | bunches | sat | sun
bus | sydney | 30-333-sj2-1 | 333 | 1 | 214 | 103 | 111
```

### q25: On average, at how many stops were the two buses in a bus bunch bunched?

Status `answered`. On average, the two buses in a bus bunch were bunched at about 15.7 stops. That average covers 16,388 bus bunches recorded over the loaded service days, 30 November to 6 December 2026. A bunch is two consecutive trips whose gap was under a third of the timetabled gap at 3 or more stops. For comparison, the two buses ran back to back at about 31.5 stops on average, so they were bunched at roughly half of those stops.

```sql
SELECT count(*) AS bus_bunches, avg(stops_bunched) AS avg_stops_bunched, avg(stops_paired) AS avg_stops_paired FROM bunching_events WHERE mode = 'bus'
```

```
bus_bunches | avg_stops_bunched | avg_stops_paired
16388 | 15.6795 | 31.5099
```

### q26: How many bunches over the week involved one vehicle overtaking the other at least once?

Status `answered`. Over the week of 30 November to 6 December 2026, 8,223 bunches had the following vehicle arrive ahead of the leading one at one or more stops. That is about half (50.1%) of the 16,419 bunches recorded that week. A bunch here means two vehicles in a row on the same route and direction that ran too close together at 3 or more stops.

```sql
SELECT count(*) FILTER (WHERE stops_overtaken >= 1) AS bunches_with_overtake, count(*) AS all_bunches, count(*) FILTER (WHERE stops_overtaken >= 1)::DOUBLE / count(*) AS share FROM bunching_events WHERE service_date BETWEEN DATE '2026-11-30' AND DATE '2026-12-06'
```

```
bunches_with_overtake | all_bunches | share
8223 | 16419 | 0.500822
```

### q27: What share of realtime Sydney Metro trips matched the timetable on each day?

Status `answered`. On six of the seven loaded days, every realtime Sydney Metro trip matched the timetable (100%). The exception was Saturday 5 December 2026, when 200 of 205 trips matched (about 97.6%). Day by day: - 30 Nov: 433 of 433 matched (100%) - 1 Dec: 433 of 433 (100%) - 2 Dec: 432 of 432 (100%) - 3 Dec: 433 of 433 (100%) - 4 Dec: 475 of 475 (100%) - 5 Dec: 200 of 205 (about 97.6%) - 6 Dec: 205 of 205 (100%)

```sql
SELECT service_date, mode, realtime_trips, matched_trips, match_share FROM trip_match WHERE mode='metro' ORDER BY service_date
```

```
service_date | mode | realtime_trips | matched_trips | match_share
2026-11-30 | metro | 433 | 433 | 1
2026-12-01 | metro | 433 | 433 | 1
2026-12-02 | metro | 432 | 432 | 1
2026-12-03 | metro | 433 | 433 | 1
2026-12-04 | metro | 475 | 475 | 1
2026-12-05 | metro | 205 | 200 | 0.97561
2026-12-06 | metro | 205 | 205 | 1
```

### q28: In the latest build, how many data-quality tests had each status (passed, warned, failed)? One row per status that occurs.

Status `answered`. The latest build (run cc5cc621-e619-4270-beb1-816649f391d0) ran 26 data-quality tests. 25 passed and 1 failed. None ended with a warning, so there is no row for "warn".

```sql
SELECT status, count(*) AS tests FROM quality WHERE resource_type = 'test' GROUP BY status ORDER BY status
```

```
status | tests
fail | 1
pass | 25
```

### q29: How many passengers rode the 333 bus on Monday 30 November?

Status `not_in_data`. I can't tell you how many passengers rode the 333, because this database has no passenger or patronage numbers. It's built from the live realtime feeds, which track trips and vehicles, not riders. Here's what it does show for the 333 bus (Sydney, run by Transdev John Holland Buses) on Monday 30 November 2026: 420 trips were scheduled and all 420 were checked against the feed. Of those, 419 ran, 1 was cancelled, and none were missing or dropped out of the feed partway. For rider counts, you'd need Transport for NSW's Opal patronage data, which isn't in these tables.

```sql
SELECT service_date, mode, region, route_id, route_short_name, agency_name, trips_scheduled, trips_judged, trips_ran, trips_cancelled, trips_missing, trips_vanished FROM route_honesty WHERE route_short_name='333' AND mode='bus' AND service_date='2026-11-30'
```

```
service_date | mode | region | route_id | route_short_name | agency_name | trips_scheduled | trips_judged | trips_ran | trips_cancelled | trips_missing | trips_vanished
2026-11-30 | bus | sydney | 30-333-sj2-1 | 333 | Transdev John Holland Buses | 420 | 420 | 419 | 1 | 0 | 0
```

### q30: Why did the feed cancel trips on Thursday 3 December?

Status `not_in_data`. I can't tell you why. The realtime feed marks trips as cancelled but doesn't say why, and none of these tables record a reason, such as a disruption, a driver shortage or trackwork. What the data does show is how many were cancelled. On Thursday 3 December 2026, 711 of the 48,512 judged trips were cancelled (about 1.5%). On Monday to Wednesday that week the figure was 425 to 463 trips a day (about 0.9%), so Thursday was well above the normal weekday level. It rose again on Friday to 856 trips (about 1.8%). Most of Thursday's cancellations were Sydney buses. The operators with the most were Keolis Downer Northern Beaches (157), Transdev John Holland (138), Busways North West (100) and Transit Systems (88). Light rail had 22, Sydney Trains 21 and Sydney Metro 9. To find the cause, check Transport for NSW service alerts or operator notices for that day.

```sql
SELECT service_date, day_type, trips_judged, trips_cancelled, trips_cancelled/trips_judged AS cancelled_share FROM service_days ORDER BY service_date
```

```
service_date | day_type | trips_judged | trips_cancelled | cancelled_share
2026-11-30 | weekday | 48264 | 446 | 0.00924084
2026-12-01 | weekday | 48313 | 425 | 0.0087968
2026-12-02 | weekday | 48473 | 463 | 0.00955171
2026-12-03 | weekday | 48512 | 711 | 0.0146562
2026-12-04 | weekday | 48469 | 856 | 0.0176608
2026-12-05 | weekend | 31078 | 170 | 0.00547011
2026-12-06 | weekend | 26693 | 109 | 0.00408347
```
