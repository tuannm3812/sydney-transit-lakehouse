# Presentation delivery checklist

Deck and review date __________

Requested outputs and delivery location __________

Kit and engine revisions used __________

Final PDF SHA-256 from output/qa-report.json __________

Tick a step after recording evidence. For a partial delivery or an inapplicable check, record the reason and what the recipient can rely on. Keep prior reviews when revising a deck.

- [ ] **Scope.** Record the audience, objective, duration or reading context, and deliverables in slide-brief.md.
- [ ] **Project.** Confirm the intended pins and local overrides. Identify the baseline for an existing deck.
- [ ] **Evidence.** Record source locators, cutoff, substantive numeric claims, units and limitations. Check asset credits and affiliation where applicable.
- [ ] **Authoring.** Review the reader question, supported message, layout, exact copy, source and presenter notes for each slide. Check that overview point count follows the message, optional next/takeaway blocks add distinct value, and sources/notes/legends have separate roles. Verify bold Source:/Note: labels and matching figure/chart superscripts placed after Note:, equal 20 pt overview gaps, appropriate 40/52 pt horizontal takeaways and actual encoding keys above figures/charts. For an actual project, replace cover/deck-title placeholders and copied sample labels; confirm subject/work label, title and subtitle have distinct roles. In worked examples, verify the input, rule, result, source-note mapping and evidence scope.
- [ ] **Build and export.** Run build, export and final PDF check in order. Record the page count, report locations and PDF hash.
- [ ] **Visual and content review.** List reviewed pages and any corrections. Check palette A section/theme mappings and the independent Viridis data scales. Verify each agenda row against the actual section and its first and last pages in the exported PDF. Check the whole story and inspect all new or changed pages at presentation size.
- [ ] **HTML and sources.** Exercise navigation, notes, source links and PDF download from the delivery copy. Record which files or links were checked.
- [ ] **Handoff.** Open the requested deliverables. Record paths, companion files, outstanding checks and their impact.

