# Codex review of R4-01 (final report draft), 13 Dec 2026

Codex CLI, model gpt-6.1-sol, effort medium, read-only, run on Mike's Mac at commit e864ac5 (Mike, 13 Dec Sydney). Scope: `docs/reports/final-report-20261212.md`. 12 findings: 0 Critical, 9 Important, 3 Minor. Each was checked against the repository and the public extract before it was acted on. The full Codex text is kept on the Mac, not in the repository.

## What happened to each finding

| # | Severity | Finding | Outcome |
|---|---|---|---|
| 1 | Important | The 26.8 s p95 latency reads as normal speed; it was 1.6 h on a Sunday night, to the pre-commit stamp | Fixed: qualified in the summary, gates table and findings; weekday peak run added to next steps |
| 2 | Important | "Every phase gate passed on the first or second try" overstates Phase 2 | Fixed: "passed, some only after fixes, rebuilds and documented exceptions"; Phase 2 history added |
| 3 | Important | "Each rule removed hundreds of false ghosts" is wrong: D-092 removed 129, D-081 fixed unjudged trips | Fixed in summary, section 3.5 and findings |
| 4 | Important | 62SC was not "missing all day": 22 of 25 missing, 3 ran | Fixed |
| 5 | Important | Missing definitions of vanished, bunching event, and what the hand-check compares against | Fixed: D-045 definitions in 3.3 and 3.4; hand-check compares raw snapshots |
| 6 | Important | Ferry headway explanation wrong: the 3-headway filter applies to the map only | Fixed: likely cause is the by-hour table skipping zero timetabled headways; marked unconfirmed; 13-day figures 5,956 against 8,546 |
| 7 | Important | Limits miss light rail bunching, live radar, four-week volume test | Fixed: added to Limits |
| 8 | Important | AWS cost missing | Fixed: section 3.7 from Mike's bill (PR 104) |
| 9 | Important | "At ten times the load, gold breaks first" was never tested | Fixed: "likely first limit, not tested", with 695 and 781 MiB peaks from R2-02 |
| 10 | Minor | "4 to 7 pm" bunching: 7 pm drops to 2.9% | Fixed: "4, 5 and 6 pm hours" |
| 11 | Minor | 10 of the 11 days are in December, not late spring | Fixed: "late spring and early summer" |
| 12 | Minor | Report standard: software versions, UTC window, table behind the chart | Fixed: environment and window lines, hourly table added |
| - | (found in triage) | Empty-feed alert listed as future work though merged in PR 102 (D-093) | Fixed in 3.5 and next steps |
