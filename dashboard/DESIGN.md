# Dashboard design

The public site's look, so new pages match. It follows the project decks and poster (`lakehouse-deck/DESIGN.project.md` in the project files) and adapts them for a web page that people scan and operate.

## Concept

A transit departure board read in daylight: a slate ink on a white page with a faint blue-grey ground for figures, one blue for anything you can press, and colour on data only where it carries meaning.

## Tokens (`pages/+layout.svelte`, `evidence.config.yaml`)

| Token | Light | Dark | Use |
|---|---|---|---|
| `--ink` | `#14222D` | `#EEF3F6` | headings, figures |
| `--ink-2` | `#2A3843` | `#D3DDE4` | body text |
| `--muted` | `#5B6A76` | `#94A4B0` | labels, notes |
| `--line` | `#DCE3E8` | `#283642` | rules, card borders |
| `--ground` | `#F3F6F8` | `#16212A` | figure cards |
| `--press` | `#32658A` | `#86B4D8` | links, eyebrows (deck blue) |
| `--done` | `#2E6B66` on `#E8F2F0` | `#7CC3BB` | the "ran" figure, passing checks (deck teal) |
| `--watch` | `#896521` on `#F6EFE0` | `#D9B464` | the early-results notice (deck ochre) |

The Evidence theme (`evidence.config.yaml`) sets the same values for its own components.

## Type

