# Codex review, 2026-11-29

Codex CLI 0.163.0, model `gpt-6-astra` (the config default; `gpt-6.2-astra` was refused for this ChatGPT account), read-only sandbox, no approvals. Two passes: the whole repository at origin/main d16ed73, and the changes since the 28 Nov review (c37969f..d16ed73: PRs #52, #53, #54, #48, #55) plus open PRs #56 and #47. Mike asked for Codex instead of the usual Antigravity reviewer. Each finding was then checked against the code by hand. Cited by D-065. The review text below is kept as written; line numbers point at d16ed73 and the PR heads of 29 Nov.

## What happened to the findings

Whole-repo pass (R) and PR pass (P). Where both passes found the same bug, it is listed once.

| Finding | Check | Status |
|---|---|---|
| R1 delay-only trains read as 0 stops ahead, judged ran (Important) | Confirmed: most train rows have no time (D-059) | Fixed (D-065) |
| R2 undated trains never count in the timetable pick (Important) | Confirmed; needs a train-only republish | Fixed (D-065) |
| R3 / P1 a day rebuilt to no rows keeps its old rows (Important) | Confirmed: delete+insert deletes only incoming keys | Fixed (D-065) |
| R4 / P2 a mode absent from the window drops out of the gate; latency passes on a subset of feeds (Important) | Confirmed; edge case | Fixed (D-065) |
| R5 a failed dbt run re-records the old run_results.json (Important) | Confirmed; the build still exits 1 | Fixed (D-065) |
| R6 mass removals split by service day before the share test (Important) | Confirmed at midnight | Fixed (D-065) |
| R7 capture measured from landed files, not successful polls (Important) | Confirmed; conservative (not_judged, not ghosts) | Open: needs the manifest in the lakehouse, Mike's call |
| R8 per-day views drop alerts still in force (Important) | Confirmed; hand-check only | Fixed (D-065) |
| R9 / P4 latency stops at the pre-commit stamp (Important; P4 said it blocks #56) | Confirmed; the gate verdict stands, the wording did not | Fixed: pass log records commit time (D-065); R1-03 and D-064 reworded on #56 |
| R10 replay skips missing hours and advances; live restart runs unseeded (Important) | Confirmed; logged, not silent | Replay fixed (D-065); the live unseeded path stays a logged warning |
| R11 zlib.error escapes the gzip handler (Important) | Reproduced | Fixed (D-065) |
| R12 error text can carry the API key into the manifest (Important) | Reproduced with a canary; needs a key with a newline | Fixed (D-065) |
| R13 trip-left gate tests run a copy of the SQL (Minor) | Confirmed | Fixed: tests render the production model |
| P3 a 0-sample bar fails instead of warning (Important) | Confirmed | Fixed (D-065) |
| P5 latency command passes with feeds missing (Important) | Confirmed | Fixed (D-065) |
| P6 compaction budget can stop all progress (Important) | Confirmed; latent today | Fixed (D-065) |
| P7 a benchmark rerun mixes old checkpoints with a fresh broker (Important) | Confirmed | Fixed (D-065) |
| P8 windowed hotspots take stop metadata from the whole-history mart (Important; said to block #47) | Confirmed; rare in practice | Fixed on #47 |
| P9 a producer failure skips the stream log and cleanup (Minor) | Confirmed | Fixed (D-065) |
| P10 the dashboard says trains are not judged (Minor) | Confirmed | Fixed on #47 |

## A. Whole-repository review

### Verdict

Request changes: `d16ed73` contains bugs that can misclassify train trips, retain obsolete gold results, and produce incorrect gate verdicts, alongside recovery and credential-handling defects. This was a read-only review with isolated, offline in-memory probes; the full suite was not run because DuckDB and PyIceberg were unavailable.

### Findings

#### Critical

None.

#### Important

| # | File:line | Finding | Why it matters | Suggested fix |
|---|---|---|---|---|
| 1 | `src/transit_lakehouse/gold/dbt/models/staging/stg_rt_last_prediction.sql:16`; `src/transit_lakehouse/gold/dbt/models/marts/fct_trip_outcome.sql:81` | **Delay-only train predictions become zero stops remaining.** `raw_predicted_at` uses absolute arrival/departure times only. When both are null, every comparison in `stops_ahead` is null, so its count is zero; `least(...)` then makes the trip `ran`. | A covered train disappearing early with ten stops remaining can be judged finished, suppressing a vanished trip. The scheduled train fixture supplies absolute times (`tests/test_gold_trains.py:107`), unlike the delay-only case described by D-059. | Reconstruct prediction times from the dated timetable and reconstructed delays. Preserve unknown remaining-stop counts rather than interpreting missing times as passed stops. Test an early disappearance with delay-only predictions. |
| 2 | `src/transit_lakehouse/gold/dbt/models/staging/stg_service_day.sql:43` | **Undated trains never participate in timetable-version selection.** The scoring input explicitly excludes null `start_date`; train dating happens downstream, after the version is selected. | If a same-day publish fixes train trips while other modes are unchanged, its train matches cannot improve its score. The tie selects the earlier version, creating unmatched train runs and potentially false ghosts from the old timetable. | Include undated train sightings in candidate scoring using bounded timetable/run matching, without depending on the already-selected version. Add a train-only timetable-republish case. |
| 3 | `src/transit_lakehouse/gold/dbt/macros/helpers.sql:48`; `src/transit_lakehouse/gold/dbt/models/products/fct_ghost_trip.sql:15` | **A rebuild producing zero rows for a day does not clear that day.** `delete+insert` deletes keys appearing in the incoming result; an empty result supplies no service-date key. | If a corrected build removes the last ghost or bunching event, the old rows survive and remain publishable. Empty quality results can likewise retain obsolete evidence. The per-day test rebuilds unchanged inputs and compares counts (`tests/test_gold_per_day.py:85`), so it misses this. | Transactionally delete the explicitly requested window independently of incoming rows, then insert its replacement. Test transitions from populated to empty results. |
| 4 | `src/transit_lakehouse/gold/gate.py:195`; `src/transit_lakehouse/gold/gate.py:624`; `src/transit_lakehouse/worker/__main__.py:231` | **Missing feeds can disappear from gate requirements.** Gold derives expected modes from the windowed `bronze.snapshot` view and removes checks for other modes. Worker latency accepts any nonempty set of returned feeds whose measured latency passes. | A train feed absent throughout the latest gold window is no longer required, including when judging historical days. Similarly, one healthy feed can make the latency command succeed while other configured feeds have no rows. | Establish required feeds/modes independently from observed output, using configuration or persisted deployment metadata. Emit explicit failures for missing required populations. |
| 5 | `src/transit_lakehouse/gold/__main__.py:119`; `src/transit_lakehouse/gold/dq.py:63` | **A failed dbt invocation can re-record an old successful artifact as fresh evidence.** The wrapper imports any existing `run_results.json`; `dq.record` assigns the current time and requested window without validating the invocation. | A failure before artifact replacement, such as a parsing failure, can make yesterday’s successful nodes appear to cover today’s attempted build. The gate can accept those rows against stale gold tables. | Validate artifact invocation identity and creation time, or consume the current runner result directly. Record invocation-level failures when no fresh artifact exists. |
| 6 | `src/transit_lakehouse/gold/dbt/models/quality/dq_trip_left.sql:15`; `src/transit_lakehouse/gold/dbt/models/quality/dq_trip_left.sql:44` | **Mass removals are divided by service day before testing the snapshot-wide threshold.** Each day’s removal count is divided by the previous snapshot’s total entities. | A bus snapshot removing all 100 trips, split equally across two service days, yields two 50% shares. Neither exceeds 50%, so removing the entire feed passes the burst check. | Compute the removal share across the whole feed/snapshot first, then attribute the detected burst to affected service days. Test a midnight snapshot spanning two days. |
| 7 | `src/transit_lakehouse/gold/dbt/models/staging/stg_capture_window.sql:15`; `src/transit_lakehouse/collector/poller.py:219` | **Gold measures capture from changed payloads rather than successful polls.** Unchanged polls create manifest records but no raw file or bronze snapshot. | A successfully polled empty feed frozen for more than 120 seconds becomes a gold coverage gap. Trips whose grace overlaps that period become `not_judged`, potentially failing the capture gate despite complete collection—the overnight situation documented in I-22. | Build coverage from poll evidence linked to readable payloads, including unchanged successes. Keep freshness and actual collection failures distinct. |
| 8 | `src/transit_lakehouse/gold/views.py:122`; `src/transit_lakehouse/gold/__main__.py:185`; `src/transit_lakehouse/gold/handcheck.py:300` | **Per-day view pruning drops still-active alert versions.** Both alert history and scope are filtered by their emission date, although unchanged alerts can remain active for days. | An alert emitted before D−1 and still valid on D vanishes from the hand-check evidence. An explained cancellation can consequently receive `consistent_ghost`, affecting the Phase 3 review. | Include alert state valid at the window’s start and subsequent changes, together with its scope rows; alternatively retain unpruned alert-history views for this query. |
| 9 | `src/transit_lakehouse/worker/runner.py:125`; `src/transit_lakehouse/worker/latency.py:63` | **Fetch-to-commit latency stops before commits begin.** Every bronze row receives one timestamp before the table commit loop, and that timestamp is the latency endpoint. | Commit duration is excluded. If bronze commits and silver fails, the snapshot still has an apparently successful latency measurement even though its silver rows arrive much later. This can falsely satisfy the 60-second gate. | Measure durable completion of the relevant table writes, including recovery after partial commits. Keep batch-start timing separately if useful. |
| 10 | `src/transit_lakehouse/worker/replay.py:365`; `src/transit_lakehouse/worker/__main__.py:110`; `src/transit_lakehouse/worker/runner.py:150` | **Recovery advances watermarks across unavailable history.** Replay skips missing hour archives and returns success; live restart proceeds unseeded when its watermark file has been pruned. Both then commit later files. | A delayed archive upload or worker outage beyond local retention leaves holes in silver history. Later ordinary replay starts at the advanced watermark, so it cannot fill those holes; an absent seed also loses removal transitions. | Require evidence that skipped hours were genuinely empty. Otherwise stop before advancing, restore archived history and a readable seed, and return failure for unresolved gaps. |
| 11 | `src/transit_lakehouse/worker/decode.py:231`; `src/transit_lakehouse/worker/runner.py:211` | **Corrupt DEFLATE data escapes the gzip error handler.** `gzip.decompress` can raise `zlib.error`, which is not caught. An offline probe against the current function confirmed this. | The worker retries the same file without advancing its watermark, repeatedly aborting the pass and delaying subsequent feeds. The corruption test uses `b"not gzip"` (`tests/test_worker.py:288`), which exercises a different exception. | Catch `zlib.error` and emit the D-049 `read_error` bronze row while retaining the previous readable baseline. Test a valid gzip header with corrupt compressed content. |
| 12 | `src/transit_lakehouse/collector/poller.py:162`; `src/transit_lakehouse/collector/poller.py:164`; `src/transit_lakehouse/collector/poller.py:188` | **HTTP error text can persist the API key in the manifest.** Exception strings, response text and retained headers are stored without sanitization. A malformed Authorization value can appear verbatim in `LocalProtocolError`; an offline canary probe confirmed the credential fragments reach `PollRecord.error`. | A key containing an internal newline passes configuration’s `.strip()` handling and can leak through the error path into retained and offloaded manifests. No real credential was accessed during verification. | Reject invalid key characters without echoing their value. Store sanitized error details, suppress header-value protocol errors, and test redaction of raw and escaped credential representations. |

#### Minor

| # | File:line | Finding | Why it matters | Suggested fix |
|---|---|---|---|---|
| 13 | `tests/test_gold_gate.py:208` | **Trip-left gate tests execute a copied SQL implementation.** `retrip()` constructs `dq_trip_left` independently instead of exercising the production dbt model. | Production SQL can regress while these tests remain green; the duplicate also embeds thresholds and the train exemption separately. | Execute the rendered production model against the fixture, with at least one integration test covering cross-service-day removals and configured exemptions. |

### Decisions to revisit

- **D-047 / D-059:** Train support remains incomplete: delay-only predictions can imply completion, and undated train sightings cannot influence timetable selection. Findings 1–2 undermine train judgement despite passing existing fixtures.
- **D-060:** “Replace the days in the window” needs explicit deletion when results become empty. Window pruning also needs validity-aware handling for type-2 alert history, rather than emission-date filtering.
- **D-039 / D-057:** Required modes must survive missing input, build evidence must identify the actual invocation, and mass-ending checks must operate at feed/snapshot scope before daily aggregation.
- **D-007 / D-035 / D-055:** Reconcile successful-poll capture with gold’s changed-file coverage. The current implementation treats a captured, unchanged empty feed as an observation outage.
- **D-027 / D-049 / D-056:** The promised restart/replay behaviour needs explicit failure or recovery when history is unavailable. Logging a missing seed or archive while advancing the watermark does not preserve a complete, replay-identical history.
- **D-061:** The stated SLA is fetch to committed row; the implementation measures fetch to the start of commits. Reassess gate evidence using completed writes and every required feed.
- **D-001:** Secret protection must cover persisted exception and response diagnostics as well as request construction.
## B. Review of the merged and open PRs

### Verdict

Request changes before merging #47 and #56: windowed publication can use the wrong stop locations, and the Phase 1 pass does not measure the required commit-completion latency. The merged changes also contain gold correctness and worker reliability defects; no textual merge conflicts were found between #47 and current main. Review was read-only, using code inspection and small in-memory reproductions; full integration tests were unavailable because runtime dependencies are missing.

### Findings

Citations use `origin/main`, except findings explicitly referencing the #47 or #56 heads.

#### Critical

None.

#### Important

| # | File:line | Finding | Why it matters | Suggested fix |
|---|---|---|---|---|
| 1 | `src/transit_lakehouse/gold/dbt/macros/helpers.sql:48`; `src/transit_lakehouse/gold/dbt/models/products/fct_ghost_trip.sql:12` | **Other (#52): rebuilding a day to zero events retains its previous events.** `delete+insert` deletes only service dates present in the replacement result. | If a correction removes the last ghost or bunching event for a day, the empty result leaves obsolete events published indefinitely. Confirmed against dbt’s deletion macro and an in-memory reproduction. | Delete the requested service-date range independently of replacement rows, in the replacement transaction. Test nonempty-to-empty rebuilds. |
| 2 | `src/transit_lakehouse/gold/__main__.py:155`; `src/transit_lakehouse/gold/gate.py:195`; `src/transit_lakehouse/gold/gate.py:624` | **Other (#52): per-day views can remove an absent mode from the gate’s expected set.** Expected modes still come from `bronze.snapshot`, now restricted to two UTC dates. | A train feed absent throughout that window disappears from the expected modes; its scheduled trips are also excluded, and mode-specific checks are filtered out. The remaining modes can produce a green gate despite the outage. | Determine expected modes from configuration or persistent inventory independent of the current read window. Test a previously present mode disappearing entirely. |
| 3 | `src/transit_lakehouse/gold/gate.py:311`; `src/transit_lakehouse/gold/dbt/models/quality/dq_stop_arrival.sql:13` | **Other (#52): zero timetable-agreement samples fail instead of receiving D-059’s small-sample warning.** Null shares are excluded from `small`, then fail as “no value.” | A train day containing only delay predictions produces zero checked schedules and a null share. This fails although 1–99 samples warn. Executing the check with a present zero-sample row confirmed the failure. | Handle present rows with insufficient samples before checking null shares; preserve failure for genuinely missing mode rows. |
| 4 | `src/transit_lakehouse/worker/latency.py:63`; `src/transit_lakehouse/worker/runner.py:126`; `docs/reports/phase1-gate-pass-20261129.md:124` **(#56)** | **#53 / #56: the latency gate measures the timestamp before commits, not commit completion.** R1-03 acknowledges the omission but nevertheless declares the required gate passed. | Serialization, file writing and subsequent silver commits are excluded. A reported latency below 60 seconds can exceed the SLA when rows become available; the reported headroom does not establish a measured upper bound. | Record completion of all relevant table commits, or establish a conservative measured bound. Recalculate the gate evidence before recording an unconditional pass. |
| 5 | `src/transit_lakehouse/worker/__main__.py:231`; `src/transit_lakehouse/worker/latency.py:66` | **#53: the latency command passes when only a subset of feeds has measurements.** It checks returned groups without validating expected feeds or missing ingestion. | One healthy feed can yield exit 0 while another feed has no rows; null ingestion timestamps are silently excluded too. R1-03 lists all eleven feeds, so this alone does not invalidate that particular report. | Reconcile measurements with expected feeds and landed files. Explicitly distinguish legitimate unchanged feeds from missing ingestion, and reject incomplete evidence. |
| 6 | `src/transit_lakehouse/worker/compact.py:166`; `src/transit_lakehouse/worker/compact.py:175`; `src/transit_lakehouse/worker/runner.py:220` | **#55: the compaction budget can prevent all forward progress.** Planning consumes the budget before the first group, and every subsequent pass repeats planning from scratch. | Once planning/setup exceeds 15 seconds, no group runs and `done` stays false; expiry is consequently never reached. An in-memory execution of the actual function with 16-second planning reproduced repeated zero-progress passes. | Preserve progress across passes or guarantee one group can complete. Schedule expiry independently so compaction cannot indefinitely suppress it. |
| 7 | `scripts/bench/run_day.sh:54`; `scripts/bench/run_day.sh:62`; `scripts/bench/run_day.sh:92` | **#48: rerunning the benchmark resets Kafka but retains Spark checkpoints and outputs.** Every invocation reuses `paced` and `flat` while deleting Redpanda’s volume. | Retries or another benchmark date combine old checkpoint offsets with newly zero-based logs, causing data-loss errors or skipped input. Metrics and lakehouse contents also mix runs. | Use fresh invocation-specific directories throughout, or refuse existing state before resetting the broker. |
| 8 | `src/transit_lakehouse/gold/publish.py:144` **(#47)** | **#47: windowed hotspots obtain stop metadata from the whole-history mart.** Names and coordinates are grouped only by `stop_id`. | If a stop moves between timetable versions, publishing the earlier day attaches the later location to the earlier counts. This loses the version-aware behavior already implemented in the gold mart. | Select timetable versions from the publication window per aggregate cell, then join `silver.timetable_stop`. Add a two-version publication test. |

#### Minor

| # | File:line | Finding | Why it matters | Suggested fix |
|---|---|---|---|---|
| 9 | `scripts/bench/run_day.sh:70`; `scripts/bench/run_day.sh:75` | **#48: producer failure bypasses stream diagnostics and cleanup.** Under `set -euo pipefail`, the failed producer pipeline exits before log capture and watcher cleanup. | When the watcher kills the producer after a Spark crash, the promised stream log is never collected and the producer’s exit obscures the underlying failure. | Capture the pipeline status explicitly; always collect stream status/logs and clean up before returning failure. |
| 10 | `dashboard/pages/index.md:25`; `dashboard/pages/about.md:57` **(#47)** | **#47: coverage labels still say Sydney Trains are not judged.** | D-059 train judging is already present in this branch, so the public explanation contradicts the data. | Update the labels to describe implemented train coverage and timing limitations. |

### Merge blockers

**Blocks PR #47**

- Finding **8**.

Before merge: preserve timetable-version-specific stop metadata in windowed publication and verify it with two versions.

**Blocks PR #56**

- Finding **4**.

Before merge: provide commit-completion latency evidence, or retain a qualified/pending gate verdict until that evidence exists.