# Codex review of PR #90, 11 Dec 2026

Codex CLI, model gpt-6.1-sol, reasoning effort medium, read-only, run on
Mike's Mac on 11 Dec 2026 (Sydney) at e35995c. Scope: the Phase 4 launch
checklist and the "ask the network" analyst (D-089): `src/transit_lakehouse/analyst/`,
`tests/test_analyst.py`, docs/15 and the D-089 row. Codex could not run
DuckDB; two findings were checked on the Mac with DuckDB 2.0: the SQL
lockdown held against file and web reads, COPY, ATTACH, extension install
and load, settings changes, writes and multiple statements (a spot check,
not a proof), and finding 1 reproduced (a 150-row query reached 2.1 GB with
a 1 GB limit). Nothing Critical.

## Findings

| # | Severity | Finding | Check | Status |
|---|---|---|---|---|
| 1 | Important | The row cap does not bound result memory (data.py): `repeat('x', 1e8)` over 200 rows is about 20 GB, and DuckDB's memory limit does not cover results. | Reproduced on the Mac | Partly fixed: results over 1,000,000 characters are refused before they reach the model. The memory itself is not bounded; data.py and D-089 say the limits suit a CLI its owner runs and that a public endpoint needs per-query process isolation |
| 2 | Important | Percentage scaling applied to every numeric column, so 1475.5 s matched 147550 (grade.py). | Confirmed | Fixed: only a share (every value a fraction from 0 to 1) may be read x100, and the x0.01 scale is gone; tests for delays and averages |
| 3 | Important | Decline detection by phrase: a made-up figure containing "is not" passed, a plain decline without a listed phrase failed (evaluate.py). | Confirmed | Fixed: the answer tool has a required `status` (`answered` or `not_in_data`); a decline passes only on `not_in_data`, and an answerable question answered `not_in_data` fails |
| 4 | Important | q19 summed `trips_scheduled` from `route_hour`, which keeps only route-hours with a judged trip or a gap, so it is not every scheduled trip. | Confirmed against the rerun (31,179 vs 33,921) | Fixed: q19 asks about judged trips, which `route_hour` holds in full |
| 5 | Important | The fixed-week eval mixed windows: q20, q23 and q24 read `bunching_by_hour` and `bunching_hotspots`, which cover the whole extract (q24's answers spoke of eight weekdays). | Confirmed | Fixed: those questions now read dated tables (`route_hour`, `bunching_events`); a test fails if a question reads an undated table other than `quality`; the prompt tells the analyst to use dated tables when a question names days; docs/15 discloses the earlier runs' mixed scope |
| 6 | Important | Prose is not graded, yet docs/15 said "exact-answer accuracy"; the report showed prose without the SQL. | Confirmed | Fixed: the report says "execution match", states the prose is not graded, and lists every answer query with its first 10 rows |
| 7 | Important | q28 failed a correct pivoted answer (one row of counts) against one row per status. | Confirmed in the rerun | Fixed: q28 asks for one row per status |
| 8 | Minor | Sorting before tolerant matching paired near-equal values with the wrong labels. | Confirmed | Fixed: unordered rows and columns are paired as multisets under the tolerances |
| 9 | Minor | q10 graded an unstated alphabetical tie-break. | Confirmed | Fixed: the question states it |

The eval runs before this review (18 of 30, then 28 of 30) stay in
docs/reports as they were. With the grader, the answer tool, the prompt and
six questions changed, the next run is a separate score.