See the [agent workflow](https://github.com/tuannm3812/uts-deck-kit/blob/main/AGENT-WORKFLOW.md) in the private kit for the decision paths and commands.

## Review, 16 November 2026 (Claude)

- build.py, export_pdf.py and check_deck.py all pass; check reports no problems (24 pages).
- Every page inspected at full size in the rendered PDF. Architecture and phase-plan figures were redrawn landscape after the originals rendered too small to read.
- Not checked: HTML keyboard navigation and notes toggling in a browser by hand; links resolve by URL only (not opened).

## Update, 17 November 2026 (Claude)

- Added Phase 0 direction: `direction`, `findings` and `volume` slides; updated summary, quota, architecture subtitle, cost, gates, phase0, decisions, risks, questions and close from repo D-004 to D-018, STATUS.md and the Phase 0 direction notes. 27 pages.
- build, export and check pass with no problems; changed pages inspected at full size.
- 17 Nov, later: added `deploy` (full-width gated-rollout diagram, original drawing) and `deploy-adds` (D-019). No probe or capture numbers shown; Mike runs the deploy. 29 pages; checks pass.

## 17 Nov 2026: refine by batches (1–4) and full-deck pass
- Batches: 1 Overview/Context, 2 Design, 3 Tracker (gates and direction folded into the phase figure with status chips), 4 Ideas (angle map figure, borrowed practices as a comparison, open-questions title fixed to "six stay open").
- Full pass: 27 slides rendered as a contact sheet; no overflow or clipping seen; `check_deck.py` problems: [].

## 17 Nov 2026 (evening): kit 0.5.0 migration and refine by batches
- Kit: uts-deck-kit 0.5.0 (v0.5.0, c688f76, clean); engine 16d5ddf with uncommitted poster.py and skill docs on the owner's Mac (not used by slides). Pin updated.
- Batch 0: new audits adopted (`audit_layout.py`, `check_markers.py`). Fixed 24 internal-source findings by linking page sources to the public repo at 6bf0af2 and public TfNSW/paper pages; moved 4 crowded markers (p4, p9).
- Batch 1: agenda Sources endmatter; summary and quota updated to 8 feeds, 27,364 calls/day, 46% (D-019); cells rewritten as prose.
- Batch 2: quality row for D-020; cost note made consistent with USD 28 a month.
- Batch 3: D-020 finding, 20 decisions, PR #1 ask, deploy marked as done.
- Batch 4: four answered questions, D-020 in borrowed and next steps.
- DESIGN.project.md rewritten as one rule set with a glossary.
- Check run: build, export, check_deck problems [], audit_layout 0 findings, check_markers 0 findings. All 27 pages viewed as contact sheets.

## 17 Nov 2026: Mike's review of slides 1–4
- Cover: identity uts (UTS logo), label "94693 Big Data Engineering | Portfolio project", affiliation and date lines removed, real photo (QVB buses, CC BY-SA 4.0) with credit. NSW/TfNSW logo not added: third-party mark on a personal project could imply endorsement.
- Agenda: Sources endmatter removed; illustration strip added (kit patch, opt-in `illustration`).
- Footer: title only.
- Summary: a small figure in each card (kit patch, opt-in finding `figure`); drawn by scripts/fig_summary.py.
- Live data: Metro platform photo (CC0) composited left of the timeline; decision IDs removed from the face; schematic caveat moved to a ¹ Note.
- Check run: all five checks 0 findings.

- 17 Nov, cover v3: label = subject code only; title set on two lines; new subtitle; TD School, UTS and November 2026; photo credits moved from the cover to the Sources slide (developer guide link dropped to keep 8 entries).

- 17 Nov: slide 3 replay arrow redrawn, status bold. Slide 4 photo removed (Mike chose a separate problem slide). New slide 4 "On the street": 3 Commons photos (bunching, waiting, only-now board) with markers; new appendix page Photo credits. 29 slides; all checks 0.

- 17 Nov 22:00: street slide: no caption credit or Source line (source_in_notes); photos cropped taller (0.9) to fill the frame; a Data line above each photo names the feed behind it.

- 17 Nov 22:40: street photos get colour-coded data strips with icons (feed colours); superscript ¹ Note added; caption explains strip colours. TfNSW logo declined (endorsement risk); data attribution offered instead.

- 17 Nov 23:00 batch 2: street panels get stat lines (5,760 snapshots/day, 83%, every poll kept). Quota: D-ids off the face. Audiences: cards with icons (research_summary). Skills: skills-by-phase map (full_width_figure, scripts/fig_context.py).

## 17 Nov 2026, Design batch and quota rework (Mike: compact insights, no big empty charts, tech logos)

- Quota (6): chart replaced by `quota-budget.png` (stacked daily budget, room for light rail and ferries, all-7-modes overflow, per-second 429 strip) with three insights; source moved to notes.
- Architecture (10): redrawn by `scripts/fig_arch.py` with official logos (Python, AWS, Redpanda, Spark, Iceberg, dbt, DuckDB), live vs planned borders, one stat chip per layer, replay band.
- Stack (13): comparison table replaced by `stack-cards.png` (`fig_stack.py`), six logo cards with choice, struck alternative and reason; three insights.
- Cost (14): 3-bar chart replaced by `cost-runway.png` (`fig_cost.py`): monthly split, credit runway to early March 2027, Phase 1 host comparison.
- Quality (12): source moved to notes. Worked (11) unchanged.
- Numbers registered (quota budget, architecture, stack, cost rows). Check run: 0 findings on all five steps.

## 17 Nov 2026, Mike's review of slides 5–10

- 5: feed icon tiles (Material Symbols) in the left label column of `poll-timeline.png`.
- 6: mode icons, filled for bus, trains, metro (in use) and outlined for light rail and ferries (next).
- 7: `evidence` list replaced by `prior-work.png` (`fig_prior.py`), two timelines styled on the P15 related-work slide; new sources verified live (GTFS-realtime 22 Aug 2011, TransitMatters 11 Aug 2020, Cal-ITP docs).
- 8: real photos on all four stakeholder cards (icons removed). Three reuse the street photos; a dedicated press photo (NSW Parliament House) is pending because Wikimedia returned 429 for every download.
- 9: skills grid replaced by `milestones.png` (`fig_milestones.py`): one week axis, phase bands with gates, lanes by work type, skill tags, status legend, "We are here, 17 Nov". "Large dots" wording removed; subtitle rewritten.
- 10: architecture adds category headers with icons, an orchestration band and a quality and monitoring band; geometry compressed so the figure fills the column.
- Check run: 0 findings on all five steps.

## 17 Nov 2026, Mike's second review of slides 5–10

- 5: added a "Snapshots a day, per feed" column (5,760 / 2,880 / 1,440 / 4 checks); markers rescaled to the wider figure.
- 6: four KPI tiles above the chart (60,000 quota, 46% in use, 0 limit hits, 1 request a second).
- 7: vertical timeline (`fig_prior.py`) with country flags (flag-icons, MIT), big dots for public standards/archives, small dots for research, a tick for what each solved and a cross for its limit.
- 8: research_summary cards replaced by `audience-map.png` (`fig_audience.py`): a gold hub, four audiences, labelled spokes and dashed cross-links. Reused street photos removed; icon tiles stand in until new Commons photos download (Wikimedia still returning 429). Hiring card uses the new CC0 laptop photo.
- 9: retitled for hiring managers and portfolio readers; each milestone carries checkbox tool tags (ticked = running in the repo).
- 10: storage and transform columns now show bronze, silver and gold medallion tiles.
- Padding pass: source-box and gold-tile text shortened so nothing touches an edge; milestone chips given 8 px bottom padding.
- Check run: 0 findings on all five steps.

## 18 Nov 2026 (00:10 Sydney), slide 7 restyled on the harness deck

- Mike asked to learn from the AI agent harness deck: rebuilt `prior-work.png` as a horizontal node timeline with full-width cards (styled on that deck's revisions page), SOLVED and LIMIT rows, and the harness deck's own yes/no icons (`assets/icons/status-yes.png`, `status-no.png`, Material Symbols, #1F7A4F and #B3261E).
- Layout changed to full_width_figure so the cards are larger; the "Chronology shows context" caption removed.
- Check run: 0 findings.

## 18 Nov: slides 7 to 9 fill the canvas (Mike's review)
- Slide 7 back to figure plus takeaway: vertical timeline on a to-scale year axis (one tick a year), Worldwide and Sydney lanes, gap callout and TfNSW Open Data proposal as the takeaway. Sydney precedents checked live: Xian et al. 2020 to 2022 (ends June 2022), TfNSW historical API (buses 5 days of 2021), GTFS-Observations (14 days raw). No continuous public bus archive after 2022 found.
- Slide 8 audience map redrawn at the figure box ratio (2.18) with no figure title: four columns (asks, gets, view), cross-link chips, lakehouse strip. "Hiring managers are the real audience" line replaced by an annotation on what they judge. New Commons photos still blocked (HTTP 429), so icon tiles remain.
- Slide 9 subtitle removed so the milestone map takes the taller box; redrawn at 2.97 with larger text; insight moved to the caption.
- Build: check_deck, audit_layout and check_markers all 0.

## 18 Nov (late): slide 7 in the harness deck's timeline style
- Prior work redrawn like the harness deck's landscape timeline: period labels and axis on the left, same-period works on one row, colour by stream (standards and archives, research, Sydney records, this project), key work filled, flags top right, tick and cross per card. Gap and TfNSW proposal sit in the last row beside this project.
- Build: check_deck, audit_layout and check_markers all 0.
- Slide 8: every card now has the same rows (asks in two lines, gets in two lines, measures, view). Commons still returns 429, so no new stakeholder photos.
- Slide 9: "Week 1 of 8" caption replaced with the gate rule.
- Slide 10: figure title removed; architecture redrawn taller (ratio 2.18) with phase labels per column and a replay and recovery band; caption explains solid versus dashed boxes.

## 18 Nov (later): slide 7 on a to-scale axis, no caption
- Mike approved removing the caption to use the bottom band. Local patch in the cloud kit copy only (uts_kit/layouts.py: figure_evidence and full_width_figure extend to y 468 when the slide has no caption and no face source). Mike's kit repo is unchanged, so a Mac build needs the same patch. Original saved as scratchpad/layouts.orig.py.
- Prior work redrawn on a year axis drawn to scale (2011 to 2026), each card at its date, same-period work side by side, key in the empty top-right corner, gap callout in the 2014 to 2019 space.
- Build: check_deck, audit_layout and check_markers all 0.

## 18 Nov (night): slide 7 aligned rows
- Cards aligned in period rows; axis dots at real dates within each period, breaks between periods; legend one row on top. Gap callout kept in the last row (space allows). Deck rules for captions, face sources and legends added to DESIGN.project.md.
- Build: all checks 0.
- 18 Nov 1 am: gap card redrawn as a Sydney bus coverage strip (Xian data 2020 to 2022, TfNSW 5 bus days, hatched 4.4-year gap, this project from 17 Nov 2026) with a red proposal pill matching the card. 4.4 years registered. All checks 0.

## 18 Nov: slides 8 to 14 against the new face rules
- Captions removed where they only restated the figure (8, 9, 10, 13, 14); figures redrawn to the taller box: audience 2200x1219, milestones 2464x1000, architecture 1830x1014, stack 1806x1000 (key row, phase and skill chips), cost 1800x816.
- Decision IDs removed from slide 12 subtitle and row and the slide 14 note. Worked example (11) keeps its two plan sources: the kit's worked_example layout requires 1 to 2 linked sources.
- Tracker slides 15 to 22: decision IDs removed from faces and repo sources moved to notes (rule-only pass; redesign pending review).
- Build: all checks 0.

## Round, 18 Nov (second pass on 7 to 14)
- 7: proposal pill INK (red reserved for this project and the gap).
- 9: legend moved to a top-right strip; tags 20 px under 29 px lane labels.
- 10: bands moved down (642/774/906), longer tap lines.
- 11: worked_example replaced by figure_evidence bronze/silver/gold flow (fig_worked.py); sources moved to notes.
- 12: comparison replaced by SLA cards with bullet bars (fig_quality.py); claims registered.
- 13: strength tick and limit cross per tool.
- 8: other three audience photos still blocked (Commons API 429). Build: 0 / 0 / 0.

## 18 Nov: appendix (Mike chose "Move 5 slides")
- cost, deploy, deploy-adds, decisions, borrowed moved after the close with header_style appendix; agenda entries trimmed (Stack; Risks). Main deck now slides 1 to 22. Build 0 / 0 / 0.

## 18 Nov: slide 7 axis, slide 8 photos
- 7: gap card tightened (title y+10, lanes 28 px, axis y+142); proposal pill red, now about 18 px below the year labels.
- 8: Commons photos for journalists, commuters, planners (CC BY-SA 4.0), tint 0.45; credits slide and sources.md updated. Build 0 / 0 / 0.

## 18 Nov: Tracker batch 14 to 18
- 14: fig_phases redrawn 2400x1011, caption removed, status boxes (day 1 of 7, host decision, starts after gate), we-are-here pin.
- 15: comparison -> figure_evidence (fig_phase0.py) with 7-day strip.
- 16: comparison -> figure_evidence (fig_findings.py): struck assumption, measured number, change.
- 17: chart -> figure_evidence (fig_volume.py): stacked bars to scale, fact tiles, arithmetic strip (derived numbers registered).
- 18: comparison -> figure_evidence (fig_risks.py): risk cards with mitigations and when each bites; retired quota risk.
- Build 0 / 0 / 0.

## 18 Nov: data colours
- scripts/colours.py: MODE (TfNSW-style), FEED and V (Viridis). Repainted polls, quota, volume, quality, cost. Diagrams unchanged. Build 0 / 0 / 0.

## 18 Nov: cover one sentence, mode letter badges
- Cover subtitle one sentence. colours.mode_badge(): TfNSW-style letter badges (drawn, not official artwork) on quota and volume figures. Build 0 / 0 / 0.

## 18 Nov: Ideas batch 19 to 21
- 19: angle map redrawn 2400x1011 as cards, legend on top, caption and face source removed (plan is internal; source in notes).
- 20: comparison -> figure_evidence (fig_mvp.py): four product cards, reads, skills, phase.
- 21: panels -> figure_evidence (fig_questions.py): answered / decide / later boards with follow-ons.
- 22: close kept; stale notes line fixed. Build 0 / 0 / 0.

## 18 Nov, closing slide
- New "Thank you" page after Next steps (kit ending_story, closing mode): Druitt Street bus photo (-wuppertaler, CC BY 4.0, credited on the credits slide and sources.md), contact line, cover motif, UTS logo.
- The 48 pt title is the kit's closing size; the cloud kit copy's audit now skips ending_mode 'closing' pages like the cover. Patch saved at kit-patch/audit-skips-closing-page.diff, not applied to Mike's kit repo.
- Checks: build, PDF export, check_deck, audit_layout 0 findings, markers 0.
- Real TfNSW mode symbols and the TfNSW logo: not applied (download host blocked; logo terms need written approval).

## 18 Nov, real TfNSW symbols and logo
- Mike confirmed the project is a partnership with Transport for NSW and that logo use was agreed with TfNSW (his message, 18 Nov 9:32 am).
- Mode badges now paste the official TfNSW mode symbols (Transport Mode Symbols and Pictograms dataset, colour 400 px PNGs). Planned modes show faded at 35%. MODE colours resampled from the symbols (Metro #00959A, Light rail #EE343F).
- Cover: NSW Government | Transport logo beside the UTS logo (kit report cover partner_logo; cloud kit patched to keep a wide logo's ratio, diff in kit-patch/cover-partner-logo-size.diff).
- Credits slide and sources.md credit © State of New South Wales (Transport for NSW).
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.

## 18 Nov, progress snapshot and TfNSW logo in headers
- Phase plan (14) and Phase 0 (15) updated from the progress snapshot of 18 Nov: 18 Nov pin, 100% capture on 8 feeds, 46% projected quota, gate 24 to 25 Nov, PR #1 merged, 33 tests. Kept the repo's "Phase 0" name (Mike said "Phase 1").
- Appendix: two new slides after Thank you, "progress-delivered" and "progress-measured". Numbers registered.
- Not used yet (no source in the snapshot file): 15 of 19 checklist items, server RAM headroom, deploy log times.
- TfNSW logo in every header between the tracker and the UTS logo, and left of the UTS logo on the closing slide (Mike, 18 Nov 9:45). Cloud kit patch: kit-patch/partner-logo-header-closing.diff.
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.
- Page size is 16.6 MB, just under the 16 MiB publish limit; the 1 MB PNG and repeated images are the levers if it grows.

## 18 Nov, appendix contents and visuals
- New "Appendix: the detail behind the story" contents page after Thank you (fig_appendix_toc.py; page numbers read from the brief, rerun after reordering).
- Five appendix tables (progress delivered, progress measured, deploy adds, decisions, borrowed) redrawn as card figures from scripts/appendix-tables.json via fig_table.py; takeaways folded into subtitles; borrowed source moved to notes.
- Page size: Google Sans subset to Latin and symbols (pyftsubset); the deck HTML fell from 16.6 MB to about 9 MB. Full fonts kept in fonts-full/.
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.

## 18 Nov, compact appendix contents; one progress slide
- Contents page is now a compact three-column index (one 66 px line per slide; room for about 40 lines).
- The two Phase 0 progress slides are merged into one ("progress", fig_progress.py): Delivered on the left, Measured on the right.
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.

## 18 Nov, appendix contents order; checklist slide; cost logos
- Contents: groups run down the columns in order (Progress, Cost and deploy, Decisions and lessons in column 1; Sources in column 2).
- Phase 0 progress slide redrawn as the STATUS.md checklist: 15 of 19 bar, the 15 done items, the 4 pending tasks with due dates and what each needs, and the post-gate next steps.
- Cost slide: TfNSW, AWS and Hetzner logos (Hetzner PD-textlogo from Wikimedia Commons); marker 3 moved off the AWS logo.
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.
- 18 Nov: slide 25 regrouped by part of Phase 0 (Setup, Collector, Hosting, Checks and quota, Gate) with pending tasks inside their group, plus an after-the-gate strip. Checks 0/0/0.

## 18 Nov, agenda logo, later-phase task tags, deploy runbook
- Agenda (slide 2): TfNSW logo left of the UTS logo (cloud kit patch kit-patch/partner-logo-agenda.diff).
- New appendix slide 26 "Phases 1 to 4: draft task tags" (fig_phase_tasks.py), drafted from the plan; all planned, confirm at each gate. Contents updated.
- Deploy runbook redrawn (fig_deploy.py, replaces the hand-drawn deploy-gate.png; old copy in scratchpad only) with larger type, the hold branch, guardrails and what happened on 17 Nov; caption moved to notes.
- Checks: build, PDF export, check_deck, audit_layout 0, markers 0.
- 18 Nov: four detailed phase plan slides (Phases 1 to 4, fig_phase_plan.py) after the task-tag overview; contents group renamed 'Progress and plans'. Checks 0/0/0.
- 18 Nov: colour keys on the Phase 0 and phase plan slides; bronze, silver and gold layer colours; status colour rule in DESIGN.project.md. Checks 0/0/0.

## 18 Nov, round: detailed architecture (slide 10)
- Slide 10 now full_width_figure with assets/project/architecture-detail.png (scripts/fig_arch_detail.py, 2400×924); takeaway and four annotations moved to speaker notes.
- Six stages with logos and phase chips, layer cards in bronze/silver/gold, three bands (orchestration, quality, replay). Dropped the unsourced "403" backoff and "replays since 17 Nov".
- Numbers registered (claims-register row "Detailed architecture"). Build, layout and marker checks 0/0/0; page 10.6 MB.
- Correction (same day, from the repo thread's check): slide 10 redrawn to follow D-023 (always-on light worker; Redpanda + Spark as on-demand benchmark), docs/7_data_model.md table names, and "object storage" instead of S3 (D-014 named R2). Added `--plain` README copy without third-party logos (architecture-readme.png).
- Mike (3:18 pm): keep the original slide 10. Restored it exactly (figure_evidence, architecture-wide.png, four annotations, takeaway). The D-023 redraw stays as the README image only (architecture-readme.png, PR #8).
- New appendix group "Target design": slide 31 arch-full (scripts/fig_arch_full.py, architecture-full.png) and slide 32 medallion (scripts/fig_medallion.py, medallion-etl.png). No phase labels. Gold star-schema dimensions are a proposal, said in notes. Shared helpers in scripts/diag.py. Contents page updated. Checks 0/0/0; page 11.3 MB.
- Mike (3:50 pm): slide 31 lakehouse panel now shows three layer blocks only (tables live on slide 32); freed space holds a storage-and-upkeep box; panels numbered 1 to 6. Slide 32 gets tinted bronze/silver/gold lanes and an orthogonal star (route and stop left, trip and date right, one hop).
- Mike (4:03 pm): both target-design figures relaid out as one big lakehouse box with bronze, silver and gold stacked as horizontal bands, each band holding the compute step that writes it. Colour now has one role each (grey source/storage, plum compute, metals layers, blue products, ochre control), keyed on the face. Previous versions kept in the scratchpad.
- Mike (4:15 pm): space pass on slides 31-32. Subtitles moved to notes so figures use a 2400×1012 canvas (fills the 875.5×369 pt box). Medallion: panels with equal padding (14 px), raw tables with icons and 17 Nov sizes, bronze/silver bands shorter so the gold star has room, compact dimension cards, products and marts fill the right column. Full architecture: gold band runs full width straight into products, upkeep column covers bronze+silver, raw zone gains disk/object-storage lines, control strip lists three items each.
- Mike (4:29 pm): Products column narrowed to 330 px; the gaps either side of the lakehouse box widened to 64 px so the arrows read clearly.
- Mike (4:31 pm): compute blocks widened from 300 to 370 px and the layer contents shifted right; bullets now use full wording.
- Audit (4:35 pm): medallion compute blocks widened to 345 px with 20 px text and full wording; dropped unsourced 'one catalog' from slide 31; checked every table, column, cadence and SLA on slides 31-32 against docs/7_data_model.md, docs/2_architecture.md and the plan.
- Mike (4:46 pm): dim_route and dim_stop drawn as SCD2 (valid_from, valid_to; tagged SCD2) with a matching dbt step; proposal noted in speaker notes. Exported slides 31 and 32 as PNG.
- Mike (5:08 pm): step-box bullets now use one fixed 28 px line spacing in all three bands (bronze and silver bands 192 px so four lines fit). Re-exported slides 31-32.
- Mike (5:32 pm): slide 32 retitled 'Medallion architecture: ...'; facts solid gold with cream body, dimensions outlined (white header), marts dark gold, with a key in the gold band; dbt step grouped under Conform, Facts, Marts, Tests. Contents page entry renamed.
- Mike (5:36 pm): removed the fact/dimension/mart key from the gold band.
- Mike approved (5:41 pm) the D-023 sweep: slides 3, 9, 10 (labels and callouts only, layout kept), 13, 14, 22, 25-27 and 33 now show an always-on light worker with Redpanda and Spark as an on-demand benchmark; Phase 1 renamed "Build the lakehouse"; "S3" in planned storage changed to object storage where it named the target. Pre-change copies in the scratchpad (pre-d023/).
- Slide 31 connectors: arrow shafts now stop at the arrowhead base (no line poking past the tip; diag.py), corners rounded, raw-zone arrow lands on the bronze band, silver-to-gold arrow gets a wider gap, gold arrow ends at the Products panel edge.

## v64, 18 Nov: official 24-hour report (D-024)
- Replaced projected/peak numbers with the 24 h report (PR #9, quota-24h.md): 46% quota measured (27,342/day), 0 rejections, 4.9 GB/day on disk, 15.8 GB received, bus TU 68%, runway to about 1 Dec, p95 ≤14 s / alerts 86 s.
- Slides 3, 4, 6, 9, 10, 14, 15, 17, 21, 22, 25, 27, 31, 32 updated; figures regenerated; summary capture now 8 columns. Slide 16 keeps the first 23 GB sample as dated history; slide 35 keeps the configured 27,364 from the 17 Nov deploy.
- Checks 0/0/0. Slide 31/32 PNG exports refreshed.

## v65, 18 Nov: SCD2 explainer
- New appendix slide 33 (fig_scd2.py): illustrative route change, Type 0/1/2 compared, usage tagged Live / In plan / Proposed. Contents page updated. Checks 0/0/0.

## v66, 18 Nov: layer detail slides
- Slides 33 to 35 (fig_layers.py): bronze, silver, gold, each comes in / step / tables with grain, key, columns / rules and checks. SCD2 moves to 36; contents updated. Checks 0/0/0.

## v67, 18 Nov: layer slides get takeaways
- Slides 33 to 35 moved to figure_evidence (1806x1000 figure, subtitle, 3 numbered key points, takeaway); rules column folded into the key points. Markers sit in empty card space. Checks 0/0/0.

## v68, 18 Nov: layer slides relaid
- Compute steps moved to a landscape strip along the bottom; tables get the full width (3 columns; gold facts on top row, marts and dims below). Key points rewritten as questions (why three grains, why changes only, why keep raw...). Checks 0/0/0.

## v69, 18 Nov: layer slides v3
- Sources panel kept on bronze only; silver and gold tables use the full width. Gold shows the star: 3 facts (FK badges) joined without crossings to 4 dashed proposed dims (PK badges), arrow to 2 marts. Visual upgrade: table icons, PK/FK badges, zebra rows per layer, fact/mart styles. Checks 0/0/0.

## v70, 18 Nov: layer slides v4
- No zebra rows. Bronze: sources panel with TfNSW logo, mode badges, cadence list and 15.8 to 4.9 GB stat; per-feed MB/day bar chart (24 h report). Silver: illustrative change-only panel. Gold: marts fill their column, Read-by product strip. All: Iceberg badge, chevron pipeline compute strip with tool logos. Checks 0/0/0.

## v71, 19 Nov 2026: progress update for D-025 and D-026

- Changed: quota (12 feeds, 41,764 a day projected, 70%, 80% guard), Phase 0 tracker (12 feeds, S3 hourly offload, day 3, gate 24 and 25 Nov), phase plan pin moved to 19 Nov, progress 17 of 19, summary, milestones, questions (prune card), next steps, Phase 1 plan note on S3.
- Left out: the profiler shrink ratios and the first upload's object count, because they are not in the repo yet.
- Checks: build, export, check_deck, audit_layout and check_markers all at 0. Slides 6, 14, 15 and 22 checked by eye.

## v72, 19 Nov 2026: committed evidence reports (repo 34ec863)

- Silver slide 34: the illustrative change-only panel is replaced by the measured saving from docs/reports/profile-20261118.md (log-scale dots at 8 am, 2 pm and 3 am). Annotation 2 and the takeaway are rewritten; the cause of the low bus saving is marked "likely", as in the report.
- Phase 0 slide 15: host row adds the first S3 upload (6.13 GB, 0 failed) from docs/reports/offload-20261118.md.
- Checks: all at 0 after moving silver marker 2 off the chart. Slides 15, 34 and 35 checked by eye.

## v73, 21 Nov 2026: status refresh to repo main 02a3e34 (D-027 to D-032)

- Changed: summary (3), quality (12, capture bar to the 99.58% day-2 low), phases pin (14, 21 Nov, day 4 of 7), Phase 0 (15, 95 tests, redeploy, 36 offload runs, day tiles now follow STATUS dates: day 1 = 17–18 Nov, day 2 = 19 Nov), risks (18, quota and disk retired, 401 fix), questions (21, prune answered), next (22), progress subtitle (25), Phase 1 plan (27, built tasks ticked), decisions (40, six groups, 32 decisions).
- Left out: the S3 total of about 13.1 GB and the prune dry-run figures (server listings, not in the repo). The prune is shown as scheduled from 22 Nov only. Day 3 capture is shown as "to check".
- Correction: v71/v72 numbered 19 Nov as day 3; STATUS numbers it day 2, and the tiles now follow STATUS.
- Checks: build, export, check_deck, audit_layout and check_markers all at 0. Slides 3, 14, 15, 18, 22, 27 and 40 checked by eye.

## v74, 21 Nov 2026: day 3 outage restarts the gate (D-033, PR #18 branch 0703fdf, not yet merged)

- Corrects v73, which said every feed was at 99% or better and kept the 24–25 Nov gate. Day 3 (20 Nov) fell to 93.82% in a TfNSW 502 outage; Mike chose the strict gate, so the earliest pass is about 28 Nov Sydney time.
- Changed: summary capture chart (lowest feed per day, axis 90–100%, day 3 in red), quality (capture bar shows the 93.82% miss in red, key adds "misses it"), phases card, Phase 0 strip (first run, restart line, days 4 to 10 as 1 to 7 of the new week), risks, next, progress gate column, milestones, decisions (Capture gate row, 33 decisions).
- Source is the unmerged PR #18 branch; recheck the figures against main once it merges.
- Checks: all at 0. Slides 3, 12, 14, 15, 18, 22, 25 and 40 checked by eye.

Rechecked 21 Nov 14:10 UTC: PR #18 merged unchanged from 0703fdf; the gate-restart figures above match main (ee5b924 and later). The only other change reconciles the D-032 compaction counts, which the deck does not use.

## v75, 22 Nov 2026: Phase 2 groundwork (PR 22 branch at 4e6c668, unmerged) and live alerts (PR 21, main 2ae606f)

- New slide 29 "Phase 2 groundwork: the first gold marts pass on real bus data" (R2-01: 33 of 33, 99.7% match, 48 m vs 568 m, 4,716 last-stop arrivals, 49.4% vs 66.4% on time). Listed in the appendix contents.
- Changed: quality (12, referential integrity measured at 99.7%, planned-check key dropped), phases (14, Phase 2 groundwork card), risks (18, trip_id risk lowered to Medium on R2-01 evidence; push alert mitigation from D-034), next (22), Phase 2 plan (28, built items ticked).
- Alt text rewritten for quality, risks, phases and Phase 2 plan, which still described older states.
- The ntfy topic appears nowhere in the deck.
- Limits: the gold figures are two bus hours on one day, off the server; recheck against main when PR 22 merges.
- Checks: all at 0. Slides 12, 14, 18, 24, 28 and 29 checked by eye.

## v76, 22 Nov 2026: day 4, daily prune and live alerts (main d28b589)

- Changed: summary (3), phases pin and card (14, 22 Nov, 2 of 7), Phase 0 (15, push alerts, daily prune, day 4 passed, day 5 live), risks (18), next (22), progress subtitle.
- Left off the face: the first prune's 377 hours, 8.06 GB and 58 GB free (server log only), and day 4's full-day 99.98% (not yet in STATUS). The topic name for alerts appears nowhere.
- Checks: all at 0. Slides 3, 14, 15, 18 and 22 checked by eye.

## v77, 22 Nov 2026: day 4 and prune figures now in STATUS (main d4bec68)

- Added: day 4 99.98% (summary chart, Phase 0 tile and text), first prune 8.06 GB freed, 0 failed, 58 GB free (Phase 0 host row, risks retired row).
- Corrected the quality slide's stuck-feed card from "0 stuck feeds" to the 1 warning logged on day 4 (light rail trip updates unchanged 27 min overnight).
- Checks: all at 0. Slides 3, 12, 15 and 18 checked by eye.

## v78, 22 Nov 2026: whole-deck sweep (Mike: "maybe you need to update other slides too")

- Read every slide for stale dates, numbers and statuses. Fixed: 7 (12 feeds), 9 (pin 22 Nov; worker, bronze/silver and gold marts shown as running ahead; long-term host), 10 (11 realtime feeds, about 41,800 calls a day, live alerts, subtitle), 11 (silver built), 20 (join no longer the High risk; 99.7% for buses), 21 (questions rebuilt: 4 answered with evidence, 5 open, prune and match rate moved to answered, ghost-rate operator filter added), 26 (built task tags in teal), 32 (41,800 calls, disk keeps 3 days), 34 (12 feeds; per-feed bars labelled as the 8-feed 24 h report), 37 (SCD2 built for alerts and timetable versions).
- Left as dated history on purpose: 16 (first runs, 16–17 Nov), 39 and 40 (17 Nov deploy runbook), 38 cost (the S3 cost of about USD 5 a month after 3 months is not added yet).
- Checks: all at 0. Slides 7, 9, 10, 11, 20, 21, 26, 32, 34 and 37 checked by eye.

## v79, 22 Nov 2026: S3 on the cost slide
- Slide 38: S3 raw archive added as a hatched estimate segment (about USD 5 a month by February, D-026 estimate); panel rescaled to USD 33; paragraph notes 80 GB is enough with 3 days kept.
- Annotation 1 marker moved above the bar to clear the new label row.
- Build: 0 problems, 0 findings, 0 marker findings. Slide 38 rendered and checked.

## v80, 23 Nov 2026: day 5, D-037, merges, rehearsal
- Slides 3, 9, 14, 15, 18, 21, 25, 27, 28, 29, 41 updated to 23 Nov: day 5 at 100%, gate 3 of 7, outage allowance (D-037), 37 decisions, worker rehearsal (411 MB of 700 MB), PRs 22/26/27 merged.
- Summary capture chart refitted for five bars.
- Build: 0 problems, 0 findings, 0 marker findings. Slides 3, 14, 15, 18, 27, 41 rendered and checked.

## v81, 23 Nov 2026: gold review (PR 30)
- Slide 29: takeaway notes 4 bugs caught before the first full day, fixes awaiting merge; annotation 2 replaced with the operator-coverage point (D-038); review added to the notes.
- Slide 28: fct_trip_outcome detail now says ghosts are counted only where the operator has realtime.
- Build: 0 problems, 0 findings, 0 marker findings. Slides 28 and 29 rendered and checked.

## v82, 24 Nov 2026: visual and layout pass
- Slide 22 rebuilt: the text-only close slide is now a four-step roadmap figure (scripts/fig_next.py, assets/project/next-steps.png), full width, key in one row on top, blue now/next and grey later.
- Phase plans (27, 28, 30, 31): type scales up when a card has fewer tasks, so cards fill instead of leaving empty lower halves.
- Slide 15: day tiles enlarged, with the capture value as the largest line; day 6 shows "Live".
- Shared palette and type unchanged. Build: 0 problems, 0 findings, 0 marker findings; slides 15, 22, 30, 31 rendered and checked.

## v83, 24 Nov 2026: PR 30 merged
- Slides 22, 29, 41: gold review fixes shown as merged (main 15b8bfa); 38 decisions (D-038).
- Build: 0/0/0.

## v84, 24 Nov 2026: revised plan (D-039 to D-044)
- Slide 14 phases figure: 5-week axis to scale by day, overlapping phase bars in lanes, revised dates on every card; pin 24 Nov.
- Slide 9 milestones: 5 weeks, phase bands end at each gate date, items re-placed (benchmark one day, Phase 3 running, Evidence).
- Slides 22, 27, 30, 31: benchmark ~3 Dec, Phase 3 started, Phase 4 from ~7 Dec, launch ~20 Dec. Slide 41: 44 decisions, Revised plan row.
- Build 0/0/0; slides 9, 14, 22, 30, 41 rendered and checked.

## v85, 24 Nov 2026: Phase 3 first real days (R3-01)
- New slide 18 (phase3-first): three tiles, missing share by route, bunches by hour; agenda Live findings 16-18.
- Slide 31: built Phase 3 tasks ticked with R3-01 figures.
- Build 0/0/0; slides 2, 18, 25, 31 rendered and checked.

## v86, 24 Nov 2026: PR 33 merged
- Sources on slides 18 and 31 now cite main 5a1b918; dashboard ticked as built, hosting to do. Build 0/0/0.

## v87, 24 Nov 2026: paid platform comparison (Mike's request)
- New appendix slides 40 (platforms-cost: estimated monthly cost ranges) and 41 (platforms-fit: strengths, weaknesses, fit) after the cost slide; appendix contents updated (Cost and deploy 39-43).
- All prices marked as estimates on the face; as-of date 24 Nov 2026 and source URLs in speaker notes; Databricks flagged as secondary sources.
- Build 0/0/0; slides 25, 40, 41 rendered and checked.

## v88, 25 Nov 2026: logos and bullets on the platform slides (Mike)
- Slides 40-41: each platform shows its logo (DuckDB mark for the budget stack, AWS, BigQuery, Snowflake, Databricks); credited in sources.md.
- Slide 41: strengths and weaknesses are now bullet lists with the deck's green tick and red cross icons (status-yes/status-no, as on the stack slide).
- Build 0/0/0; slides 40 and 41 rendered and checked.

## v89, 25 Nov 2026: R3-01 refreshed (D-048, D-052)
- Slide 18: ghost share 0.44% of 37,336 judged trips (was 0.36% of 45,521); route bars updated; title now about ghosts only; bunching chart and annotation marked provisional pending D-051.
- Slide 31: ghost tile 0.44%; hand-check ticked; bunching shows "recount pending (D-051)".
- Verified against PR 39 head before applying (the relay said main; the refreshed report is in PR 39). Build 0/0/0; slides 18 and 31 rendered.

## v90, 25 Nov 2026: free offers slide; bunching final
- New appendix slide 42 (free-offers): free tier, trial or credit per tool with logos, ticks for what is free, crosses for the catch, and how we would use each (Mike's request). Contents page rows tightened to fit (ROW 60).
- Slide 18: bunching chart now share of bus gaps bunched by hour (D-051 final), 1,374 of 3,184 bunches 3 to 7 pm; provisional labels removed; title restored. Slide 31: 3,184 bunches.
- Verified bunching against PR 39 head 858bc8f before applying. Build 0/0/0; slides 18, 25, 42 rendered.

## v91, 25 Nov 2026: worked examples (route 292 ghosts, route 309 bunching)
- New Tracker slides 19 (example-ghost) and 20 (example-bunching) after the Phase 3 results; agenda Live findings 16-20. Figures from the Phase 3 thread redrawn without cards (facts as annotations) so the chart fills the frame.
- Bunching pair stats taken from the refreshed export (43 stops, 26 ahead; the first note said 41 and 24).
- Slide 18 bunching flagged "being refined" (pending fix for trips leaving the feed early). Ghost headline kept at 0.44% until PR 42 (0.45%) merges.
- Build 0/0/0; slides 2, 18, 19, 20 rendered.

## v92, 25 Nov 2026: R3-01 on D-053 and D-054 (PR 42)
- Slide 18: 0.45% of 37,248; bunching chart redrawn on D-054 (peak 4.3% at 4 pm), 1,003 of 2,274 bunches 3 to 7 pm; "being refined" removed. Slide 19 annotation 0.45%. Slide 31: 0.45%, 2,274 bunches.
- Verified against PR 42 head 39fc8e2 before applying; notes say PR 42 was not merged yet. Build 0/0/0; slide 18 rendered.

## v93, 26 Nov 2026: example slides redesigned (Mike: add maps, strip too tall, Marey hard to read)
- Slide 19: route 292 map, shorter trip strip, trips-by-outcome bars with ran windows, one-service line.
- Slide 20: route 309 map coloured by share of gaps bunched per stop; Marey chart replaced by "minutes apart at each stop" against the 20-minute timetable line, plus Redfern arrivals timeline.
- No basemap: tile servers are blocked from the build container; maps are route lines and stops with scale and north arrow. Old fig_examples.py retired (backup in scratchpad).
- Build 0/0/0; slides 19-20 rendered.

## v94, 26 Nov 2026: street backgrounds on the example maps (Mike)
- Mike approved adding tile.openstreetmap.org to the cloud environment allowlist (CARTO tried first; it now needs an API key, host removed).
- Slides 19-20 maps: OSM standard tiles, greyed and lightened, cached in scripts/data/tiles (32 tiles, ~1 MB) so rebuilds do not refetch; "© OpenStreetMap contributors" on the map (licence requirement); credited in sources.md.
- Build 0/0/0; slides 19-20 rendered.

## v95, 26 Nov 2026: days 6 to 8
- Slide 3 capture chart now D1-D8 (bar width from n); status line 26 Nov, 5 clean days. Slide 15 day strip: days 6-8 done, day 9 live; takeaway and annotation updated for D-055. Notes: PR 42 now merged (1be77b6).
- Build 0/0/0; slides 3 and 15 rendered.

## v96, 28 Nov 2026: Phase 0 gate passed, worker deployed
- Verified on main c37969f (PR 51): D-058, R0-02, STATUS.md days 9 (99.93%) and 10 (99.58%), gate lowest 99.84%; D-056 backfill order. Deploy fb2d0ae from the coordinator relay.
- Slide 3: status 28 Nov, capture chart D1-D10, first finding "Phase 0 gate passed on 28 Nov", next step = backfill, live worker, Phase 1 gate about 2 Dec.
- Slide 9: pin 28 Nov, 7-day run done, Phase 1 band now current. Slide 10 subtitle: worker deployed 28 Nov.
- Slide 14: Phase 0 card "Passed 28 Nov" (teal), Phase 1 "Running, deployed 28 Nov"; pin moved to 28 Nov (label on the empty row left of Phase 2).
- Slide 15: title/takeaway for the pass; days 9-10 done; gate diamond teal "Gate passed 28 Nov".
- Slide 25: steps now start the worker, pass the Phase 1 gate, gold, benchmark. Slide 28: 19 of 19, pending key dropped. Slide 30: deploy ticked. Slide 47: 57 decisions logged (D-001 to D-058, no D-050), capture gate row passed 28 Nov.
- Build 0/0/0; slides 3, 9, 14, 15, 25, 28, 30, 47 rendered and checked.

## v97, 28 Nov 2026: full visual QA pass (Mike)
- All 50 slides rendered and checked for clipping, overflow, alignment, padding and stale facts. Build checker: 0 problems, 0 overflow findings, 0 marker findings.
- No clipped or overflowing text found. Stale content fixed: slide 28 footer "After the gate" -> "Now: Phase 1"; slide 29 Phase 1 "next" -> "running now"; slide 31 "after the Phase 0 gate" -> "once the worker is live"; slide 44 Snowflake use "after the gate" -> "once backfilled"; slide 48 "D-001 to D-020" -> "D-001 to D-058"; slide 49 repository link 6bf0af2 -> c37969f.
- Checked and left: quota numbers 27,339 / 27,342 / 27,364 differ on purpose (24 h total, per-day rate, configured budget; all registered).

## v98, 29 Nov 2026: Phase 1 live
- From the coordinator relay (server-side, not yet in the repo): worker live 9:23 am Sydney 29 Nov; S3 backfill from 17 Nov finished 4:14 am, no errors; nightly gold off until D-060 is deployed. Table row counts, 7.7 GB and 318 of 900 MB held off the face until they are in the repo.
- On main 835b881 (PR 52): D-059, D-060 -> 59 decisions logged.
- Slides 3, 9, 10, 11, 14, 25, 30, 31, 47, 48 updated (status 29 Nov, pins 29 Nov, Phase 1 live, Phase 2 clock can start, nightly gold waits for D-060).
- Build 0/0/0; slides 3, 9, 11, 14, 25, 30, 31, 47 rendered.

## v100, 29 Nov 2026: data dictionary slide
- New slide 12 (Design, Architecture): data dictionary summary from PR 54 (61f3275, not merged): 39 tables and files, 530 columns by layer; what every column records; three reader rules. Agenda and appendix contents renumber automatically.
- Also fixed: gold slide's "(slide 36)" pointed at the wrong page since the platform slides were added; now slide 41 (SCD Type 2).
- Build 0/0/0; slides 2, 12, 28 rendered.

## v101, 29 Nov 2026: dictionary on main; first Phase 1 gate check
- Data dictionary slide notes now cite main 691dbe8 (PR 54 merged, same file).
- From main ffe93ea (R1-02, D-061): first Phase 1 gate check failed on memory (compaction OOM) and latency; 54 replayed table-hours identical; fixes in code, deploy and rerun pending. Slides 3 (next step), 15, 26, 31 and 48 (60 decisions) updated. Go-live times now in STATUS.md.
- Build 0/0/0; slides 15, 26, 31 rendered.

## v102, 30 Nov 2026: Phase 1 gate passed
- Verified on main 666a2f0: D-064 / R1-03 (672 of 672 table-hours, peak 562 MB of 650 MB, p95 within 60 s at the pre-commit stamp), D-062 rehearsal, decisions to D-068 (67).
- Slides 3, 9, 15, 26, 30, 31, 48 updated: Phase 1 passed (teal), Phase 2 now current, pins 30 Nov, next steps = nightly gold, Phase 2 gate, ghosts and bunching, benchmark.
- Held off the face: 697 M stop predictions, Monday-peak latency, deploy commit 666a2f0 (relay only; STATUS still lists the weekday-peak check as open).
- Build 0/0/0; slides 3, 9, 15, 26, 30, 31 rendered.

## v103, 3 Dec 2026: main 0c45b2c; deck moves into the repo (PR 65)
- D-069 to D-073: nightly gold build with the Phase 2 gate check after it; 72 decisions logged; pins at 3 Dec; next-step 1 ticks the nightly build.
- Figure scripts now resolve paths from their own folder (ROOT), so the deck builds from decks/lakehouse/ in the repo; fig_street reads raw photos from DECK_PHOTOS.
- Repo copy: decks/lakehouse/ (source, assets with OFL fonts, compressed PDF 8.6 MB). From now on each result PR updates the repo copy (AGENTS.md rule).
- Build 0/0/0; slides 9, 15, 26 rendered.

## v104, 7 Dec 2026: Spark benchmark day (in PR 73)
- New appendix slide 32 (bench): Spark vs light worker on 2 Dec: replay time, peak memory, p95 latency, 672 of 672 identical, verdict (D-083). Appendix contents updated.
- Slide 26 step 4 becomes "Pick the long-term host" with the benchmark done. Decisions slide: 82 logged, to 7 Dec.
- Committed to PR 73's branch per the repo rule (deck updates ride with the result PR).
- Build 0/0/0; slides 26, 28, 32, 50 rendered.

## v105, 7 Dec 2026: Phase 2 gate passed; trains (main 4343aac)
- Verified on main 4343aac: D-082 / R2-02 (30 Nov to 6 Dec green, 7 in a row; 5 modes every day), D-080 (PR 72, trains judged on never-altered runs), I-35 (PR 75, cancelled trains no longer false ghosts), I-36 (PR 76).
- Slides 3, 9, 15, 26, 30, 33, 35 updated: Phase 2 passed (teal), Phase 3 current, pins at 7 Dec, next steps = Phase 2 done, ghosts and bunching, analyst and launch, host. Phase 2 plan slide retitled as passed; stale "waits for a memory fix" text removed; train check and nightly build ticked. Phase 3 plan adds the cancelled-trains fix.
- Milestones: the Phase 2 "passed 7 Dec" label moved clear of the "we are here" line.
- Decisions count stays 82: the deck branch carries PR 73 (D-083).
- Build 0/0/0; slides 3, 9, 15, 26, 30, 33, 35 rendered.

## v106, 10 Dec 2026: public dashboard live
- Verified on branch claude/project-thread-7qieiv 867803c: STATUS.md (dashboard live 10 Dec at https://sydney-transit-lakehouse.pages.dev, 29 Nov to 9 Dec, 7 replay days, rebuilt daily), docs/12_phase3.md item 8, D-086 (Cloudflare Pages free plan, built from the public S3 copy).
- Slide 3 subtitle: status 10 Dec, the public dashboard is live. Slide 26 step 2: "Dashboard live since 10 Dec" ticked in teal; the cancelled-trains tick moved off this card (it stays on slide 35) so the card keeps three items. Slide 35 Serving: public dashboard live 10 Dec at sydney-transit-lakehouse.pages.dev, rebuilt daily. Notes on all three cite 867803c, D-086, PRs 79 and 85.
- Also (Mike, 10 Dec 04:32 UTC): slide 9 milestones (we are here 10 Dec; dashboard live 10 Dec on Pages; Spark benchmark done 7 Dec; ghost trips and bunching built on real days; Phase 3 gate label fitted between the line and its gate), slide 15 phased plan (status 10 Dec; Phase 3 now, dashboard live; Phase 2 passed in the alt), slide 30 task tags (benchmark tags and Phase 3 ghost tracker, hot spots, map replay, public dashboard in teal; live bunching radar and gold by 04:00 still planned), slide 49 decisions (86 to 10 Dec; hosting row adds the dashboard on Cloudflare Pages, decided 9 Dec). Sources checked on 665875f. Figures redrawn and viewed at full size.
- Not rebuilt: the kit copy on the Mac that matches kit-pin.json's file hashes lacks the 0.5.0 agenda/summary-figure patch (its summary cards drew no figures and the partner logo shrank), and Ghostscript is missing. A trial build ran 0/0/0 and slides 3, 26, 35 were checked at full size, but its PDF and generated files were not committed. lakehouse-deck.pdf is still v105; rebuild with the patched kit to refresh it.
- Merged with PR 83 (Phase 3 gate passed, D-087): the summary subtitle now says Phase 0 to 3 passed. Slides 9, 15, 26 and 30 still draw the Phase 3 gate as pending; they follow in the next deck update with the PDF rebuild.

## v107, 10 Dec 2026: Phase 3 gate passed (main 6c67d43)
- Verified on main 6c67d43 (PR 83 a8a1608, PR 86): D-087 / R3-02 (gate passed 9 Dec 02:00 UTC at 7354b15; 20 ghost trips from 27 and 28 Nov, 17 consistent vanish and 3 consistent ghost, 0 pipeline misses; Mike agreed with all 20), D-085 and I-41 (first run on 28 Nov: 6 Central Coast & Newcastle trains still listed but read as vanished, 5 buses due inside a frozen bus feed), decisions D-001 to D-088 without D-050 (87).
- Slide 3: next step is now Phase 4 (analyst, then launch about 20 Dec). Slide 9 milestones: Phase 3 band 6 to 9 Dec, gate "passed 9 Dec", Phase 4 blue as current; ghost trips card "gate passed 9 Dec". Slide 15 phased plan: Phase 3 passed (teal: 20 of 20 ghost trips held, dashboard live 10 Dec), bar ends 9 Dec; Phase 4 now. Slide 19 takeaway: 20 of 20 held on 27 and 28 Nov, none a pipeline miss. Slide 26 retitled "Next: the analyst and launch, with the Phase 3 gate passed"; steps are the Phase 3 gate (passed 9 Dec), analyst and launch, products in public, long-term host; the Phase 2 step left this slide. Slide 30 task tags: Phase 3 gate passed, hand-check sheet tag built. Slide 35 retitled "Phase 3 passed its gate: 20 of 20 hand-checked ghost trips held"; ghost trips column adds the gate hand-check and what it caught; gate band shows the pass. Slide 49: 87 decisions.
- Figures redrawn with fig_milestones, fig_phases, fig_next, fig_phase_tasks and fig_phase_plan (phase3-plan.png only committed; phase1, 2 and 4 plan PNGs unchanged in content and left as committed). All five changed figures viewed at full size; the milestones gate labels "passed 7 Dec" and "passed 9 Dec" checked for overlap.
- No decision IDs added to slide faces; notes cite D-085, D-087, I-41 and R3-02.
- Trial build on the Mac, outside the repo: kit v0.5.0 (c688f76, clean tag) with the pinned engine deck-kit 16d5ddf. build and export ran (52 slides); check_deck problems []; audit_layout 1 finding (p27 "Thank you" at 48 pt); check_markers 2 findings (p14, p43 markers crowd figure detail). The same three findings appear when unchanged main 6c67d43 is built the same way, so they come from this kit copy, not from v107; none is on a changed slide. Slides 3, 9, 15, 19, 26, 30, 35 and 49 viewed at full size from the trial PDF.
- Not rebuilt: lakehouse-deck.pdf is still v105. The 0.5.0 agenda/summary-figure patch (proposals/kit-0.5.0-agenda-illustration-summary-figures.patch in kit-pin.json) is not in any kit checkout on the Mac, the kit repo's branches or this repo, and without it slide 3's summary cards draw no figures. Ghostscript is also not installed. Rebuild with the patched kit to refresh the PDF.
- PDF rebuilt 10 Dec on the Mac: lakehouse-deck.pdf is now v107 (52 pages). Kit v0.5.0 (c688f76) in a scratch copy outside the repo with six local patches: the 0.5.0 agenda illustration and summary card figures, figures using the caption band, the audit skipping the closing page, and wide partner logos on the cover, agenda, headers and closing page. Engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. The p14 and p43 marker findings and the p27 audit finding from the trial build are gone in this build. Slide 3 summary cards draw their figures. Slides 3, 9, 15, 19, 26, 30, 35 and 49 viewed at full size. Compressed with Ghostscript 10.08.0 (/ebook).
- Hash check against kit-pin.json: layouts.py, headers.py, summary.py and ending_story.py differ (all four are patched; the pinned summary.py hash is the clean 0.5.0 file, without the figure patch the dirty_note names). The other 21 kit files match. In the engine, only deck_kit/poster.py differs from the clean 16d5ddf, as the pin's dirty_note says; slides do not use it.

## v108, 11 Dec 2026: Phase 4 under way, dashboard slide (main 2f4453b + PR 90)
- Verified on main 2f4453b and PR 90 (claude/project-thread-18hzf2, b8677c8, open): docs/15_phase4.md launch checklist and launch bar; D-089 (analyst as a CLI with a 30-question eval and a demo video, no public endpoint); STATUS.md and D-086 for the live dashboard.
- New main slide 22 `dashboard`: live site screenshots (overview on a desktop, ghost trips on a phone), drawn by scripts/fig_dashboard.py from scripts/data/dashboard/. Agenda "Live findings" now runs to it; appendix contents redrawn for the new page numbers.
- Slide 3: status 11 Dec, analyst built; next step is scoring the eval. Slide 9 milestones: we are here 11 Dec, analyst running (CLI built, eval next), Phase 4 label drops the 80% bar. Slide 15 phased plan: Phase 4 card (text-to-SQL CLI, 30-question eval, report and demo; gate one story and 30 days of disk; analyst built, eval next). Slide 25 MVP: the analyst card and annotation describe the CLI over the public extract. Slide 27 next steps follow docs/15: ops, Ask the network, launch, long-term host. Slide 31 task tags: Phase 4 current, CLI, guardrails and eval set built. Slide 37 Phase 4 plan rebuilt from docs/15 (Ops, Analyst, Dashboard, Launch; building).
- Held off the face: the first eval score (18 of 30 at b42be3b); the grader changed in b8677c8 and a rerun is under way. Decisions count stays 87 until PR 90 (D-089) is on main.
- PDF rebuilt 11 Dec on the Mac: lakehouse-deck.pdf is now v108 (53 pages). Kit v0.5.0 (c688f76) in a scratch copy outside the repo with the same six local patches as v107; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 1 finding: p22 marker 2 crowds figure detail (it covers the first digit of "0.13%" on the dashboard screenshot). Not fixed here; moving that marker to x 0.565, y 0.425 gave 0 findings in a trial build. Compressed PDF 9.0 MB, Ghostscript 10.08.0 (/ebook). Dashboard screenshots taken 11 Dec 2026, 01:35 UTC (edition 29 Nov to 9 Dec), Playwright with Chrome at scale factor 2; pngquant not installed, both files under 0.5 MB.
  The rebuild after 91d2b39 cleared the slide 22 marker finding: check_deck problems [], audit_layout 0 findings, check_markers 0 findings.
- 11 Dec, later: slide 6 note adds one line on trains (Mike asked how Sydney Trains and NSW TrainLink differ): the train feed carries Sydney Trains' suburban T lines and NSW TrainLink's intercity lines (operator NSW Trains); TrainLink's regional feed is not collected (O-03). Speaker notes give the detail and the q16 link.
  Rebuilt at bcdf1d2: check_deck problems [], audit_layout 0 findings, check_markers 0 findings; the slide 6 note fits on two lines.
- 11 Dec, after PR 90 merged (main 57d37ea, merged into this branch): new main slide 23 `analyst` (scripts/fig_analyst.py): the three eval runs, 18, then 28, then 30 of 30, with a box saying the questions were tuned against, and two real answers (q03 answered, q29 declined). Agenda "Live findings" runs to it; appendix contents redrawn. Slides 3, 9, 15, 28, 32, 38 now show the eval as done with all three scores; slide 51 says 88 decisions to 11 Dec. 54 slides.
  Rebuilt at 0213580 (54 pages): check_deck problems [], audit_layout 0 findings, check_markers 0 findings; slides 3, 23 and 38 viewed in the PDF.
- 11 Dec, after main e47adf6 (PRs 92, 93) merged in: D-090 (14 days of silver on the host) ticks the disk item on slides 28 and 38; slide 51 says 89 decisions. The deck lists no open problems (O-02 closing as I-44 in PR 94 does not touch it).
  Rebuilt at e7f3b9d (54 pages): check_deck problems [], audit_layout 0 findings, check_markers 0 findings; slides 28, 38 and 51 viewed in the PDF.

## v109, 16 Dec 2026: final edition (main 03586b5)
- Verified on main 03586b5: R4-01 Final (docs/reports/final-report-20261214.md, PR 113), D-096 (no demo video; portfolio card, PR 107), D-097, I-47 and I-48 (PRs 114, 115), docs/15_phase4.md and docs/16_portfolio_card.md.
- Demo video removed from every slide face and alt text (slides 9, 15, 22, 28, 32, 38); the portfolio card takes its place. The analyst is CLI only (D-089, D-096).
- Slide 19 replaced: `phase3-first` (R3-01, two days in November) becomes `final-results` (R4-01, 11 clean days): 490,857 judged, 400 ghost trips, 27,076 bunching events, top ghost routes and weekday bunching by hour. New figure scripts/fig_final_results.py; fig_phase3_first.py and its PNG removed (R3-01 stays in the notes).
- Slide 3: status 16 Dec, fourth card now the R4-01 results, next step launch and host by mid-January. Slides 9 and 15: we are here 16 Dec, analyst done, report Final 14 Dec. Slide 24: host cost High from the AWS bill, new feed-fault risk, timetable join retired. Slide 26 takeaway: MVP shipped. Slide 27: three questions answered (latency 34.9 s, route 333, 0.08%), host due mid-January. Slide 28: new four steps. Slides 32 and 38: Phase 4 status at 16 Dec. Slide 45: real AWS bill to 13 Dec and the credit runway. Slide 51: 96 decisions, launch scope and feed-fault groups.
- Figures redrawn in the cloud (Pillow) and viewed at full size: final-results, milestones, phased-plan-wide, next-steps, phase-tasks-draft, phase4-plan, risk-register, questions-board, cost-runway, appx-decisions.
- 16 Dec, later (Mike's review of the comparison): status marks deck-wide are now filled, a green circle with a white tick and a red circle with a white cross (scripts/icons.py maps check_box, check_circle and cancel to status-yes and status-no; a white mark on a coloured badge keeps its glyph); every figure that draws one was redrawn. Slide 19 redrawn around percentages (82% judged, 0.08% ghosts, 2.9% of bus gaps bunched; route ghost rates as multiples of the network rate; bunching bars coloured by value with the two peaks shaded). Slide 9: the public quality page is running (live with build checks; capture next), not planned; slide 35 says the same.
- PDF rebuilt 16 Dec on the Mac, after the review changes (b1011f9): lakehouse-deck.pdf is now v109 (54 pages). Kit v0.5.0 (c688f76) in a fresh scratch copy outside the repo with all six local patches; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Fixes made on the Mac: the claims register's R4-01 row lists "under 1 in 1,000 judged trips" (slide 19 takeaway); slide 24 markers 1 and 2 moved from y 0.37 to 0.35 (they crowded the Bites lines); slide 19 marker 1 moved from x 0.25, y 0.8 to x 0.36, y 0.75 (it covered "2,509" on the route 350 row, which check_markers did not flag). All 54 pages compared with v108 at full size in a private preview. Compressed PDF 9.2 MB, Ghostscript 10.08.0 (/ebook), SHA-256 001c00006e0b986f92a3a1a52a94eda24c6c58d5ba200be887a8c3547517e988.
- 16 Dec, after merging main b38d354 (PR 117, I-49): 15 Dec failed its first nightly build and was rebuilt clean on 16 Dec, so the live gate's earliest pass stays 18 Dec (I-49 row updated); the PDF and live HTML from 87348f4 stand.

## v110, 16 Dec 2026: Strathfield case study (main 01f03d3)
- New main slide 20 `strathfield` (Mike, via the case-study thread): "A night at Strathfield", trains towards Central on 15 Dec 10 pm to 1:30 am, from the committed story and walkthrough (PR 118). Tiles in percentages (55%, 0%, 100% against the network's 98.8%), outcomes by line, a platform board of every train from 10:45 pm, and TfNSW's alert quoted as the cause. Framed as one night, not a trend. Drawn by scripts/fig_strathfield.py; appendix contents redrawn for the new page numbers (55 pages: 30 main, 25 appendix).
- PDF rebuilt 16 Dec on the Mac from e1cb5af: lakehouse-deck.pdf is now v110 (55 pages). Kit v0.5.0 (c688f76) in the scratch copy outside the repo with all six local patches; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. One fix to get there: slide 20 marker 2 moved from x 0.62, y 0.42 to x 0.96, y 0.385 (it crowded the platform 4 crosses; now in the empty end of that row). Slides 2, 20 and 31 viewed at full size and the rest in a contact sheet; against v109 only slides 2 and 31 (page numbers) changed besides the new slide 20 and the footers. Compressed PDF 9.4 MB, Ghostscript 10.08.0 (/ebook), SHA-256 6954112e73ed0fdb8a17043de155c93fcdb59e3abd955b7c2d01da46f75574f9.

## v111, 16 Dec 2026: news sources on slide 20
- Slide 20 gets a face source line (Mike asked for the news links in the deck): TfNSW's alert first, then the two news reports that name the Gordon to Hornsby tree. The Sources slide gains three news links. Each was opened 16 Dec: N Globe and News USA Today report trains suspended between Gordon and Hornsby after a tree fell; The Watchers reports the storm and flooding only, so the face line no longer cites it for the tree. The same correction is made in docs/queries/WALKTHROUGH.md step 6 and the dashboard story.
- The kit's Sources layout holds at most 8 entries, so the storm sources get their own page, slide 55 `references-storm` (case-study page with the TfNSW alert, the walkthrough, then the three news links with what each says); slide 54 keeps its 8. Appendix contents redrawn (56 pages: 30 main, 26 appendix).
- PDF rebuilt 16 Dec on the Mac from aeeff59: lakehouse-deck.pdf is now v111 (56 pages). Kit v0.5.0 (c688f76) in the scratch copy outside the repo with all six local patches; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings; nothing shortened or moved. Slides 20 (source line), 31 (contents), 54 (Sources, 8 entries) and 55 (storm sources, 5 entries) viewed at full size; nothing clips. Compressed PDF 9.4 MB, Ghostscript 10.08.0 (/ebook), SHA-256 b010e1d82e8fcc2db2f248a222385a701260b61040b9a0ec7c0efa8f9a48f45d.

## v112, 17 Dec 2026: slide 20 timing correction
- PR 121 found that per-train departure times and "none over 1.4 min late" came from an unchecked query; `01` gives a measured time at Strathfield for only 3 of the 22 trains that ran. Slide 20's third tile now reads "22 of 22; only 3 with a measured time", and the platform 7 line says the trains were timetabled at most 15 minutes apart (not a measured wait). Alt text, notes and claims register updated; counts 22/15/3 of 40 unchanged.
- PDF rebuilt 17 Dec on the Mac from 93e9663: lakehouse-deck.pdf is now v112 (56 pages). Kit v0.5.0 (c688f76) in the scratch copy outside the repo with all six local patches; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings; nothing shortened or moved. Slide 20 viewed at full size; nothing clips. Compressed PDF 9.4 MB, Ghostscript 10.08.0 (/ebook), SHA-256 aefb364bbeb56e0514aca6b703be176d288aab2780b26ccff8cdfd83a76449e0.

## v113, 17 Dec 2026: terms slide and glossary (Mike)
- New main slide 5 `terms`, "Six terms to read the rest of this deck" (title and plain names chosen by Mike), after the problem slide: six tiles, plain name first, the repo's term underneath, one sentence and one example each (scripts/fig_terms.py). New appendix slide `glossary` before Sources: 15 terms in three groups (scripts/fig_glossary.py). One-line term notes on the architecture, final-results and Strathfield slides. Agenda entry "On the street, terms"; appendix contents redrawn and the Sources entry now reads "Sources", matching its slide (58 pages: 31 main, 27 appendix).
- Text pass (Mike, 17 Dec: long prose, parallel items): terms slide and glossary rewritten as short bullets and phrases; term notes cut to one short line each; summary subtitle one idea (launch date stays in Next step); analyst subtitle two facts, 'no public endpoint' moved to the takeaway; gold layer subtitle no longer repeats its title.
- Mac text edits (Mike's text-scan items 1 to 3): slide 3 approach as two bullet lines (the summary layout's approach frame holds two lines, so four bullets would not fit; Spark kept as "benchmark only"); slide 45 marker 1 as three bullet lines under "One question per grain:"; slide 7 note split into two lines (formula, then which train feeds). Bullets are typed • with line breaks; these fields have no list syntax in the kit. One fix forced by the build: the slide 25 takeaway overflowed its 3-line band once "No public endpoint at launch." was added, so that sentence moved to the end of marker 2.
- Kit: the local figure patch now keeps a figure clear of a face note (bottom 446 when a note and no caption or face source); before, the new notes on slides 11 and 20 printed over the bottom of their figures, which no check flagged. Slides 47 and 48 shrink slightly with it.
- Architecture figure (slide 11) and Phase 2 task list: the public quality page now shows as live (it has run since 10 Dec), redrawn by fig_arch.py and fig_phase_tasks.py.
- PDF rebuilt 17 Dec on the Mac from 65aa6cf (merged into the Mac text edits): lakehouse-deck.pdf is now v113 (58 pages). Kit v0.5.0 (c688f76) in the scratch copy with the six local patches plus a seventh, the note band above (kit-patch-7-note-band.diff in the scratch folder); engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slides 3, 5, 7, 11, 20, 21, 25, 32, 34, 45, 47, 48 and 55 viewed at full size. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 c823b6614f65937ffde6ae659d25e5fcfc4f84f2a58731a9ffe4da7f428ad0de.
- Slide 5 redrawn as one picture, 'One route, one morning' (Mike's pick, 17 Dec): four trips on one route show the outcomes, a bracket the checked trips, a brace the ghosts, a bus pair the gap and bunching, a strip the three layers. PDF rebuilt 17 Dec on the Mac from 58492b4 (slide 5 one-route picture): lakehouse-deck.pdf is v113 (58 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7 (note band); engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings; nothing shortened or moved. Slide 5 viewed at full size; nothing clips. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 1f7d7568e604b05643353d41bd5e2e016641d1d5cdd936550dc1f5ebdbf63f98.
- Slide 5 card check (Mike, 17 Dec): 'Trip we could check' now says capture covered the whole run and the operator was in the feed (D-038, D-048), not just 'due while watched'; 'Vanished' carries the repo term partial (fct_ghost_trip.ghost_kind); ghost number leads with 0.08%; bunching card adds 'overtakes count' and the 30 Nov to 10 Dec window. PDF to rebuild.
- Second card check (17 Dec): ghost card names both repo terms, missing (never seen) or vanished (partial); headway row defined in words; Answers read by all products, not only the dashboard; 82% kept once, in the left tile; timetabled-gap arrow measured from the front bus; row labels sit next to their bus. PDF to rebuild.
- Card bullets (Mike, 17 Dec): each card's definition lines are now bullets; the coloured last line is that term's size in the R4-01 window, now led by 'In 11 days:' (30 Nov to 10 Dec); left tile is the word 'checked', 82% appears once on the trip card. PDF to rebuild.
- Bottom strip (Mike, 17 Dec): left label 'Raw, cleaned, answers' removed (it repeated the box titles); each box now shows the repo term under its plain name (bronze, silver, gold), like the rows above. PDF to rebuild.
- Layer boxes (Mike asked for more detail, 17 Dec): two bullets each from docs/7_data_model.md: raw unparsed + kept on S3 (D-026); silver one row per change + newest 14 days in Iceberg (D-090); gold trip outcomes, ghosts, gaps + rebuilt nightly, read by every product (D-060). PDF to rebuild.
- Layer strip (Mike picked one bullet of each, 17 Dec): first bullet general, second (purple, ghost colour) follows route 292 trip 2744542 on 23 Nov: in no raw file, timetable row only in silver, never seen with high confidence in gold. PDF to rebuild.
- Glossary matched to slide 5 (17 Dec): judged = capture covered its whole run, operator in feed; outcomes row lists vanished/partial; ghost = missing (never seen) or vanished (partial). PDF to rebuild.
- PDF rebuilt 17 Dec on the Mac from 9abc0b1 merged with 5b2c2a8 (glossary wording) (slide 5 card bullets, 'In 11 days:' lines, layer strip with route 292 trip 2744542; terms.png as committed, not re-rendered): lakehouse-deck.pdf is v113 (58 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slides 5 and 55 (glossary) viewed; nothing clips. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 7a6583a3434dc7c07ef83f745bc2dfbaa56e28e572b5f809cafd88f12000cccf.
- Glossary polished (Mike, 17 Dec): slide 5 style, plain name with repo term in small caps beside it, a small mark per term, 18 terms in three groups of six (added timetable; raw, cleaned and answers split into three rows; outcomes row lists all four). PDF to rebuild.
- PDF rebuilt 17 Dec on the Mac from be422f8 merged with 27bb6e7 (ghost line as on slide 5) (glossary polish: 18 terms with marks, repo terms in small caps; glossary.png as committed, not re-rendered): lakehouse-deck.pdf is v113 (58 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slide 55 (glossary) viewed; nothing clips. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 b0c5115f0d949e6f132f181a45ddaf12a4c506c3b82a73027bdbd8f7b36c8587.

## v114, 19 Dec 2026: live gate passed, launch readiness

- Built from main 07f1cba (PRs 125 to 130 merged). Slides 3 summary (status 19 Dec, next line), 16 phases (pin at 19 Dec, Phase 4 card "Live gate passed 19 Dec"), 24 dashboard (rebuild times 1:37 and 5:43 pm), 30 next (step 1 done, title now the portfolio card), 40 phase4-plan (live gate done, read-through fixes, card text ready, deploy times), 53 decisions (98, to 18 Dec, D-099 in the feed-faults row). Figures: fig_phases.py, fig_next.py, fig_phase_plan.py, fig_table.py; phase1-3 plans and appx-borrowed re-rendered byte-identical. PDF to rebuild.
- Review fixes (Mac build check, 19 Dec): slide 3 replay figure is now the Phase 1 gate replay, 672 of 672 table-hours (R1-03), not the earlier 30 of 30 rehearsal; slide 40 ticks the decks (poster still to do), matching slide 30. PDF to rebuild.
- PDF rebuilt 19 Dec on the Mac from a4186a2 merged with a3bc665 (slide 3 gate replay, slide 40 decks ticked) (v114, on main 07f1cba; figures as committed, not re-rendered): lakehouse-deck.pdf is v114 (58 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slides 3, 16, 24, 30, 40 and 53 viewed; nothing clips. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 7f19a48af8a6fc118e2a50e1cd00765b58bea37fad6ac0a2d6d2e68a5515cfed.

## v115, 26 Dec 2026: review fixes

- Fixes from the poster thread's review: Wednesday 2 Dec; gold "by 04:00" now nightly from 10:30 am Sydney (slides 14, 34, 41); status pins at 26 Dec on slides 10 and 16; slide 14 draws the 60 s SLA, the 34.9 s peak p95 and status pills that match each card; launch-ready wording with no launch date (slides 3, 10, 16, 30, 40, Mike's pick); live gate 13 green days; 102 decisions and D-001 to D-103 (slides 53, 54); repo pinned at efe5f31 (slide 56); live work no longer marked planned (slides 11, 12, 15, 28, 33); slide 22 says "a second reader"; slide 8 draws this project in slate and drops two legend items and the in-between year labels; source and credit items say which slide each backs (slides 56 to 58).
- Figures re-rendered in the cloud with Pillow; the kit build and its three checks run on the Mac.
- PDF rebuilt 26 Dec on the Mac from 89cb5c3 (PR 144; figures as committed, not re-rendered): lakehouse-deck.pdf is v115 (58 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slides 3, 14, 16, 22, 30, 40, 53, 54 and 56 to 58 viewed; nothing clips, and the longer labels on 56 to 58 fit on one line. Compressed PDF 9.7 MB, Ghostscript 10.08.0 (/ebook), SHA-256 42c03ab6d831d1ddae205e23d38c7bdc853ac07d80ba343ab633e2459b6333cb.

## v116, 28 Dec 2026: host prices, site rebuild time, replay window

- Host prices as checked on 27 Dec (docs/15_phase4.md section 7): paid AWS about AUD 54 a month, Hetzner about AUD 26 to 40, replacing USD 40 to 57 and AUD 7 on slides 26, 29, 47 and 53. The AUD 7 estimate no longer holds after the 2026 price rises.
- Slide 24: the noon publish starts the site build, live about 12:25 pm Sydney (docs/17_workflow.md), replacing 1:37 and 5:43 pm.
- Slides 27 and 28: map replay is the last 7 days, not any past hour; the daily brief is marked live since 13 Dec. Slide 26: scope risk no longer names a launch date.
- Figures redrawn in the cloud with Pillow: fig_cost.py, fig_risks.py, fig_questions.py, fig_mvp.py, fig_angles.py, fig_table.py. Unchanged: status pins (26 Dec) and the live gate line (13 green days, 12 to 24 Dec, the last gate read). PDF to rebuild.
- After a first Mac build: slide 47 marker 3 moved clear of the longer price text and its note now compares the checked AWS price with the budget; slide 29 subtitle dated 28 Dec; slide 53 title no longer says the host is the only open decision (slide 29 also lists raw retention).

## v117, 28 Dec 2026: content review, 58 slides to 38

- Mike chose "Fix claims and shorten" after a content review. The main story is now 18 slides with results from slide 6; the appendix holds the method, the design as built, the plan and the sources.
- Corrected: route 292 is shown as a one-day anomaly set aside, not a finding (slide 29); results lead with ran, cancelled and ghost shares and state what was not checked (slides 3, 6); the raw archive is described as private, the results as public (slides 1, 4, 5); the hand-check is the author's (slide 29); gold, silver and bronze tables use the real names, with no prediction-error fact, dimensions or prediction-accuracy product (slides 22, 24 to 27); Iceberg is on the server's disk, not object storage (slides 24, 28); dashboard shots are from 28 Dec (slide 10); the "10 to 50 times" cost claim is gone (slide 28); the data dictionary counts are 41 and 545 (slide 23); the benchmark latency bars are labelled as two runs (slide 14).
- Cut: stakeholders, phase0, volume, risks, mvp, questions, next, progress, phase-tasks, phase1-plan, phase2-plan, phase3-plan, phase4-plan, gold-dryrun, medallion, scd2, platforms-fit, free-offers, deploy, deploy-adds, borrowed. New: limits (scripts/fig_limits.py).
- Chapters: Overview, Context, Results, Design, Next. The README architecture image was redrawn too ("Prediction error" is now "Stop arrivals and delay").
- Figures redrawn and viewed in the cloud with Pillow. PDF to rebuild.
- After a full read-through of the first Mac build (38 pages): Spark memory reads about 7 times, matching its bars; slide 33 says which two platforms cost 4 to 8 times more; slide 15 no longer lists miss counts that overlap; slide 23 no longer implies the whole lakehouse is open; slide 31 counts five phases; the cover says December 2026; slides 31 and 32 are both dated 28 Dec, after the last week drawn; slides 36 and 37 add the Sydney prior work, the platform prices and a newer repo commit.
- Layout: slides 16, 21 and 33 lose the figure title that left an empty band; appendix accents and topics match the contents page; the bunching mini-chart darkens 4 and 5 pm only; markers on slides 6, 28 and 29 sit on what they describe; snapshot counts on slide 20 are in ink.
- After the second Mac build (d5bc6b6, all checks 0): slides 31 and 32 place phases and gates on their real dates (slide 32 drops its phase bands, since phases overlapped); quota guard and quota labels no longer touch (slide 21); the 99% line clears the 100% label (slide 3); slide 20 loses its figure title and the empty band under it.
- After the third Mac build (650951e, all checks 0): slide 21 marker 2 moved clear of its label; slide 16's takeaway gives the decision and the credit runway, so December's rate (which included the Spark host) no longer sits beside the AWS price as if they were one figure.
- PDF rebuilt 28 Dec on the Mac from fe5939d (PR 145; figures as committed, not re-rendered): lakehouse-deck.pdf is v117 (38 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Slides 16 and 21 viewed; only slide 16 differs from the 650951e build. Compressed PDF 6.1 MB (6,052,644 bytes), Ghostscript 10.08.0 (/ebook), SHA-256 cf2f31f175ebcbaac47c58298e52234b6e985a68b93e82809a07360bfbb3a616.

## v118, 29 Dec 2026: Codex review wording fixes

- From docs/reviews/2026-12-29-codex-review.md: slides 3 and 6 date the hourly bunching figures 29 Nov to 12 Dec, apart from the eleven days of the rest of the slide; the publish guard stops a failed build, not any failed day (architecture slide and figure, gold slide); a bus over, not at, 150 km/h is quarantined; vehicle positions are every 15 to 30 s (architecture figure).
- Figures redrawn and viewed in the cloud with Pillow: fig_final_results.py, fig_arch_detail.py (both editions). PDF to rebuild.
- Slide 3 keeps its date on one line and the slide 22 drawing says "over 150 km/h". PDF rebuilt 29 Dec on the Mac from e3af5d2 (PR 146; figures as committed, not re-rendered): lakehouse-deck.pdf is v118 (38 pages). Kit v0.5.0 (c688f76) scratch copy with the six local patches plus patch 7; engine deck-kit 16d5ddf. check_deck problems [], audit_layout 0 findings, check_markers 0 findings. Against the v117 PDF only slides 3, 6, 11, 22, 24 and 27 differ; 3 and 22 viewed in this build, the other four in the first v118 build, which they match. Nothing clips. Compressed PDF 6.1 MB (6,055,563 bytes), Ghostscript 10.08.0 (/ebook), SHA-256 9d44fc7561b608335a06e745eb3b964d17ce6c7afcb589c1c26e6176e1450960.

## v119, 31 Dec 2026: deck kit 0.15.0, links and a new closing slide

- Kit 0.15.0 (9a96694) and engine 9d4f1ea replace 0.5.0 and 16d5ddf. One patch, named in kit-pin.json, carries the local changes. It is not in this repo because it quotes the private kit's code.
- Links: the agenda rows, the contents rows on slide 19 and the page numbers in the text open their slides. Sixteen appendix slides are joined to a main slide, each way: 31 and 32 to 3; 20 to 4; 29 to 6; 35 to 7; 30 to 10; 21 to 28 to 11; 33 to 16; 34 to 17. Their label at the top left now starts with the main slide's name. No slide moved.
- Slide 18 is the new closing slide: Result, Evidence, Next, the dashboard and the repo address. Numbers are the ones registered for slides 3, 6, 16 and 17. The headline is slide 10's title. The Druitt Street photo is cropped to a tall frame.
- Slide 19: the alt text describes the current contents, and the rows are text over the picture (project_layouts.py, fig_appendix_toc.py). Slide 18's speaker note lists the five appendix groups.
- Slide 3: the words in the four cards sit in the middle of the card beside their figure, which removes the uneven space under them.
- Checks on this build: check_deck problems [], audit_layout 0, check_markers 0, check_references 0, check_layout passes, check_public 0 findings in each of the three deck folders, PDFs included.
- Questions left open by check_layout, and why:
  - Slide 18, "use a different picture from the cover": the photos differ; the check counts the NSW logo, which is on both.
  - Slide 21, long note: kept, it defines the call count and which trains are in the feed.
  - Slides 24 and 32, no subtitle: kept, the diagrams use that space.
  - Slide 33, room for another insight: kept at two, no third point is needed.
  - Agenda labels differ from page labels on ten slides: kept, most agenda rows cover two slides.
  - Appendix order differs from the main slides' order (slides 20, 29, 31, 35): kept, the appendix is grouped by topic as on slide 19.
- Links tested in headless Chrome: all 116 links on the slide faces clicked, 91 to slides and 25 to websites, each opening its own target. The 116 links in the compressed PDF have the same targets. The first test found that links stacked on slides 8, 20, 36 and 37 covered each other; the patch now ends each link with its words.
- All 38 slides viewed at 1600 px. Against v118, 28 slides look different and slide 2 has links only; 1, 5, 9, 12 to 15, 36 and 38 are unchanged.
- lakehouse-deck.pdf is v119 (38 pages), 5,959,936 bytes, Ghostscript 10.08.0 (/ebook), SHA-256 99eb8fd06d6765c3cceedd1fd0ced02e28f454adab7a13ab9d2895adb9ac694e.

## v120, 31 Dec 2026: Codex review of v119

- Slides 18 and 6: the "1 bus gap in 20" line says weekdays, and slide 18 gives its own dates (29 Nov to 12 Dec), because R4-01's hourly table is not cut to the 11 days.
- Evidence dates in claims-register.md, DESIGN.project.md and sources.md now describe the measured results. Old slide numbers in sources.md and slide 7's notes corrected. Working-folder paths removed.
- Record: docs/reviews/2026-12-31-codex-review.md.
- Built with the kit, engine and patch in kit-pin.json. check_deck problems [], audit_layout, check_markers and check_references 0, check_layout passes with the open questions of v119, check_public 0 findings in the three deck folders. All 116 links clicked in headless Chrome. Page images differ from v119 on slides 6 and 18 only; both viewed. lakehouse-deck.pdf is v120 (38 pages), 5,959,984 bytes, SHA-256 814209e36d02a6187c34b71b800e42efe905afb1f487358872032abaebc3092e.

## v121, 1 Jan 2027: live gate wording

- Slide 31: "13 green days to 24 Dec" replaced by the gate pass itself, 7 green days from 12 to 18 Dec, in the subtitle, the Phase 4 card and the alt text. The streak ended on 27 Dec, red on metro capture (I-55). The status pin now reads 31 Dec. Figure redrawn with fig_phases.py.
