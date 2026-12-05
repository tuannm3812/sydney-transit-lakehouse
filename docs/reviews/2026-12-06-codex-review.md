# Codex review of PRs #61 to #67, 6 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol (Mike asked for "sol"; the bare name and
gpt-6.2-sol are refused on his ChatGPT account), reasoning effort medium,
read-only, run on Mike's Mac on 6 Dec 2026 (Sydney). Scope: main 8055533..16e580b,
that is #61 to #64, the dashboard merge #47, the decks #65 and #66, and #67
(D-075) in depth. Nothing Critical. Each finding was checked against the code.

## Findings

| Severity | PR | Finding | Check | Status |
|---|---|---|---|---|
| High | #67 | `left_early()` (macros/helpers.sql) compares the exit with `least(predicted_arrival_utc, sched_arrival_utc)`, and both come from the joined timetable (`predicted = sched + delay`). A timetable join that is an hour late makes a correctly observed stop look `left_early`, and D-075 then drops the very row whose `schedule_disagreement_s` would have shown the wrong join. Codex's fixture: 100 agreeing rows plus 10 with feed time 08:00, exit 08:00:30, timetable 09:00; agreement went from 0.909 to 1.0 with 100 checked, so the gate passes. | Confirmed in the macro and fct_stop_arrival.sql:79-114 | Open: judge "left early" from the feed's own scheduled time (or keep mismatched rows whose disagreement exceeds the window), and add the wrong-timetable regression test |
| Medium | #47 with #63 | `publish.prepare()` always builds `public_hotspot` from `WINDOWED_HOTSPOT`, which recomputes three grouped `median()`s over raw headways, even for an unwindowed publish. D-071's spilling median is bypassed, so a build that survives the radar model can still run out of memory at publish (Codex: OOM at 300 MB on 8M synthetic headways). | Confirmed, publish.py:110-219 | Open: read the built hotspot mart when unwindowed and add `last_day`; use the rank-based median for windowed publishes |
| Low | #65 | decks/lakehouse/sources.md links the plan at `sources/sydney-transit-lakehouse-plan.md`, which is not in the repo. Slides do not link it. | Confirmed | Open: mark the plan as private, or drop the link |

## Checked and fine

Numerator and `schedule_checked` share one filter, so there is no double
exclusion; under 100 rows the gate warns as D-059 says; all rows excluded still
fails on NULL shares; the 15-minute boundary is strict; `left_early` rows stay
out of position checks and headways; the rank-based median matches `median()`
on odd, even and NULL groups; nightly script guards and gate-after-failure match
D-069 to D-072; D-073, D-075, I-29 and I-30 match the code; no secrets in deck
sources.
