# Tools deck

A screenshot of every tool the project runs on, one slide each, with one line on what we use it for (Mike, 12 Dec 2026). It is separate from the presentation and progress decks and never changes them.

- Built PDF: [output/tools-deck.pdf](output/tools-deck.pdf), 16:9, one slide per page. The HTML build is not committed.
- Build needs Pygments (SQL colours; plain text without it).
- Slides: cover, contents, an overall architecture flow, then five chapters (Collect, Lakehouse, Products, Engineering, Agents). Each chapter opens with its flow chart (Collect: Phase 0; Lakehouse: Phases 1 and 2; Products: Phases 3 and 4, and a normal day of the once-a-day chain; Engineering: how code ships; Agents: who writes and who reviews), then one screenshot slide per tool. A sixth chapter, Case study, walks through the Strathfield to Central queries of 15 Dec 2026 (docs/queries): a flow, how to run, one slide per query with its full SQL read from docs/queries, the values to set, the output and what you should get, then the news check; its text is in case-strathfield.json. While a screenshot is missing, an appendix lists what to capture; v4 has none missing.

## Design

The deck follows the progress deck's rules in [../progress/DESIGN.md](../progress/DESIGN.md): 1280 x 720 slides, a section tracker left of the TfNSW and UTS logos, chapter eyebrow with the tool as its crumb, a headline that states the point, green tick and red cross circles on points (prefix a point with "x " for a cross), Google Sans, and a contents page with numbered chapter cards and a square strip. Status colours: teal captured, grey still to capture. Flows come from `phases[]` and `flows[]` in tools.json. Step and chip colours follow `purposes` (slate source and storage, plum compute, bronze/silver/gold layers, blue products, ochre checks and alerts, ink engineering and agents); teal is kept for a passed gate. Each tool chip shows its logo and links to its slide; NEW marks a tool's first phase; a dashed card is a side path (Spark benchmark, daily brief).

## Sources

| What | Where |
|---|---|
| Tools, one-line uses, points, decisions, screenshot status | [tools.json](tools.json) |
| Screenshots | [assets/shots/](assets/shots/) |
| Captured terminal output, drawn as text | [assets/terminal/](assets/terminal/) |
| Fonts, TfNSW and UTS marks | [../lakehouse/assets/](../lakehouse/assets/) |

Each tool has a `status`: `captured` (a real capture of the tool), `preview` (an interim design preview, to be swapped for the live page) or `todo` (a placeholder that says what to capture).

## Add or replace a screenshot

1. Never capture a secret: no API key, ntfy topic, `.env` line, AWS account ID, instance ID, IP address or email address. Crop or blur them before the file goes in the repo.
2. Save the file in `assets/shots/` as a JPEG about 1600 px wide (a 1440 x 900 window at device scale 2, resized). A browser shot is cropped from the top to fill a 16:9 frame.
3. In `tools.json`, set the tool's `shot` to the file name and `status` to `captured`; for terminal output, save the text in `assets/terminal/` and set `terminal`.
4. Build from the repo root and commit `tools.json`, the asset and `output/tools-deck.pdf`:

   ```bash
   python3 decks/tools/build.py --pdf
   ```

   The PDF needs Node and Playwright's Chromium.

## Captures so far

- Terminal: `collector --check-config` (dummy key, URL host trimmed), `docker compose config --services`, `dbt ls`, `ruff` and `pytest`, first run on 964834b on 12 Dec 2026; `dbt ls`, `ruff` and `pytest` run again on 42e4df4 on 28 Dec 2026.
- Phase report R3-02, rendered with `python -m transit_lakehouse.reports`.
- Mac, signed-out headless Chromium at 1440 x 900 @2x, 12 Dec 2026: GitHub repo, closed PRs and Actions; the benchmark report and the Codex and Antigravity review records.
- Live dashboard, signed-out browser on the Mac at 1440 x 900, 28 Dec 2026: home, ghosts, bunching, punctuality, replay and daily brief.
- Nice to have: Codex CLI and Antigravity running in their own windows (the slides show their review records).

## Logos

TfNSW, Python, AWS, Iceberg, dbt, DuckDB and Spark logos are the presentation deck's copies in `../lakehouse/assets/`. Docker, GitHub, GitHub Actions, Cloudflare Pages, pytest, ntfy, Claude and Google Gemini (for Antigravity) are from Simple Icons 16.41.0 (CC0) in `assets/logos/`, in each brand's colour; the marks belong to their owners and are used only to identify the tools. Evidence, Codex, our own pages and reports have no logo.

## Image credits

Credits stay off the slide faces. TfNSW logo and mode symbols: © State of New South Wales (Transport for NSW), used with TfNSW's agreement.
