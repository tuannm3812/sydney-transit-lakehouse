# Codex review of D-094 and the R4-01 re-run, 14 Dec 2026

Codex CLI, model gpt-6.1-sol, effort medium, read-only, run on Mike's Mac (Mike, 14 Dec Sydney). Scope: the D-094 gold change merged in PR 104 (`fct_trip_outcome.sql`, `stg_scheduled_trip.sql`, `tests/test_gold_feed_habits.py`) and the R4-01 re-run in PR 106. 8 findings: 0 Critical, 5 Important, 3 Minor. Each was checked against the code and the public extract of 13 Dec 19:55 UTC. The full Codex text is kept on the Mac, not in the repository.

Codex recomputed 400 ghosts of 490,857 judged (0.08%), the other totals and the top-route table from the published data; all match. A trip-by-trip comparison of the old and new extracts for 30 Nov to 11 Dec shows D-094 only removed ghosts.

## What happened to each finding

| # | Severity | Finding | Outcome |
|---|---|---|---|
| 1 | Important | The 141 removed trips are called "false ghosts"; the feed only shows they cannot be judged, not that they ran. Route list misses S913 and 847; 3 of the 62 trains had a vehicle position | Fixed in R4-01 (PR 106) |
| 2 | Important | Ferry by-hour figures and the chart title are from the old extract (now 6,306 against 9,094 over 14 days, 29 Nov to 12 Dec) | Fixed in R4-01 (PR 106) |
| 3 | Minor | The empty-feed alert (D-093) is listed as still to deploy; it has been live since 12 Dec | Fixed in R4-01 (PR 106) |
| 4 | Minor | At November's rate the credits last to about 1 March, not mid-March | Fixed in R4-01 (PR 106) |
| 5 | Important | The bus listing-cap rule has no upper bound: a long trip that really stopped at, say, 150 minutes would not be judged | Open: follow-up PR to bound it (about 115 to 125 minutes), with tests; stated in R4-01 Limits. No effect on 30 Nov to 11 Dec |
| 6 | Important | The untracked-train rule could hide a whole run pattern missing for a day, and matches ends by platform, so a platform change could hide a trip | Open: follow-up PR to match by station and warn when a pattern seen on other days vanishes; stated in R4-01 Limits. Affected only Bathurst to Lithgow trains, 30 Nov to 11 Dec |
| 7 | Important | Tests do not cover the cases in 5 and 6 | Open: in the same follow-up PR |
| 8 | Minor | Some bus trips the feed drops near their timetabled end count as ran (existing `partial_min_early_minutes` rule) | Left as is: existing D-047 behaviour, creates no ghosts |
