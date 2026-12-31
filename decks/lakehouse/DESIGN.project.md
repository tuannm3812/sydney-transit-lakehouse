# Project design and provenance

*Current rule set, rewritten in place (17 Nov 2026, after the kit 0.5.0 batches).*

Audience: Mike (owner) and, later, portfolio readers and hiring managers. Reading deck, no presenter required.
Purpose: a **living** project deck that tracks the Sydney Transport Live Lakehouse from plan to launch and holds the brainstorm backlog.

Evidence: measured results to 28 December 2026, mainly the final report R4-01 and docs/reports/content-check-20261228.md. The deck started on 17 November from repo commit 6bf0af2 and the plan of 16 Nov; plan numbers are labelled as plan. See claims-register.md.

Kit: uts-deck-kit **0.15.0** (tag v0.15.0, 9a96694) with one patch, and the deck-kit engine 9d4f1ea (v119, 31 Dec 2026; 0.5.0 before that). Commits, file hashes and the patch's changes are in kit-pin.json.

Check run (all must report 0): `build.py`, `export_pdf.py`, `check_deck.py`, `audit_layout.py`, `check_markers.py`. `check_layout.py`, `check_references.py` and `check_public.py` run as well; their open questions are answered in QA.md.

## Rules for this deck

- **Sources on the page are external.** Each slide's Source links to the public repo at a pinned commit (`blob/6bf0af2/...`), a TfNSW page or a paper. The private plan is cited by section with the repo brief as its public link. sources.md and claims-register.md hold provenance and are never linked from a page.
- **Say it once.** A takeaway appears only when it adds an implication or action the title does not state.
- **Prose cells, not "a; b".** Comparison rows are about 33 pt tall, so list cells don't fit; write a short sentence with commas instead.
- **Markers sit in empty space** next to what they point at, never on a line, chip or box edge (`check_markers.py`).
- **Captions only when they add insight** (Mike, 18 Nov). Otherwise leave `caption` empty so the figure takes the bottom band (local kit patch, kit-patch/figure-uses-caption-band.diff).
- **Source and Note on the face only for external datasets** (Mike, 18 Nov). Photos, logos and icons are credited in sources.md and notes, never on the face.
- **Legends are one clean row above the figure**; figures fill the canvas with larger text rather than shrinking to fit.
- **Timelines:** cards from the same period share a row; the axis keeps real dates within a period and marks compressed gaps with a break.
- **Data colours** (Mike, 18 Nov): transport modes use TfNSW-style mode colours; every other data encoding in charts and figures uses Viridis (kit rule). Diagrams, cards and the cover motif keep palette A. One source: `scripts/colours.py`.
- Cross-references use `{p:slide-id}`. The agenda lists Sources as endmatter.

## Glossary

| Name | Meaning | Colour |
|---|---|---|
| Overview, Context, Results, Design, Next | Chapters (v117) | slate, blue, teal, plum, ochre |
| Vehicle positions, trip updates, alerts, timetable | The feeds in data figures | Viridis #3B528B, #21918C, #5EC962, #440154 (scripts/colours.py) |
| Bus, Trains, Metro, Light rail, Ferries | Transport modes, shown as the official TfNSW mode symbols (assets/project/tfnsw, colours.mode_badge; planned modes faded) | TfNSW #00B5EF, #F6891F, #00959A, #EE343F, #5AB031, sampled from the symbols (scripts/colours.py) |
| The original 6 feeds | Bus, Sydney Trains and Metro positions and trip updates (D-004) | — |
| 8 feeds | The 6 plus static GTFS and Service Alerts (D-019) | — |
| Gate | Phase exit test; Phase 0 = 7 days at 99% capture plus confirmed quota | — |
| MVP angles | Ghost buses, bunching radar, replay, ask the network (angles 1, 2, 8, 4) | filled teal chips |

Structure borrowed from the references: Active Fire opening sequence (split cover, chapter agenda, one-page summary) and paired figure/interpretation; Project 15 chapter mapping and status discipline; BDE assignment 3 "follow one record" worked example.

Assets: `cover-network.png` and `cover-motif.svg` are original artwork for this deck. `architecture-wide.png`, `phased-plan-wide.png`, `poll-timeline.png`, `deploy-gate.png` and `angle-map.png` are drawn by the scripts in `scripts/`; the plan's original figures are kept beside them.

## How to update (living deck)

- At each gate review: rerun `scripts/fig_phases.py` (status chips), edit `phase0` (rename it for the current phase), and update status dates in subtitles and sources. Move the repo commit in source links to the new head.
- Decisions: update the `decisions` and `findings` rows and the decision count, mirroring the repo's docs/3_decisions.md.
- Ideas: add to the angle map or `questions` first; promote an idea only by moving it into a phase.
- Register any new number in claims-register.md, then run the full check run.

## Status and phase colours (18 Nov, Mike asked what they mean)
- Teal #2E6B66: done. Ochre #896521: pending or in progress (also the Tracker chapter colour). Red #B23A2E: risk.
- Phase plans: blue #32658A marks the current or next phase (matches the phase-plan figure); grey marks later phases.
- Lakehouse layers keep metal colours wherever they appear as a part: bronze #9C6430, silver #7A858F, gold #A27C10.
- Every figure that uses these colours states the key on its face (legend row on top).
