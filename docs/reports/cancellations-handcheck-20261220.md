# Light rail and Northern Beaches cancellations against the raw feed

*A read-only check, run 20 Dec 2026 in a cloud session on Mike's request. It reads raw hour tars from S3 (`raw/feed=.../date=.../hour=...tar`, the collector's untouched snapshots) and the public gold extract (`public/*.parquet`, 29 Nov to 18 Dec). Nothing on the collector host was touched. The raw decode output is not committed. No secrets.*

## Question

Two cancellation figures in the public extract looked high enough to be feed habits rather than real cancellations:

- **Inner West light rail (L1)** shows 21 to 47 cancelled trips every day, about 8% of judged trips (455 of 5,685 over 20 days), on weekends as well as weekdays.
- **Keolis Downer Northern Beaches** buses show 2.8% of judged trips cancelled (1,899 of 67,829), twice the next operator and about 4% on many weekdays. Routes 144, 160X, 100 and B1 lead.

Gold calls a trip cancelled when its last trip-update status before it left the feed is `CANCELED` (`fct_trip_outcome`). Did the trams and buses behind these trips run?

## Method

For one service day of each, every trip-update and vehicle-position snapshot of the service day (13:00 UTC the day before to 13:59 UTC) was decoded:

- **L1:** 16 Dec (Wednesday), `lightrail_innerwest_tripupdates` and `_vehiclepos`, 25 hours.
- **Northern Beaches:** 14 Dec (Monday), `buses_tripupdates` and `buses_vehiclepos`, 25 hours, keeping realtime route ids that start `2508_` (the realtime prefix of this operator's routes, for example `2508_B1`).

For each trip, the sequence of trip statuses was kept, along with the trip's vehicle positions. A trip whose vehicle moved more than 1 km (buses) or 2 km (light rail) from its first position counts as a vehicle that ran at least part of the trip.

## Findings

1. **The feed's counts match gold.** L1 on 16 Dec: 20 trips whose last status was `CANCELED` in the raw feed, against 21 in gold (the edges of the window differ by one trip after midnight). Northern Beaches on 14 Dec: 154 in the raw feed against 152 in gold.
2. **Almost all of them had no vehicle.** L1: 18 of the 20 had no tram moving under that trip id (16 had no vehicle position at all). Northern Beaches: 142 of the 154 had no vehicle position at all, and 7 more had one that moved less than 1 km.
3. **The cancellations are planned, not last-minute.** Northern Beaches trips were first flagged a median of 4 h 4 min before their scheduled start, and 80% at least an hour before. L1 trips flip from `SCHEDULED` to `CANCELED` at or just after their scheduled start, in runs a tram's cycle apart (for example 10:08, 10:33, 10:38 and 10:48 am, then 7:26, 7:30, 8:00 and 8:20 pm), which is what one tram out of service looks like.
4. **A few trips that ran are counted as cancelled.** L1: 2 of 20 (trips starting 9:46 and 9:57 am) were flagged `CANCELED` about 35 minutes into their run, after the tram had covered about 7 km of the line. Northern Beaches: 5 of 154 show the bus moving 2 to 15 km. Gold keeps the last status, so these count as cancelled, not as partial runs. That over-counts by about 3% (buses) to 10% (light rail).
5. **Replacement runs do not hide the gap.** Across every operator, the bus feed carried 39 unscheduled entries (route ids like `_114`) in the 25 hours, too few to stand in for 154 Northern Beaches cancellations.

## Reading

Both figures are real cancellations as far as the feed can show: the feed says cancelled and no vehicle ran. They are not a decoding or join bug. L1's steady 8% looks like a tram short every day; Northern Beaches' rate looks like services withdrawn hours ahead, for example for a driver or fleet shortage. This check cannot say why.

The small over-count in finding 4 could be fixed in gold: a trip flagged cancelled after its vehicle has moved along the route could be judged partial instead. That is a rule change for the decisions log and is not made here.

## Limits

- One day each. Other days could differ.
- Vehicle positions show that a vehicle moved, not that it served the stops.
- The light rail feed covers L1 only (Inner West); L2, L3 and L4 are not judged.
