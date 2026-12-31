# Codex review of PR #147 (presentation deck v119), 31 Dec 2026

Codex CLI 0.163.0, model gpt-6.1-sol, reasoning effort medium, read-only
sandbox, approval never, run on Mike's Mac on 31 Dec 2026 in a clean
worktree at c09df7c. One run over `1fa02fe..c09df7c`. Mike asked for it
after merging the pull request.

Nothing Critical or High: one Medium and three Low. Claude checked each
finding against the files it cites; all four hold. All are fixed in deck
v120.

## What happened to each finding

| # | Level | Finding | Outcome |
|---|---|---|---|
| 1 | Medium | Slide 18 puts "1 bus gap in 20" in the afternoon peak beside "490,857 trips checked over 11 days". The 4.9% is weekdays only, at 4 and 5 pm, 29 Nov to 12 Dec | Fixed: slide 18 gives the days, hours and dates. Slide 6's takeaway now says weekday too |
| 2 | Low | `claims-register.md`, `DESIGN.project.md` and `sources.md` still open with a November evidence cutoff, one saying nothing is measured yet | Fixed: they give the current evidence dates and mark November as the start |
| 3 | Low | Old slide numbers in `sources.md` (40-41, 19-20) and slide 7's notes (20, 21) | Fixed: 33, 9 and 29, 6 and 7. Links and numbers on the slides were already right |
| 4 | Low | `QA.md` names a working-folder path | Fixed, with a second one in `claims-register.md` and the local paths in `2026-12-02-codex-design-study.md`. No secrets were involved, so the git history stays as it is |

## No finding

The other closing-slide numbers, the 16 main and appendix pairs, the agenda
and contents rows, all 116 PDF links, the new layout file and figure script,
and the kit versions. No credentials, emails, account ids or kit code, and
nothing says the project has already launched.

## Not covered

How the slides look, text inside images, image metadata, whether outside
websites load, a rebuild with the private kit, or the measurements
themselves.
