# Codex review of PRs #125 to #137 (18 to 21 Dec), 21 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol, reasoning effort medium, read-only
sandbox, approval never, run on Mike's Mac on 21 Dec 2026 (Sydney) in a
clean worktree at 7725aab. Mike asked for it ("run a read-only Codex review
(sol, medium) of the PRs merged since 18 Dec (125 to 137) on the Mac").
Scope: `1b38e6e..7725aab`, 13 merged PRs: 30 files outside `decks/`, and
19 deck files checked for secrets only. Focus: the publish script's deploy
dispatch and failed-build skip, the watch's failed-nightly alert, the
deploy workflow, the gold memory limit, metro in `unlisted_trip_modes`, the
Punctuality page SQL, and whether the docs match the code.

Nothing Critical. One High and five Medium, all in PRs 133, 136 and 137.
No secrets, alert topic, API key or `.env` contents in the decks (text,
PDF text and changed images). Claude checked each finding against the
code and, where it could, against the collector (read-only).

## What happened to each finding

| # | Level | PR | Finding | Claude's check | Outcome |
|---|---|---|---|---|---|
| 1 | High | 136 | `checks/watch.py:220`: a build that fails before `fct_trip_outcome` (as on 19 Dec, in `stg_scheduled_trip`) leaves the day out of the gate result, because the gate lists days from `fct_trip_outcome` (`gate.py:171`). So `gold-built --day` exits 0 and the publish goes ahead, and the watch judges the day before, which passed: neither D-101 guard fires for the I-52 failure itself | Confirmed. `service_days()` reads `fct_trip_outcome`, and the nightly's gate output on 19 Dec 23:32 UTC listed 12 to 18 Dec only, with no 19 Dec row | To fix: judge the day the nightly built (`gold_nightly.sh` knows it) from `dq_results`, or list a day with a build but no outcomes as failed |
| 2 | Medium | 136 | `checks/watch.py:280`: a later `gold build --day` updates `dq_results` but not `gate.json`, so the verdict stays stale until the next gate run | Partly. The rebuild path used so far (`scripts/gold_nightly.sh <day>`) runs the gate after the build, so it refreshes `gate.json`. A bare `gold build --day` does not | To fix with 1, or document that rebuilds go through `gold_nightly.sh` |
| 3 | Medium | 136 | `checks/watch.py:260`: every failed night uses one state key, `gold-build`, with no reminder, so a second failed night before a recovery sends no new alert | Confirmed from `decide()` and the state key | To fix: key the problem by day (`gold-build:<day>`) |
| 4 | Medium | 136 | `scripts/dashboard_publish.sh:62`: any exit other than 1 from `checks gold-built` publishes, including a checks image without the command (usage error, exit 2) or a container failure | Confirmed: the script logs "no gate result to check" and publishes. The collector's checks image was rebuilt at 7725aab on 21 Dec, so it has the command today | To fix: publish on 0, stop on 1, and stop or alert on anything else unless `PUBLISH_FORCE=1` |
| 5 | Medium | 133 | `scripts/dashboard_publish.sh:76`: a quoted `.env` value (`DEPLOY_DISPATCH_TOKEN="..."`) keeps its quotes and breaks curl's header line, so the dispatch fails and the schedule deploys late | Confirmed in the code. Not live: the collector's line is unquoted, and the dispatch returned 204 on 20 Dec | To fix: strip one pair of surrounding quotes, and document an unquoted value |
| 6 | Medium | 137 | `punctuality_hour.sql:33`, `punctuality_route.sql:25`: if an extract has no measured arrivals, both sources return no rows and Evidence writes no file, so the site build fails. Only `punctuality_bunch.sql` keeps a placeholder row | Plausible: PR 137 added that placeholder for the same reason. Not seen live; the 20 Dec deploy built | To fix: a placeholder row in both, as in `punctuality_bunch.sql` |

## What Codex found sound

- The deploy token goes to curl on stdin (`-K -`), never on the command
  line or in a URL, and is never printed.
- The deploy workflow's schedule, dispatch trigger and permissions.
- `GOLD_MEMORY_LIMIT` 350 MB then 400 MB under the 900 MB container cap.
- Metro in `unlisted_trip_modes` (D-099), `dq_trip_match` and its tests.
- The 404 page, the menu highlight for case studies, and the Bunching hour
  labels.
