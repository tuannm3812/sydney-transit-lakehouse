# Codex review, 2026-11-30

Codex CLI 0.163.0, model `gpt-6-astra` at reasoning effort `ultra` (the model's top level), read-only sandbox, no approvals. Mike asked for it ("trigger codex, model astra, effort ultra to check newest PR and whole repo again"). Two passes in a fresh worktree: the two newest PRs, #58 (177fa96) and #57 (9ed4db0), with a check of whether each 29 Nov finding (docs/reviews/2026-11-29-codex-review.md) is closed; and the whole repository at #57's head. Each finding was then checked against the code by hand. Cited by D-067. Nothing was Critical.

The raw Codex output was kept on the reviewing Mac and is not reproduced here; this file records the findings and what happened to them.

## Closure of the 29 Nov findings

| 29 Nov finding | Status on 30 Nov | Now |
|---|---|---|
| R1, R2, R3, R5, R6, R8, R11, R13, P3, P6, P9; P8 and P10 on #47 | Closed | |
| R4 modes kept from history only | Partly closed: a mode that never arrived is not required | Fixed: modes from `config/feeds.toml` (D-067) |
| R9 latency to the pre-commit stamp | Partly closed: a failed then retried commit shortens the logged commit time | Open: rare, logged |
| R10 replay seed and missing hours | Partly closed: the seed looks back one hour only; timetable hours skip without the manifest check | Seed walk-back fixed (D-067); timetable hours open |
| R12 key in error text | Partly closed: cut to 300 characters before redaction; kept headers not redacted | Fixed (D-067) |
| P5 latency with missing data | Partly closed: rows with no `ingested_at` dropped | Fixed (D-067) |
| P7 benchmark rerun state | Partly closed: the worker folders and stats files are reused | Fixed (D-067) |
| R7 capture from landed files, not polls | Open by choice | Open: Mike's call |

## New findings

| Finding | Check | Status |
|---|---|---|
| #57 and #58 both add D-065 and touch the same compaction tests | Confirmed | Resolved at merge: #58 became D-066 |
| #58 leaks written parts when a later part fails | Confirmed | Fixed on #58 before it merged |
| Offload runs share `tmp/upload.tar` with no lock; overlapping runs can archive the wrong bytes, then prune | Confirmed; latent, but data loss | Fixed: lock and unique temp file (D-067) |
| Backoff overflows after about 1,025 straight failures | Confirmed | Fixed: exponent capped (D-067) |
| `dq_arrival_position` and `dq_trip_match` join without mode | Confirmed; collisions unlikely | `dq_arrival_position` fixed; `dq_trip_match` left, since timetable and feed modes differ for some routes |
| One passed timed stop plus untimed stops reads as 0 stops ahead | Confirmed; needs stops with neither time nor delay, not the train case | Open: narrow |
| Quota probe prints raw headers and bodies | Confirmed; manual tool, no key in them | Open: minor |
| Early zero-delay trains "become timed" when capped at the drop time | Disagree: the cap is the same upper bound every mode uses, consistent with D-059 | No change |
