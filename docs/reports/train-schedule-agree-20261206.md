# Train timetable agreement, 30 Nov to 5 Dec 2026

*Read-only queries on the live gold database on the collector host, built at 26ad7d5 (D-076), run 6 Dec 2026 on Mike's request, with a second reading by Antigravity (Gemini 4 Hydrogen, read-only) at 48a07f0. The aggregated results are below; the raw query output is not committed, as it lives with the gold database on the collector host and is rebuilt nightly. No secrets.*

## Question

Train `schedule_agree_share` in `dq_stop_arrival` (the feed's own scheduled time against the timetable's, within 60 s) is weak and noisy: 0.634 (41 rows) on 30 Nov, 0.945 (73) on 1 Dec, 0.683 (41) on 2 Dec, 0.974 (39) on 3 Dec, 0.973 (37) on 4 Dec. All under 100 rows, so the gate only warns (D-059). Why?

## Findings

1. **Almost no train arrival can be checked.** The Sydney Trains feed sends a delay without a time for 94% of stop predictions (5 Dec: 2,642,260 delay-only of 2,814,491). Only 0.07 to 0.39% of train arrivals carry the feed's own scheduled time (24 to 161 a day); after D-075, 13 to 73 a day are checked.
2. **The checked rows are mostly altered runs.** 220 of 244 checked rows (90%) and 30 of 36 bad rows come from trips whose last realtime status is REPLACEMENT (158 rows, 0.823 agree) or CANCELED (62 rows, 0.968), although those are only about 6 to 11% of train trips (2 Dec: 180 REPLACEMENT and 22 CANCELED of 3,222). Normal runs do carry times (166,351 raw predictions with a time), but seem to switch to delay-only before a stop is passed, so the last prediction before the pass has no time. A replacement run's "scheduled" time is its revised plan, which can differ from the static timetable. Cancelled trips appear because the passes made before the cancellation are kept.
3. **Where a trip has several bad rows, they share one offset.** For example 22-L on 30 Nov is +126 s at stops 3 to 7, 124U on 1 Dec +73 s at 3 stops, 431A -96 s at stops 51 to 53 (15 of the 22 bad trips have one bad row). None is near ±3,600 s or ±86,400 s, so it is not after-midnight or daylight-saving dating, and nothing points to a wrong stop sequence. The feed's time and delay always come from the same feed row, and the timetable version was never a fallback on a bad row.
4. **Origins are a third of the bad rows.** At stop sequence 1, 13 of 27 checked rows are off by more than 60 s (48%), against 23 of 217 elsewhere (11%). Origin offsets are all negative (-120 to -2,244 s, mostly T4 on 2 Dec). Gold already gives train origins no arrival time (D-059), but the agreement check still judged them.
5. **Normal scheduled trains are too few to judge:** 24 rows in 6 days, 1 to 9 a day, 0.75 agree (of the 6 bad rows, 3 are origins and 3 are one trip, 124U, at +73 s).

## Reading

A property of the feed plus a biased sample, not a join bug. The check was built to catch a wrong trip join; for trains it mostly measures altered runs and origins.

## Options (not decided)

- Judge train agreement only on SCHEDULED trips and leave out origins, as `time_known` already does for train origins (D-059). That leaves 1 to 9 rows a day.
- Keep trains out of this bar and rely on the full-volume checks that would also catch a wrong join: arrival within 150 m of the train's own position (0.97 for trains), trip match, delay sanity and exit timing. Antigravity prefers this: today the bar only warns under 100 rows, but a heavy disruption day with 100 or more replacement rows would fail the gate on it (1 Dec reached 73).

Codex's view is pending; the choice is Mike's.
