# Train timetable agreement, 30 Nov to 5 Dec 2026

*Read-only queries on the live gold database on the collector host, built at 26ad7d5 (D-076), run 6 Dec 2026 on Mike's request, with second readings by Antigravity (Gemini 4 Hydrogen) and Codex (gpt-6.1-sol), both read-only, and a read-only audit at b5ac8ac. The aggregated results are below; the raw query output is not committed, as it lives with the gold database on the collector host and is rebuilt nightly. No secrets.*

## Question

Train `schedule_agree_share` in `dq_stop_arrival` (the feed's own scheduled time against the timetable's, within 60 s) is weak and noisy: 0.634 (41 rows) on 30 Nov, 0.945 (73) on 1 Dec, 0.683 (41) on 2 Dec, 0.974 (39) on 3 Dec, 0.973 (37) on 4 Dec. All under 100 rows, so the gate only warns (D-059). Why?

## Findings

1. **Almost no train arrival can be checked.** 94% of the train stop prediction rows in silver (change-only rows, not every raw snapshot prediction) carry a delay without a time (5 Dec: 2,642,260 delay-only of 2,814,491). Only 0.07 to 0.39% of train arrivals carry the feed's own scheduled time (24 to 161 a day); after D-075, 13 to 73 a day are checked.
2. **The checked rows are mostly altered runs.** 220 of 244 checked rows (90%) and 30 of 36 bad rows come from trips whose last realtime status is REPLACEMENT (158 rows, 0.823 agree) or CANCELED (62 rows, 0.968), although those are only about 6 to 11% of train trips (2 Dec: 180 REPLACEMENT and 22 CANCELED of 3,222). Normal runs do carry times (166,351 raw predictions with a time), but seem to switch to delay-only before a stop is passed, so the last prediction before the pass has no time. A replacement run's "scheduled" time is its revised plan, which can differ from the static timetable. Cancelled trips appear because the passes made before the cancellation are kept.
3. **Where a trip has several bad rows, they share one offset.** For example 22-L on 30 Nov is +126 s at stops 3 to 7, 124U on 1 Dec +73 s at 3 stops, 431A -96 s at stops 51 to 53 (15 of the 22 bad trips have one bad row). None is near ±3,600 s or ±86,400 s, so it is not after-midnight or daylight-saving dating, and nothing points to a wrong stop sequence. The feed's time and delay always come from the same feed row, and the timetable version was never a fallback on a bad row.
4. **Origins are 36% of the bad rows.** At the origin (the first stop of the trip's own pattern, stop sequence 1 on every row), 13 of 27 checked rows are off by more than 60 s (48%), against 23 of 217 elsewhere (11%). Origin offsets are all negative (-120 to -2,244 s, mostly T4 on 2 Dec). Gold already gives train origins no arrival time (D-059), but the agreement check still judged them.
5. **Normal scheduled trains are too few to judge:** 24 rows in 6 days, 1 to 9 a day, 0.75 agree (of the 6 bad rows, 3 are origins and 3 are one trip, 124U, at +73 s).

## Audit (6 Dec, read-only, at b5ac8ac)

Codex asked that two suspects be ruled out before the cause is called settled. Over the 244 checked rows (36 bad on 22 trips, 208 good on 65):

- **Timetable version:** every good row's feed time is in the version gold picked (within 60 s); no bad row's feed time is in any candidate version (2 to 4 a day) or in any of the 34 versions ever loaded, and each trip has the same pattern in every candidate. The version choice explains nothing.
- **Stop mapping:** the raw prediction row behind each feed time names the passed stop on 35 of 36 bad and 195 of 208 good rows; the other 14 name a platform sibling (for example 2070141 for 2070142), 13 of them good rows that agree to the second. No passed stop is called twice in its pattern, so filling stop sequences from the latest pattern changed nothing.
- **124U on 1 Dec (+73 s at 3 stops):** REPLACEMENT from first sight at 07:50 UTC to 10:00, one SCHEDULED row at 10:07 as it left the feed, then REMOVED. At 08:03 the feed moved three stops 73 s later while still sending delay 0: a replacement run re-planning itself.
- **Status:** 242 of the 244 checked rows (all 36 bad, 206 of 208 good) are on trips the feed showed as REPLACEMENT or CANCELED at some point before the pass, and a trip's status can flip back to SCHEDULED. Judging stops where the trip was SCHEDULED at the prediction and at the pass keeps 62 rows in 6 days, 9 of them bad (0.333 on 2 Dec), all on trips shown REPLACEMENT earlier. Judging only trips never altered before the pass, origins aside, keeps 2.

## Reading

A property of the feed plus a biased sample, not a join bug: the bad rows are the feed's own plans for altered runs, which no published timetable holds. The check was built to catch a wrong trip join; for trains it measured altered runs and origins. The train join is checked by arrival position against the train's own GPS (about 0.97 within 150 m) and trip match (about 0.999).

## Options considered (D-080 records the choice)

- Judge train agreement only on SCHEDULED trips and leave out origins, as `time_known` already does for train origins (D-059). That leaves 1 to 9 rows a day.
- Keep trains out of this bar and rely on the full-volume checks that would also catch a wrong join: arrival within 150 m of the train's own position (0.97 for trains), trip match, delay sanity and exit timing. Antigravity prefers this: today the bar only warns under 100 rows, but a heavy disruption day with 100 or more replacement rows would fail the gate on it (1 Dec reached 73).

Codex (6 Dec) kept the 100-row minimum and preferred filtering by the trip's status at the prediction and at the pass. The audit above showed that status flips back, so D-080 judges only runs never altered before the stop.
