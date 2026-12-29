# Codex review of PRs #141 to #145 (22 to 29 Dec), 29 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol, reasoning effort medium, read-only
sandbox, approval never, run on Mike's Mac on 29 Dec 2026 in a clean
worktree at 234414b. Mike asked for it before the launch post. Two runs:
the code in `9776982..234414b`, and the claims in the decks and docs of
PR 145 against the committed evidence.

Code: no findings. `src`, root `scripts`, tests and workflows did not
change in this range. Claims: nothing Critical or High, two Medium and
five Low, all wording. No secrets in the 71 changed text files, and
nothing says the project has already launched. Claude checked each finding
against the files it cites; all seven hold.

## What happened to each finding

| # | Level | Finding | Outcome |
|---|---|---|---|
| 1 | Medium | Presentation slides 3 and 6 give the hourly bunching figures (3.9% at 8 am, 4.9% at 4 and 5 pm) under "30 November to 10 December"; R4-01 dates that table 29 Nov to 12 Dec | Fixed: the chart, the text and the image descriptions carry their own dates |
| 2 | Medium | "A failed day is not published" is too broad. The guard (`checks gold-built`) judges the build only: a day that builds but misses a quality bar is published, as is any day when the host has no gate result or `PUBLISH_FORCE=1` is set | Fixed: the decks and diagrams say "a failed build"; docs/17 says what happens to a day that misses a quality bar. The behaviour is unchanged |
| 3 | Low | The tools deck says capture and freshness are checked every 5 minutes. The watch checks silence, empty feeds, disk and failed builds; capture runs once a day | Fixed |
| 4 | Low | All 12 feeds described as GTFS-realtime polled every 15 to 60 s. One is the static timetable, every 6 hours, and ferry positions are every 30 s, not 15 | Fixed in docs/17, the README, both diagrams and the three decks |
| 5 | Low | Progress deck: "every feed stored within 26.8 s". That is the slowest feed's p95; R1-03 records a maximum of 40.4 s | Fixed: says p95 |
| 6 | Low | STATUS and docs/15 name progress deck v50; the source was v51 | Fixed, now v52 |
| 7 | Low | "A bus at 150 km/h is quarantined"; the rule is strictly over 150 | Fixed |

Found while fixing: D-083 called 2 Dec 2026 a Tuesday. It was a Wednesday,
and the row now says so.

## Not covered

Codex did not run the full tests, build the Evidence site, render the
decks, or look at the live site or the collector. Live timings, incident
measurements and host prices were checked against committed records only.
