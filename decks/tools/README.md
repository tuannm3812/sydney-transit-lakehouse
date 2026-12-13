# Tools deck

A screenshot of every tool the project runs on, one slide each, with one line on what we use it for (Mike, 12 Dec 2026). It is separate from the presentation and progress decks and never changes them.

- Built PDF: [output/tools-deck.pdf](output/tools-deck.pdf), 16:9, one slide per page. The HTML build is not committed.
- Slides: cover, contents (every tool with its screenshot status), a Phases chapter (the presentation deck's architecture figure, then one flow chart per phase: its steps, the tools each step used, the tools around it, which tools were new in that phase, and its gate), one slide per tool in five chapters (Collect, Lakehouse, Products, Engineering, Agents), and an appendix of screenshots still to capture.

## Design

The deck follows the progress deck's rules in [../progress/DESIGN.md](../progress/DESIGN.md): 1280 x 720 slides, a section tracker left of the TfNSW and UTS logos, chapter eyebrow with the tool as its crumb, a headline that states the point, teal ticks for what is done, Google Sans, and a contents page with numbered chapter cards and a square strip. Status colours: teal captured, grey still to capture. Phase flows come from `phases[].steps` and `phases[].around` in tools.json; each tool chip links to its slide, and a dashed step (the Spark benchmark) ran on demand only.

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

- Terminal: `collector --check-config` (dummy key, URL host trimmed), `docker compose config --services`, `dbt ls`, `ruff` and `pytest`, all run on 964834b on 12 Dec 2026.
- Phase report R3-02, rendered with `python -m transit_lakehouse.reports`.
- Mac, signed-out headless Chromium at 1440 x 900 @2x, 12 Dec 2026: GitHub repo, closed PRs and Actions; the benchmark report and the Codex and Antigravity review records; the live dashboard's home, ghosts, bunching and replay pages.
- Still to capture: see the deck's appendix slide (TfNSW page, which blocks headless browsers; consoles behind Mike's sign-ins; server terminals; the /brief page once it ships).

## Image credits

Credits stay off the slide faces. TfNSW logo and mode symbols: © State of New South Wales (Transport for NSW), used with TfNSW's agreement.
