# Progress deck

A living log of the whole project: phase status, the day-by-day timeline, the Phase 0 and Phase 1 gates, every incident paired with its fix, Phase 2 and 3 results, the data dictionary, every decision, every pull request, the evidence index and open items. It is separate from the presentation deck in [../lakehouse/](../lakehouse/), which it never changes.

- Built PDF: [output/progress-deck.pdf](output/progress-deck.pdf), 16:9, one slide per page.
- Interactive HTML: published as a private Claude artifact, https://claude.ai/artifact/3D5YTpF2wYyxxU7y2UekMv (ask Mike for access). The HTML build is not committed.

Text alignment, cell padding, header and colour rules: [DESIGN.md](DESIGN.md).

## Sources

| What | Where |
|---|---|
| Incidents and the open problems | [docs/10_incidents.md](../../docs/10_incidents.md), read at build time |
| Which decisions were amended | [docs/3_decisions.md](../../docs/3_decisions.md) rows that say "amends D-nnn" |
| Everything else | [progress.json](progress.json) |
| Fonts, TfNSW and UTS marks | [../lakehouse/assets/](../lakehouse/assets/) (Google Sans under SIL OFL; see its PROVENANCE.md) |
| Phase 3 example figures | [assets/examples/](assets/examples/) |

## Update with each pull request

1. A new problem: add a row to `docs/10_incidents.md` (I-nn, or O-nn while open). The deck picks it up.
2. New progress: edit `progress.json`: `meta` (version, `as_of`, `repo_commit`), `kpis`, `phases`, `timeline` (one block per UTC day), `decisions`, `prs`, `evidence`, `open_items`, `next_steps`, and a `changelog` row. A number goes in only once it is committed in this repo. For slide 4, add a `key` (a short text with one **bold** term) to the week's most important timeline items, four a block at most; each phase carries `points`, three short bullets. A new open problem or playbook step also needs its short wording in `open_short` or `playbook_short` (slide 13); a Phase 1 or 2 work item shows on slides 15 and 16 only if it has a `key` pair (name, result).
3. Build from the repo root:

   ```bash
   python3 decks/progress/build.py --pdf
   node decks/progress/qa_check.js   # lists anything clipped or below the footer
   ```

   The PDF needs Chrome or Chromium (set `CHROME_BIN` if it is not found). `qa_check.js` needs Playwright; the cover's two "side" hits are expected (the cover bleeds to the edge).
4. Commit `progress.json` and `output/progress-deck.pdf` in the same pull request, and republish `output/progress-deck.html` to the artifact link above.

## Image credits

Credits stay off the slide faces, as in the presentation deck.

- Cover photo: `decks/lakehouse/assets/project/close-druitt.jpg`, -wuppertaler, [AUS Sydney, Central Business District, Druitt Street 004](https://commons.wikimedia.org/wiki/File:AUS_Sydney,_Central_Business_District,_Druitt_Street_004.jpg), Wikimedia Commons, CC BY 4.0, cropped.
- TfNSW logo and mode symbols: © State of New South Wales (Transport for NSW), used with TfNSW's agreement.
