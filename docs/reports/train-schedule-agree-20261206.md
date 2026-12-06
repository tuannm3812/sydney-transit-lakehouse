# Train timetable agreement, 30 Nov to 5 Dec 2026

*Read-only queries on the live gold database on the collector host, built at 26ad7d5 (D-076), run 6 Dec 2026 on Mike's request. The full query output stays on Mike's Mac (`train-schedule-agree-2026-12-06.md`). No secrets.*

## Question

Train `schedule_agree_share` in `dq_stop_arrival` (the feed's own scheduled time against the timetable's, within 60 s) is weak and noisy: 0.634 (41 rows) on 30 Nov, 0.945 (73) on 1 Dec, 0.683 (41) on 2 Dec, 0.974 (39) on 3 Dec, 0.973 (37) on 4 Dec. All under 100 rows, so the gate only warns (D-059). Why?

## Findings

1. **Almost no train arrival can be checked.** The Sydney Trains feed sends a delay without a time for 94% of stop predictions (5 Dec: 2,642,260 delay-only of 2,814,491). Only 0.07 to 0.39% of train arrivals carry the feed's own scheduled time (24 to 161 a day); after D-075, 13 to 73 a day are checked.
2. **The checked rows are mostly altered runs.** 220 of 244 checked rows (90%) come from trips whose last realtime status is REPLACEMENT (158 rows, 0.823 agree) or CANCELED (62 rows, 0.968), although those are only about 6 to 11% of train trips (2 Dec: 180 REPLACEMENT and 22 CANCELED of 3,222). The feed seems to send absolute times mainly for altered runs, whose "scheduled" time is the replacement plan rather than the static timetable.
3. **A disagreement is one offset per trip, not per stop.** For example 22-L on 30 Nov is +126 s at 5 stops, 124U on 1 Dec +73 s at 3 stops. None is near ±3,600 s or ±86,400 s, so it is not after-midnight or daylight-saving dating, and nothing points to a wrong stop sequence.
4. **Origins are half the bad rows.** At stop sequence 1, 13 of 27 checked rows are off by more than 60 s (48%), against 23 of 217 elsewhere (11%). Origin offsets are large and negative (-240 to -2,244 s, mostly T4 on 2 Dec).
5. **Normal scheduled trains are too few to judge:** 24 rows in 6 days, 0.75 agree (4 of the 6 bad rows are origins; 3 are one trip at +73 s).

## Reading

A property of the feed plus a biased sample, not a join bug. The check was built to catch a wrong trip join; for trains it mostly measures altered runs and origins.

## Options (not decided)

- Judge train agreement only on SCHEDULED trips and leave out origins, as `time_known` already does for train origins (D-059).
- Keep trains out of this bar and catch a wrong join another way, for example the vehicle's position near the stop.

A second opinion from Codex is pending; the choice is Mike's.
