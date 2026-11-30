# Codex review of PRs #59 and #60, 1 Dec 2026

Codex CLI 0.163.0, model gpt-6-astra, reasoning effort ultra, read-only, run on
Mike's Mac on 1 Dec 2026 (Sydney). Scope: #59 at 537b090 and #60 at fb0ad39,
both against main f72b3b3, and how the two interact. Nothing Critical. Each
finding was checked against the code before any change.

## What happened to each finding

| Finding | Check | Status |
|---|---|---|
| #59: `configured_modes` returns no modes when the feeds file is missing, so a wrong `--feeds` path or mount drops the configured modes in silence | Confirmed | Fixed on #59: a given but missing path raises |
| #59: the offload temp tar leaks when building, sizing or hashing it fails, since only the upload sat in the `try` | Confirmed; minor, collector disk | Fixed on #59: the cleanup covers preparation, and the hour counts as failed |
| #60: a compaction error sets `done`, which clears `behind_since`, so expiry slips an hour during a backlog | Confirmed; low impact | For #60 |
| #59 and #60 both add a D-067 row | Confirmed; either merge order conflicts | For #60: renumber to D-068 |

## Second review findings, closed or not

Closed: key redaction, latency rows with no stamp, benchmark rerun state,
offload lock (with the leak above now fixed), backoff overflow, #58's part
cleanup. Partly closed: modes from config (fixed above), the replay seed
(still stops at a corrupt hour; timetable hours still skip the manifest check)
and the mode joins (`dq_trip_match` unchanged on purpose).