Google Sans (OFL, `static/fonts/`, the decks' face) for everything, with Inter and the system UI as fallbacks. Page questions are 1.6 to 2.4 rem bold; section heads 1.35 rem with a rule above; running text at most 68 characters wide; digits tabular in figures and tables.

## Data colour

- Transport modes always use the TfNSW mode colours: Bus `#00B5EF`, Trains `#F6891F`, Metro `#00959A`, Light rail `#EE343F`, Ferries `#5AB031`. Modes not collected yet are grey `#B9C0C7`.
- Every other data encoding uses Viridis (the theme's default palette and colour scale).
- Status colours (teal done, ochre watch, red risk) are never used for data series.

## Page pattern

1. `hide_title: true` and a `.lede`: an eyebrow with the product name, the page's question as the heading, one paragraph of context.
2. Headline figures as one `.figures` row; the lead figure takes the teal ground.
3. One `.notice` at most, for scope or caveats.
4. Sections with a short sentence saying how to read the chart, then the chart or table.
5. Definitions as a `.terms` grid, page links as `.next` cards.
6. Every page with data carries an `.edition` line under the lede: the days covered and a link to how trips are classified (on Quality, the build time in Sydney time).
7. Filters sit together under the lede with a `.caption` saying what they apply to. Supporting tables, exact rules and full audit lists go in `<details>`, so the page reads top-down without them.

## Report card and analyst pages (11 Dec 2026)

Mike chose a mix of two sample layouts: a report card for the home page and an analyst console for Ghost trips and Bunching.

- **Home (report card):** the question with its answer as the heading (worked out from the data: "Almost always." at 98% or more, and the worst mode named when it ran under 97%), one teal verdict panel (the share that ran, the other trips broken down, the worst mode's finding), a mode table with one square per service day (reversed Viridis, six fixed steps of trips cancelled or flagged per 1,000 checked), then three findings whose headings state the result: the worst day, the weekday bus bunching peak, the route that bunched most. The fine print and definitions sit in one "How to read these numbers" disclosure.
- **Analyst pages:** the filters in one `.toolbar`, a `.figures` row whose cards carry a trend line per service day (`.spark`, an inline SVG), and charts in a `.grid2` two-column grid that stacks below 860 px.
- Charts drawn in HTML (`.columns`, `ol.bars`) are for small fixed sets (days in the edition, the top six routes); anything a reader filters stays an Evidence chart.

## Progress deck alignment (12 Dec 2026, Sydney)

Mike asked for the dashboard to follow the progress deck's design (`decks/progress/DESIGN.md`), the way large design systems keep one spacing grid, one type scale and colour that always means something.

- **Chapters.** Each page is a chapter with a number and colour, as in the deck: Overview slate `#526174`, Ghost trips plum `#825578`, Bunching radar blue `#32658A`, Map replay ochre `#896521`, Data quality teal `#2E6B66`, About grey `#7A858F`. A section tracker (numbered cells with a rule above, the current one thick on a pale fill) opens every page; the colour also marks the eyebrow and the top rule of every figure card (`--chapter`, set in `+layout.svelte`).
- **Ink and cards** use the deck values (`--ink #1B2430`, `--muted #5A6370`, `--line #D8DEE3`, `--ground #F4F5F6`); cards are square with a 3 px top rule.
- **Colour with a meaning.** Amber `--amber` marks the one value to look at (the worst day's bar, the worst mode's row); teal stays for passed checks only; red is for markers and failures; data stays Viridis or TfNSW mode colours.
- **Takeaway band** (deck `.tkb`): pale yellow with a gold left rule, a "Takeaway" label and red numbered markers, every sentence worked out from the data. One per page, under the headline figures.
- **The ghost** from the deck (22 × 24, filled for never seen, outlined for vanished) marks the Ghost trips eyebrow, its figures and its page card.

## Tables and charts

- Tables lead with the outcome: the thing being judged, then the share flagged, then counts, then context columns (mode, operator, ids). Plain-English column titles, no `colorScale` on shares.
- Rankings are counts of events, not league tables: say so in a caption. Tables are `sortable=false` when the order is the point.
- Mode colours go to charts as `[light, dark]` tuples so dark mode keeps the exact TfNSW hues; other categorical charts use a named palette from `evidence.config.yaml` (`hotspots` is four Viridis steps for the bunching map).
- Charts take `echartsOptions` for the chart font, and hour axes are numeric 0 to 23 labelled `HH:00` every three hours. Shares from fewer than 50 observations are left as gaps, not plotted.
- Times and dates for display are formatted in `sources/*.sql` (node DuckDB has time zones; the browser's does not).

## Status and accessibility

- Status shows in form and words, not colour alone: the Quality page opens with one notice, ochre when checks need review (linking to them) and teal `.notice.ok` when all passed.
- A skip link to the main article, a visible focus outline on everything you can press, and underlined links in running text.
- The map replay (`static/replay-map/`) uses the same tokens and face, follows the dashboard's light/dark switch (Stadia Alidade Smooth or Smooth Dark tiles, D-074), has 44 px controls, a status line for loading and errors, and a slider that reads its Sydney time to screen readers.

## Palette and type (12 Dec 2026, Sydney)

Mike chose a violet + Viridis palette and a Google research-page pass
(after DeepMind's SIMA 2 post and the CROSSBOW project page).

- **Brand and anything you press: ghost violet**, #482677 light,
  #B48FD9 dark, #EDE7F6 pale. It is Viridis's second step, so the brand
  and the charts are one family. Every page uses it; the per-page
  chapter colours are retired on the site (the progress deck keeps
  them).
- **Amounts: Viridis.** In light mode the scale stops at #B5DE2B,
  because #FDE725 vanishes on white; dark mode keeps the full scale.
- **Modes: TfNSW mode colours**, as before.
- **Amber #D98E04 only as "look at this one"** on grey or violet
  figures, never on a Viridis chart. Teal only for "passed".
- **One meaning per chart:** violet means ghosts in a figure, so a ghost
  chart doesn't also use Viridis's violet end for "low".
- **Type: Google Sans Flex** (SIL OFL, latin subset 400/500/700 in
  static/fonts). Body text 500, headings 500 with -0.02em tracking,
  text column 720 px, figures full width.
- **Menu:** a sticky row of pills under the top bar. Evidence's `<main>`
  has `overflow-x: hidden`, which breaks sticky; the layout sets it to
  `clip` with `min-width: 0`.
- **Top bar is solid** (Evidence's default is 90% white with a blur,
  which let content show through). Footer holds only the disclaimer,
  source link and credits.

## Daily brief (12 Dec 2026, Sydney, D-091)

- **A news page, not a dashboard.** `/brief` reads top-down like a
  short article: the day's summary headline is the page heading and its
  sentences the lede; then Ghost trips, Bunching and Data quality as
  numbered lists (violet markers, ochre "!" for flags); each section
  ends with a link to the page that shows the detail.
- **Every sentence comes from `gold/brief.py`.** The page lays the text
  out and never writes numbers of its own, so wording changes happen
  in Python, with tests.
- **Flags lead when there are any:** an ochre notice under the edition
  line says how many and links to them; a clean day shows one teal
  `.notice.ok`.
- **Archive:** one row per service day, newest first (short date in
  violet, the summary headline, an ochre pill with the flag count).
  Dated pages carry Day before / Day after links; the pill menu keeps
  "Daily brief" lit on them.
- Components live in `components/` (`BriefDay.svelte`), shared by
  `/brief` and `/brief/[day]`.
