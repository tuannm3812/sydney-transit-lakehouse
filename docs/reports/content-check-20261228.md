# Content check of the deck's claims, 28 December 2026

A read of the public extract published on 28 Dec 2026 (service days 29 Nov to 27 Dec, 29 days), made before the decks were finished. It backs the figures the presentation deck uses that are not in [R4-01](final-report-20261214.md). Read with DuckDB from `service_days`, `route_honesty` and `bunching_events` in the public extract. Nothing on the collector was read or changed.

## The 11 days of R4-01, split by mode

Service days 30 Nov to 10 Dec. The totals match R4-01: 595,660 scheduled, 490,857 judged, 485,658 ran (98.9%), 4,799 cancelled (1.0%), 400 ghosts (0.08%).

| Mode | Judged | Cancelled | Cancelled share | Ghost share |
|---|---:|---:|---:|---:|
| Bus | 444,459 | 4,162 | 0.94% | 0.09% |
| Trains | 31,529 | 317 | 1.01% | 0.04% |
| Light rail | 3,119 | 267 | 8.56% | 0.03% |
| Metro | 4,280 | 38 | 0.89% | 0.00% |
| Ferries | 7,470 | 15 | 0.20% | 0.00% |

## Do the two worked examples repeat?

| Example | 23 Nov | 29 Nov to 27 Dec |
|---|---|---|
| Route 292, missing trips | 66 of 98 judged trips never appeared, all from one timetable service (`TA+6E#1+6`) | 3,150 judged: 3,083 ran, 67 cancelled, **0 ghosts**. It did not repeat. |
| Busways North West, all routes | 161 of the network's 166 missing trips | 8 missing and 34 vanished in 79,754 judged |
| Route 309, bunching | one pair 3 minutes apart for 43 stops | **1,753** bus bunching events, fourth of all bus routes behind 333, 390X and 100. It repeats. |

So route 292 on 23 Nov reads as a one-day anomaly, more likely in the timetable or the feed than on the road, and should not be shown as a finding about the route.

## Queries

```sql
select mode, sum(trips_judged), sum(trips_cancelled),
  sum(trips_missing) + sum(trips_vanished)
from 'route_honesty.parquet'
where service_date between '2026-11-30' and '2026-12-10' group by mode;

select sum(trips_judged), sum(trips_ran), sum(trips_cancelled),
  sum(trips_missing) + sum(trips_vanished)
from 'route_honesty.parquet' where route_short_name = '292';

select route_short_name, count(*) from 'bunching_events.parquet'
where mode = 'bus' group by all order by 2 desc limit 5;
```
