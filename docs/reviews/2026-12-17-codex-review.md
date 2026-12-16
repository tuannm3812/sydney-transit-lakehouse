# Codex review of PR #105 (tools deck v3), 17 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol, reasoning effort medium, read-only
sandbox, approval never, run on Mike's Mac on 17 Dec 2026 (Sydney) in its own
worktree. Mike asked for it ("should we have codex review?"). Scope:
`origin/main...74249ca`, 26 files: decks/tools (build.py, tools.json,
case-strathfield.json, assets, built PDF), docs/queries/WALKTHROUGH.md and
docs/queries/img. Focus: build.py bugs and escaping, the case-study numbers
against WALKTHROUGH.md, the SQL and the collector output in
assets/terminal/case, the screenshot links, and secrets in assets. The five
slide fixes of a7e9bb3 and 74249ca were checked, not re-reported. Nothing
Critical or High. Claude checked each finding against the files and the PDF.

## Findings

| Severity | File | Finding | Check | What happened |
|---|---|---|---|---|
| Medium | decks/tools/build.py, case-strathfield.json | Slide 35's run command cannot be followed as shown. `python -` reads a script from standard input, so there is no `>>>` prompt; `import duckdb` is missing; the `set variable` and `.read` lines below it are DuckDB CLI commands that Python does not run; and the container mounts only `data/`, so `docs/queries` is not inside it. The 16 Dec captures ran a script that streamed the SQL in from the Mac. | Confirmed: build.py s_run (the `>>>` lines), case-strathfield.json run.code | Fixed: the command now pipes a script (`- < steps.py`) and a comment says what it does (import duckdb, open gold read-only at 300 MB and 1 thread, send each step's set lines and SQL text to `con.sql()`); the CLI block is labelled as the steps typed in the DuckDB CLI on a copy of gold. |
| Medium | decks/tools/build.py | Slide 35's code block runs past the footer: the last `.read docs/queries/04_alerts_at_the_time.sql` line sits on the footer rule in the committed PDF. | Confirmed: output/tools-deck.pdf page 35, rendered | Fixed: smaller code size on that block; overflow check over every terminal and code block reports none. |
| Low | decks/tools/case-strathfield.json | The step-2 `table` (no longer drawn; the slide uses assets/terminal/case/01.txt) still holds the superseded `left_at` times, such as 22:46 → 22:45 and 22:52 → 22:51. The 16 Dec capture has `left_at` empty on every row from 22:45, and WALKTHROUGH.md now says so. | Confirmed: case-strathfield.json lines 59 to 90; case/01.txt line 3 | Fixed: every unused `table`/`tables` field removed from case-strathfield.json; the slides read only the captures. |

## Checked and fine

HTML escaping of JSON and text values; the build with and without Pygments;
the case-study counts, platforms, lines and gaps on the slides against
WALKTHROUGH.md and the five captures; the screenshot links and captions in
WALKTHROUGH.md; no secret, IP, account or instance ID in the new assets;
tools.json claims against the repo. The five fixes hold: slide 34's step 01
wording, slide 38's panels split between queries with the BMT and CCN note,
and the larger terminal text on slides 41 and 42.
