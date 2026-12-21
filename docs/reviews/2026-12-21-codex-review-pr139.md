# Codex review of PR #139 (timetable step in two steps), 21 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol, reasoning effort medium, read-only
sandbox, approval never, run on Mike's Mac on 21 Dec 2026 (Sydney) in the
PR's worktree. Mike asked for it ("run a read-only Codex review (sol,
medium) of PR 139 on the Mac"). Scope: `origin/main...63645ef`, 6 files:
the split of `stg_scheduled_trip` into `stg_scheduled_trip_version` and
`stg_scheduled_trip`, its schema test, and D-102, I-52 and docs/11.
Focus: same output for every day, mode and version; downstream refs; dbt
build order and `gold build`; the gate's full-build rule; the new unique
test; the docs' evidence.

Nothing Critical, High or Medium. Claude checked the one finding against
the repo rules and the PR.

## What happened to each finding

| # | Level | Finding | Outcome |
|---|---|---|---|
| 1 | Low | D-102 and I-52 marked fixed without a deck update (AGENTS.md: a PR that changes a decision updates the decks) | Kept as a note. The decks have one owner each (AGENTS.md, working in parallel), and the deck threads update them. The PR description now says the deck update is left to those threads |

## What Codex checked and found sound

- The CTEs from `day` to `trips` and the final per-mode pick are unchanged
  text, so the columns and the fallback behaviour are the same, including
  modes with no row in `stg_service_day_mode`. Codex ran an in-memory
  DuckDB case for a fallback day, an absent mode and a per-mode version.
- All seven downstream refs read the same relation and columns.
- Both models are tables, and the refs give an acyclic order. `gold build`
  has no fixed model list. A `--select` rebuild of this chain needs `+` to
  include the new parent.
- In an in-memory gate check, earlier full builds still count as full once
  the new model appears (the `run_at <= last_at` rule, I-38).
- The new test's key includes the version. A duplicate trip id inside an
  unpicked version would now fail the build where it passed before. GTFS
  trip ids are unique within a feed, and the 20 Dec build had 123,089 rows
  and 123,089 distinct keys.
- Codex could not check the memory and row claims (no collector data on
  the Mac). They come from the read-only trial on the collector at 7725aab
  described in the PR.
