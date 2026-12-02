# Codex design study of the public dashboard, 2 Dec 2026

Codex CLI 0.163.0, model gpt-6-astra, reasoning effort ultra, web search on,
read-only, run on Mike's Mac on 2 Dec 2026 (Sydney) at Mike's request. Input:
the dashboard source at 3d051bc and ten screenshots of the real-data build
(light, dark and 390 px). It compared the dashboard with public transit and
statistics dashboards and proposed 10 changes (P1.1 to P2.10). The report is
kept verbatim below.

## What happened to each item

| Item | Status |
|---|---|
| P1.1 Edition line and outcome explanation | Done: `.edition` line on every data page; home caption for cancelled and unjudged trips; flag wording "a lead, not proof" |
| P1.2 Exact colours, Google Sans everywhere | Done: mode colours as `[light, dark]` tuples, `hotspots` palette in the config, chart font via `echartsOptions`, Evidence UI font variables, the face self-hosted in the replay too |
| P1.3 Ghost filters govern the whole page | Done: route and operator queries follow the Kind filter; caption says the filters apply to everything |
| P1.4 Outcomes first, audit columns behind disclosure | Done: outcome-first tables on every page; full route table, exact rule and audit list in `<details>` |
| P1.5 Quality summary reflects failures | Done: status notice before the cards (ochre with a link when checks fail, teal when all pass); check names in plain English; build time in Sydney time |
| P1.6 Hourly chart contract | Done: Ghosts uses `HH:00` category labels; Bunching uses a numeric 0 to 23 axis, gaps under 50 observations, and the page's mode filter |
| P1.7 Replay selection, failures, pair count | Done: checked fetches, a selection version guard, a status line, advance only while playing and not loading, pairs counted by mode and trip ids; tested with synthetic hours, including a 404 |
| P2.8 Hotspot map investigable | Done: click tooltips with mode and region, a mode filter, the map as a table in `<details>` |
| P2.9 Replay theme, controls, time | Done: follows the dashboard's theme switch, Stadia dark tiles in dark mode, 44 px controls, compact phone panel, slider `aria-valuetext` |
| P2.10 Methodology and navigation | Done for About (`hide_toc: false`, sections reordered) and a skip link on every page; the table of contents stays off on the other pages, which are short |

---

**Sydney timetable honesty — design and front-end review**  
2 December 2026

The strongest improvements are to make **data coverage, uncertainty, filter scope and the important table columns visible at the point of use**. Keep the restrained typography, question-led page titles and existing colour system.

I reviewed all ten screenshots, the six Markdown pages, layout, configuration, `DESIGN.md`, replay viewer, relevant public-extract code and installed Evidence components. The project pins **Evidence 40.1.8 and core-components 5.4.2**. No files were modified.

This is a screenshot and source audit, not a completed browser accessibility test. Reference-site research used public pages and first-party interface documentation; inaccessible interactive features are identified below.

---

**1. Reference sites and patterns worth borrowing**

| Website | Specific patterns that work | Application here |
|---|---|---|
| **[TransitMatters Data Dashboard](https://dashboard.transitmatters.org/)** | Rider-oriented entry points organise service, speed and ridership; metric summaries lead into deeper investigation; headway analysis explains the measure and acknowledges collection gaps. Its [product explanation](https://transitmatters.org/blog/transitmatters-launches-all-new-data-dashboard) documents the investigation structure. | Connect overview → route → stop/direction → underlying evidence. Keep collection limitations beside the relevant measure. |
| **[MBTA service reliability](https://www.mbta.com/performance-metrics/service-reliability)** | Reliability is expressed through passenger experience; Daily/Monthly views establish the aggregation window; performance percentages are accompanied by passenger volume and an explanation of updates. These patterns are documented in [OPMI’s dashboard guide](https://www.opmidatablog.com/latest-posts/introducing-excess-trip-time); the live dashboard could not be directly inspected. | Put period and denominator beside each headline. Borrow the explanation pattern, while retaining your trip-based measures: passenger-weighted reliability requires data this site does not have. |
| **[TransitCenter Equity Dashboard](https://dashboard.transitcenter.org/map)** | Explicit date, time-period and trip-option controls; separate Map, Charts and Data destinations; a detailed [methodology page](https://dashboard.transitcenter.org/about) clearly states that its measures describe scheduled service and exclude cancellation effects. | Make filter scope predictable, provide non-map exploration and state exactly what observations can establish. |
| **[Transit’s departure-state interface](https://help.transitapp.com/article/445-how-to-track-departures-on-your-transit-line)** | Distinguishes real-time from scheduled departures; separates “Cancelled” from “Likely cancelled”; exposes location-update age and provenance. This is an official guide to its mobile interface, rather than a web dashboard. | Use explicit observed, inferred and confirmed states. A missing feed observation should never acquire the certainty of an agency-confirmed cancellation through its label. |
| **[Our World in Data Grapher](https://ourworldindata.org/grapher/life-expectancy)** | Each measure carries definition, unit, date range, update date and source; downloads distinguish full data from displayed data; its [documented interface](https://ourworldindata.org/redesigning-our-interactive-data-visualizations) connects chart, map and table views. | Give each chart a small, consistent context and provenance block. Offer a table of the same observations, not merely a related aggregate elsewhere. |
| **[ONS Explore Local Statistics](https://www.ons.gov.uk/explore-local-statistics/)** | Supports entry by place or indicator; [indicator pages](https://www.ons.gov.uk/explore-local-statistics/indicators/gross-disposable-household-income-per-head) establish definition, source and publication date; chart subtitles specify measure, geography and period, with table/download alternatives. | Support “find my route” alongside “explore ghost trips.” Make chart titles and subtitles self-sufficient. |
| **[USAFacts Data Source Dashboard](https://usafacts.org/data-source-dashboard/)** | Gives source health a dedicated destination; records publishing agency and expected release frequency; explicitly identifies delayed or removed sources. The containing page was inspected; the embedded Power BI interface was not. | Explain freshness and collection coverage separately from analytical test results. A successful build does not necessarily mean recent or complete observations. |
| **[Transportation for America: State of the System](https://t4america.org/data-hub/)** | Provides topic and geographic entry points; offers dropdown selection alongside maps; its [usage guide](https://t4america.org/data-hub/about-the-data-and-how-to-use-it/) documents underlying tables, exports and full-screen views. | Let users reach the same information without manipulating a map. Make headline figures useful entrances to evidence. |

The most relevant combination is Transit’s careful evidence language, TransitMatters’ investigation structure, and ONS/OWID’s chart context and provenance.

---

**2. Cross-site findings**

**Visual hierarchy and spacing.** The question-led headings, restrained cards, readable prose width and consistent section rules are good foundations. The imbalance is between generous introductory prose and dense evidence: substantial reading precedes charts, while the tables compress their answers into roughly **12.7px text**, the installed DataTable default. Preserve the whitespace around sections; simplify introductions and give tables more readable type and fewer primary columns.

**Typography.** Google Sans is correctly self-hosted and applied to page text. It does not cover everything:

- ECharts’ installed theme specifies Inter.
- Some Evidence controls use `--ui-font-family`.
- The replay explicitly uses `system-ui`.

These are source-confirmed inconsistencies with `DESIGN.md`.

**Contrast.** The main text palette is sound. Calculated WCAG contrast ratios from the configured solid colours are:

| Colour pairing | Ratio | Assessment |
|---|---:|---|
| Light muted text `#5B6A76` on white | 5.57:1 | Passes normal-text AA |
| Dark muted text `#94A4B0` on `#0F171E` | 7.06:1 | Passes normal-text AA |
| Bus on white | 2.37:1 | Below 3:1 for required graphical information |
| Trains on white | 2.47:1 | Below 3:1 |
| Ferries on white | 2.73:1 | Below 3:1 |
| Metro / Light rail on white | 3.64 / 4.04:1 | Suitable for required graphical marks; insufficient for normal-sized text |
| Light / dark separator against page background | 1.30 / 1.46:1 | Fine for decoration; insufficient if the sole necessary control boundary |

AA requires 4.5:1 for normal text, 3:1 for qualifying large text, and generally 3:1 for graphical information necessary to understand content. These measurements identify risks, not a blanket failure of every chart using these colours. Preserve TfNSW fills and add contrasting boundaries, labels and equivalent data views. [WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html).

Viridis also needs contextual treatment: its purple endpoint has only about **1.19:1** against the dark page, and its yellow endpoint about **1.26:1** against white. A perceptually ordered palette does not automatically provide sufficient boundary or text contrast.

**Colour consistency.** Evidence transforms standalone hex colour strings in dark mode. Consequently, current chart `seriesColors` do not reliably preserve the exact TfNSW values, while the CSS mode chips do. The inline bunching-map palette is also transformed. Explicit light/dark values fix this.

**Tables and mobile.** Horizontal table scrolling already exists. The problem is the column order and weak discoverability: mobile users initially see identifiers while the outcome columns sit off-screen. A horizontally scrolling data table is not automatically a WCAG reflow failure; tables and maps have exceptions. The surrounding content and individual cell content still need to reflow appropriately. [WCAG reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html).

**Navigation and keyboard access.** The desktop page list is concise, but “Overview” is always bold while the actual active page is distinguished primarily by colour. The installed sidebar links lack `aria-current`. Long pages have no local contents navigation because `hideTOC={true}` is global. On mobile, site identity disappears into the menu and useful destinations are separated by lengthy scrolling.

Evidence’s installed table sorting also attaches mouse clicks to header cells without equivalent keyboard controls or `aria-sort`. A stock DataTable should therefore not be described as a complete accessibility solution.

**Controls.** Small search boxes, pagination and replay controls warrant touch testing. WCAG 2.2 AA’s minimum is **24×24 CSS pixels**, subject to spacing and other exceptions; **44px** is a sensible usability target for the main touch controls, not the AA minimum. [WCAG target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

**Loading and empty states.** Many Evidence components already supply `emptySet=pass` and messages. Their meanings need refinement:

- No published data.
- No eligible observations.
- No matching search results.
- Eligible observations with zero events.
- A failed request.

These should not all look like “No data,” nor should absence of data appear as zero incidents.

---

**3. Page-by-page critique**

**Overview — [`dashboard/pages/index.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/index.md>)**

| Element | Finding and consequence |
|---|---|
| Introduction | Polling cadence occupies the prime explanatory paragraph. A first-time reader needs the covered dates, what “checked” means and whether this is a current or published historical edition sooner. |
| Edition notice | Coverage dates appear only while `service_days < 7`. Once that condition stops being true, the homepage loses its prominent period label. This is particularly risky beside “live feeds.” |
| Four headline cards | Three describe trip outcomes; the fourth describes bunching events. They look like one comparable set but have different denominators. Cancelled trips are omitted, so the visible trip outcomes do not reconcile to 100%. |
| “The route that lost the most trips” | This overstates what feed evidence establishes. The project’s own methodology says never-seen trips are candidates, not proof of a vehicle failing to run. |
| Mode chips | They resemble selectable filters but are static list items. “Trains” appears even though the pictured edition’s judged-mode table contains no trains. Collection coverage and analytical eligibility are being conflated. |
| By-mode table | Mobile initially hides the ghost-share column. The auto-scaled heatmap makes 0.37% appear maximally intense without explaining that colour is relative to this small table. |
| Navigation cards and glossary | Both work well, including their mobile stacking. They arrive late; a short route into Ghost Trips and Bunching near the headline would improve task access. |

**Ghost Trips — [`dashboard/pages/ghosts.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/ghosts.md>)**

| Element | Finding and consequence |
|---|---|
| Main question | “Which trips never turned up?” is stronger than the observations. “Which timetabled trips were missing from the live feed?” better matches the evidence. |
| Kind filter | It filters `by_hour` and `trips`, but not `routes` or `operators`. A user selecting “Vanished” can still see a route leaderboard dominated by never-seen trips. Nothing explains this scope difference. |
| Route ranking and search | SQL limits results to 50 before the table’s search operates. Search therefore means “search these 50 ranked routes,” rather than “find my route.” The title and search field do not disclose that limitation. |
| Mobile route/operator tables | Route results initially expose Mode, Region, Route and Operator; operator results expose Checked but hide the reliability measures. The screen contains a great deal of information without its principal answer. |
| Hourly chart | Counts answer “when were the most flags?” They do not establish “when was a trip most likely to be flagged,” because scheduled volume varies by hour. State the distinction. |
| Trip-level evidence | Confidence definitions are useful but lengthy and separated from each row. The mobile trip table hides Kind and Confidence—the most important interpretation fields. “117.0 of 125.0” also adds unnecessary decimal noise. |

**Bunching Radar — [`dashboard/pages/bunching.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/bunching.md>)**

| Element | Finding and consequence |
|---|---|
| Opening explanation | Two substantial explanations precede the map. Lead with the rider-facing definition; put the exact eligibility thresholds into a nearby disclosure or compact caption. |
| Hotspot map | Overlapping route-stop circles make central Sydney difficult to interpret. There is no mode or route filter, and opposite directions are aggregated. The selected stop’s mode/region are available in SQL but omitted from its configured tooltip. |
| Map legend | Colour explains share, while size represents counts; only the colour scale has a visible numerical key. Readers must remember the size definition from prose. |
| Map access | Hover is the configured tooltip interaction. The route and event tables below do not reproduce the stop-level map’s data, so they are not equivalent alternatives. |
| Hour chart | The screenshots show truncated, apparently scrambled hour labels. Current source already uses numeric hours and numeric ordering, so an alphabetical SQL-sort defect is **not established**. However, `xMin` and `xMax` are unsupported on the pinned public LineChart wrapper and are ignored. |
| Excluded hours and modes | The query removes hours below 50 gaps and modes with no bunching. Absence can consequently mean insufficient observations or no bunching. A line may also connect across omitted hours. Those meanings need separation. |
| Route ranking | “Stops bunched,” “Closest” and “Planned” are medians in SQL, but the headings omit that fact. Ranking by event count also favours busier routes; describe it as frequency of detected events, not an overall reliability league table. |

**Map Replay — [`dashboard/pages/replay.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/replay.md>) and [`static/replay-map/index.html`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/static/replay-map/index.html>)**

| Element | Finding and consequence |
|---|---|
| Description | “Every vehicle position” overclaims: the exporter samples positions, and the viewer interpolates motion between them. The viewer also interpolates across arbitrarily long gaps. Smooth motion can imply stronger observational continuity than exists. |
| Theme and font | The iframe follows OS colour preference, uses its own tokens and system font, and always requests the light basemap. The dashboard theme switch does not govern it. |
| Playback transitions | After `t >= 3600`, `tick()` calls `nextHour()` on every animation frame until a response resets time. That can request and advance through multiple hours. Unsequenced responses can overwrite a newer selection. |
| Failure state | Hour requests lack HTTP checks and error handling. Index failure is presented as “No replay data,” and an unavailable bunches file becomes an empty array—visually indistinguishable from no bunching. |
| Bunched-pair count | `floor(uniqueTripIds / 2)` is not a pair count. Simultaneous A–B and B–C events produce three unique trips but two pairs; the display reports one. |
| Mobile and accessibility | Fixed 680px height and an overlaid control panel need narrow-screen testing. The slider exposes seconds rather than Sydney clock time. Vehicle details are available through picking tooltips without an equivalent keyboard-accessible list. The titled iframe, native labels and standalone link are good existing foundations. |

**Data Quality — [`dashboard/pages/quality.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/quality.md>)**

| Element | Finding and consequence |
|---|---|
| Green lead card | “24 of 25” is presented with the same success treatment as a fully passing build. The unresolved result should be visible in the first screen. With no checks, the same card still renders. |
| Failed-check row | The dbt identifier exposes implementation detail without explaining the failed condition, affected date/mode or whether displayed results are affected. |
| Explanation of failure | “A check can fail on a day the site does not show” is a possible explanation, not evidence that this particular failure is harmless. Its placement risks implying a diagnosis the row does not establish. |
| Every-check table | Fifty rows of long identifiers dominate the page. Public users need failures and implications first; technical names and timings belong in expandable audit details. |
| Freshness | “27 Nov, 3:21 PM UTC” lacks a year and differs from the site’s Sydney-time convention. Build time, latest included service day and feed freshness are different concepts and should have separate labels. |
| Trust promise | The homepage link says “checks every build has to pass,” while this page deliberately exposes a failed check. Align the wording with the actual publication policy. |

**About — [`dashboard/pages/about.md`](</Users/tuannm3812/Documents/GitHub/3. Personal/_dashboard-build/wt/dashboard/pages/about.md>)**

| Element | Finding and consequence |
|---|---|
| Independence and limitations | Clear and useful. Preserve these statements and bring a short version of the observation caveat onto the analytical pages. |
| Content order | Infrastructure appears before the full classification method. Readers assessing the results benefit from “How trips are classified” and “What we cannot conclude” first. |
| Source and licence | TfNSW Open Data Hub and CC BY 4.0 are named but not directly linked. Map attribution is better connected than the primary data source. |
| Hand-check evidence | “None of the 40 trips” is valuable but lacks direct links to the relevant reports. A general repository link makes verification unnecessarily difficult. |
| Architecture paragraph | Appropriate as optional detail for technical readers. It should not interrupt the main public explanation. |
| Long-page navigation | Local links to data, method, limits and evidence would reduce scanning effort. The service-day explanation deserves an anchor usable from every date filter. |

---

**4. Prioritised improvements and Evidence 40 sketches**

The sketches below use the installed component APIs and ordinary Svelte/HTML. They are edit sketches, not complete patches or claims of runtime verification. Keep application changes in project files, rather than editing `node_modules`.

**P1.1 — Show the edition and complete the outcome explanation. High impact; small effort.**

**Files:** `dashboard/pages/index.md`, `ghosts.md`, `bunching.md`, `quality.md`, `about.md`.

Show the included service dates on every analytical page regardless of how many days are available. Keep build date separately labelled. On the homepage, identify cancellations and the number of scheduled trips that could not be judged; `service_days` already exports the required counts.

For example, add these fields to the homepage’s existing `totals` query:

```sql
sum(trips_cancelled) as trips_cancelled,
sum(trips_scheduled) - sum(trips_judged) as trips_unjudged
```

Place the edition line immediately after the introduction, outside the `<7 days` condition:

```svelte
{#if totals.length && totals[0].service_days > 0}
  <p class="edition">
    Published edition: {totals[0].first_label}–{totals[0].last_label}.
    <Value data={totals} column=trips_judged fmt=num0 /> trips checked.
    <a href="/about#how-a-trip-is-judged">How trips are classified</a>
  </p>
{:else}
  <p class="notice" role="status">
    No judged service days are available for this edition.
  </p>
{/if}
```

Retain the early-results warning as an additional caveat. Change “lost the most trips” to “had the most flagged trips.” Rename the quality link to “Checks and limitations in the latest build.”

Use `nullif(sum(trips_judged), 0)` in ratios; unavailable percentages must remain unavailable.

**P1.2 — Preserve exact colours and finish Google Sans coverage. High impact; small effort.**

**Files:** `dashboard/pages/index.md`, `ghosts.md`, `bunching.md`, `+layout.svelte`, `dashboard/evidence.config.yaml`, `dashboard/DESIGN.md`.

Replace the mode-colour objects with explicit light/dark pairs:

```svelte
<script>
  const modeColours = {
    Bus: ['#00B5EF', '#00B5EF'],
    Trains: ['#F6891F', '#F6891F'],
    Metro: ['#00959A', '#00959A'],
    'Light rail': ['#EE343F', '#EE343F'],
    Ferries: ['#5AB031', '#5AB031']
  };
</script>
```

Retain the existing grey entries if those additional modes remain in the data. Give the map a named palette with identical Viridis values in both themes:

```yaml
# Merge into theme.colorPalettes
hotspots:
  light: ["#3b528b", "#21918c", "#5ec962", "#fde725"]
  dark:  ["#3b528b", "#21918c", "#5ec962", "#fde725"]
```

Then use `colorPalette="hotspots"` on `BubbleMap`.

Extend the existing layout styles:

```css
:global(:root) {
  --ui-font-family: var(--font-ui);
  --ui-font-family-compact: var(--font-ui);
}

:global(.markdown .table-container) {
  font-size: 0.875rem;
}

:global(a:focus-visible),
:global(button:focus-visible),
:global(input:focus-visible),
:global(select:focus-visible),
:global(summary:focus-visible) {
  outline: 3px solid var(--press);
  outline-offset: 3px;
}

:global(.markdown p a) {
  text-decoration: underline;
  text-underline-offset: 0.15em;
}
```

For charts, merge this into `echartsOptions`:

```js
textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' }
```

Use the supported BarChart props `outlineColor="base-heading"` and `outlineWidth={1}` to retain fixed mode fills while improving their visible boundaries. Do not add `theme.fontFamily` to YAML: the installed theme schema does not support it.

**P1.3 — Make the Ghost Trips filter govern the whole page. High impact; small-to-medium effort.**

**File:** `dashboard/pages/ghosts.md`.

Apply the chosen kind to the ranked count and rate in both summaries. Keep the denominator as all judged trips in the mode/date selection.

A replacement route-query core:

```sql
with grouped as (
  select
    mode_name, region, route_id,
    any_value(route_short_name) as route,
    sum(trips_judged) as trips_checked,
    sum(case '${inputs.kind.value}'
      when 'missing' then trips_missing
      when 'vanished' then trips_vanished
      else trips_missing + trips_vanished
    end) as flagged
  from transit.route_honesty
  where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
  group by mode_name, region, route_id
)
select *,
  flagged / nullif(trips_checked, 0) as selected_share
from grouped
where trips_checked >= 10 and flagged > 0
order by flagged desc, selected_share desc
```

Use the same selected-count expression in `operators`, while preserving its intended grouping. Label the resulting columns “Flagged trips” and “Share flagged”; the selected Kind supplies their meaning.

Remove the existing `limit 50` so table search can find all eligible routes, or explicitly label the control “Search the top 50.” Do not retain a global-looking filter whose effect silently stops at particular sections.

**P1.4 — Put outcomes first on mobile and move audit columns behind disclosure. High impact; small effort.**

**Files:** `dashboard/pages/ghosts.md`, `index.md`, `bunching.md`, `quality.md`, `+layout.svelte`.

For route summaries, lead with Route → Share flagged → Flagged → Checked. Move Mode, Region and Operator into the detailed view. For individual trips, lead with Route → Due → Kind → Confidence.

Using the preceding query:

```svelte
<DataTable data={routes} rows={10} search={true}
  sortable={false} emptySet=pass
  emptyMessage="No eligible routes have flags for this selection.">
  <Column id=route title="Route" />
  <Column id=selected_share title="Share flagged" fmt=pct1 />
  <Column id=flagged title="Flagged" fmt=num0 />
  <Column id=trips_checked title="Checked" fmt=num0 />
</DataTable>

<details>
  <summary>Full route details</summary>
  <!-- Retain the expanded table here. -->
</details>
```

`sortable={false}` avoids presenting mouse-only sortable headers in this view. If interactive sorting is retained, add keyboard-operable controls.

Use plain numeric rates in compact tables. If full-detail heatmaps remain, use a deliberate, explained domain instead of a separately stretched scale for every table:

```svelte
<Column id=ghost_share title="Ghost share" fmt=pct2
  contentType=colorscale colorScale=default
  colorMin={0} colorMax={1} />
```

That is a literal 0–100% scale; rare rates will look similar, so the number remains the primary encoding. A narrower scale should be an explicit documented choice.

**P1.5 — Make the quality summary reflect unresolved results. High impact; small effort.**

**File:** `dashboard/pages/quality.md`.

Place the unresolved-result message before the KPI cards and move the full technical audit into a disclosure.

```svelte
{#if !summary.length || summary[0].tests === 0}
  <p class="notice">No test results are recorded for this edition.</p>
{:else if failed.length > 0}
  <p class="notice">
    <b>{failed.length} build result(s) need review.</b>
    <a href="#checks-that-failed">See the affected checks</a>.
  </p>
{:else}
  <p>All recorded checks passed.</p>
{/if}
```

Make the lead-card treatment conditional:

```svelte
<div class="figure"
  class:lead={summary.length > 0 &&
    summary[0].tests > 0 && failed.length === 0}>
  <!-- Existing passed-check value -->
</div>
```

Give recognised checks readable names in SQL, retaining technical identifiers in the detailed table:

```sql
case
  when node like 'share_at_least_dq_trip_match%'
    then 'Realtime trips matching the timetable: minimum 95%'
  else node
end as check_label
```

The current public quality rows do not establish which service day caused each failure. Do not claim a failure is outside the published period until that evidence is exported.

**P1.6 — Correct the hourly chart contract. High impact; small effort.**

**Files:** `dashboard/pages/bunching.md`, `ghosts.md`.

Remove ignored `xMin`/`xMax` props. For the bunching line chart:

```svelte
<LineChart
  data={by_hour}
  x=hour
  y=bunched_share
  series=mode_name
  seriesColors={modeColours}
  sort={false}
  xType=value
  xFmt={'00":00"'}
  yFmt=pct1
  markers={true}
  echartsOptions={{
    textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' },
    xAxis: { min: 0, max: 23, minInterval: 1 }
  }}
  emptySet=pass
  emptyMessage="No qualifying hourly results for this selection."
/>
```

This formats integer hours as `00:00`, `06:00`, etc. Current numeric SQL ordering can remain.

For the ghost bar chart, use ordered category labels if necessary to preserve complete edge bars:

```sql
-- In by_hour:
printf('%02d:00', local_hour) as hour_label
```

Then use `x=hour_label xType=category sort={false}` and remove the ignored bounds.

As a follow-up to the axis fix, represent insufficiently observed hours as null gaps and retain adequately observed zero-event hours. Do not manufacture zeros for missing coverage. Add an equivalent hourly data table and differentiate multiple line series with patterns or markers as well as colour. [ONS axes guidance](https://service-manual.ons.gov.uk/data-visualisation/guidance/axes-and-gridlines), [WCAG use of colour](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

**P1.7 — Repair replay selection, failure handling and pair counting. High impact; medium effort.**

**Files:** `dashboard/static/replay-map/index.html`, `dashboard/pages/replay.md`.

Route day changes, hour changes and automatic advancement through one request owner. Pause while loading, reject stale responses, and distinguish a missing publication from a request failure.

The core replacement can remain ordinary JavaScript:

```js
let selectionVersion = 0;
let loading = false;

async function readJSON(path) {
  const response = await fetch(DATA + path);
  if (!response.ok) throw new Error('Replay request failed');
  return response.json();
}

async function selectReplay(day, file, resume = false) {
  const version = ++selectionVersion;
  loading = true;
  playing = false;
  last = null;
  hour = null;
  overlay.setProps({ layers: [] });
  $('load-status').textContent = 'Loading selected hour…';

  try {
    const [next, events] = await Promise.all([
      readJSON(file),
      readJSON(`${day}/bunches.json`)
    ]);
    if (version !== selectionVersion) return;

    hour = next;
    bunches = events;
    tracks = next.vehicles.filter(v => v.p.length);
    t = 0;
    $('time').value = 0;
    playing = resume;
    draw();
    $('load-status').textContent = 'Selected hour loaded.';
  } catch {
    if (version !== selectionVersion) return;
    $('load-status').textContent =
      'This replay could not be loaded. Select the hour again to retry.';
  } finally {
    if (version === selectionVersion) {
      loading = false;
      $('play').textContent = playing ? 'Pause' : 'Play';
    }
  }
}
```

Add `<p id="load-status" role="status"></p>`. Replace the old day/hour fetch paths with this function, and advance only while `playing && !loading`. Use the checked reader for the index too, with separate empty-index and error branches.

Count active event pairs directly, with mode included in identity:

```js
const active = bunches.filter(
  b => epoch >= b.first_at - 60 && epoch <= b.last_at + 60
);
const pairs = new Set(active.map(b =>
  JSON.stringify([b.mode, b.lead_trip_id, b.follow_trip_id])
)).size;
```

Use the same mode-aware identity when marking participating vehicles.

Replace the introduction with:

> Replay recorded vehicle positions, sampled every 30 seconds. Motion between samples is interpolated. Larger dots mark vehicles participating in detected bunches.

The interpolation gap limit needs a documented data rule; it should not be chosen merely to make the animation look smoother.

**P2.8 — Make the hotspot map investigable and provide its actual data. High impact; medium effort.**

**Files:** `dashboard/pages/bunching.md`, `dashboard/evidence.config.yaml`.

Add a mode filter applying consistently to the map, hourly chart, route summary and events. Follow with a route filter when the data volume warrants it. Keep current eligibility thresholds unchanged.

Provide the same stop-level observations in a native disclosure:

```svelte
<details>
  <summary>Explore hotspots as a table</summary>
  <DataTable data={spots} rows={15} search={true}
    sortable={false} emptySet=pass
    emptyMessage="No stops meet the 10-gap and 3-bunched-gap minimums.">
    <Column id=stop_name title="Stop" wrap={true} />
    <Column id=route title="Route" />
    <Column id=mode title="Mode" />
    <Column id="Bunched share" fmt=pct1 />
    <Column id=bunched_gaps title="Bunched gaps" fmt=num0 />
    <Column id=gaps title="Gaps observed" fmt=num0 />
  </DataTable>
</details>
```

Use `tooltipType="click"` for persistent tap inspection, and include mode and region in the tooltip. This improves touch use but does not replace the accessible table.

Keep a short caption visible:

> Circle size shows the number of bunched gaps; colour shows their share. Both directions and all selected hours are combined.

Add a numerical size key if retaining size as an important comparison. A map should not require readers to infer quantities from overlapping circles alone.

**P2.9 — Integrate replay theme, controls and time announcements. Medium effort.**

**Files:** `dashboard/static/replay-map/index.html`, `dashboard/pages/replay.md`, `dashboard/pages/+layout.svelte`.

Load the existing Google Sans files in the standalone viewer. Replace its OS-only CSS theme with `:root[data-theme='dark']`, using the dashboard’s tokens.

For this same-origin iframe, synchronise the parent’s selected theme:

```js
const systemTheme = matchMedia('(prefers-color-scheme: dark)');

function syncTheme() {
  const theme = window.parent !== window
    ? window.parent.document.documentElement.dataset.theme
    : (systemTheme.matches ? 'dark' : 'light');

  document.documentElement.dataset.theme =
    theme === 'dark' ? 'dark' : 'light';
}

if (window.parent !== window) {
  new MutationObserver(syncTheme).observe(
    window.parent.document.documentElement,
    { attributes: true, attributeFilter: ['data-theme'] }
  );
}
systemTheme.addEventListener('change', syncTheme);
syncTheme();
```

Switch the raster source between light and [Stadia’s documented dark tiles](https://docs.stadiamaps.com/map-styles/alidade-smooth-dark/). Change the basemap source, rather than filtering the whole canvas and altering mode colours.

Improve the controls:

```css
button, select {
  min-height: 44px;
  max-width: 100%;
}
.row > label { min-width: 0; }

@media (max-width: 600px) {
  .panel { left: 8px; right: 8px; bottom: 8px; }
  .row > label { flex: 1 1 9rem; }
  select { width: 100%; }
}
```

Inside `draw()`:

```js
$('time').setAttribute(
  'aria-valuetext', `${sydneyClock(epoch)} Sydney time`
);
```

Keep the continuously changing clock out of a live region. Announce loading and user-triggered changes instead. Add a paused-frame vehicle list as the equivalent route/destination/bunching view.

**P2.10 — Make methodology and long-page navigation directly reachable. Small effort.**

**Files:** `dashboard/pages/+layout.svelte`, `about.md`, `ghosts.md`, `bunching.md`, `quality.md`, `dashboard/DESIGN.md`.

Enable the existing table of contents selectively through page frontmatter:

```yaml
---
title: About
hide_title: true
sidebar_position: 6
hide_toc: false
---
```

Add a skip link before `EvidenceDefaultLayout`, targeting the existing article ID:

```svelte
<a class="skip-link" href="#evidence-main-article">
  Skip to content
</a>
```

```css
.skip-link {
  position: fixed;
  left: 1rem;
  top: 1rem;
  transform: translateY(-200%);
  z-index: 1000;
  padding: 0.75rem 1rem;
  background: var(--card);
  color: var(--ink);
}
.skip-link:focus { transform: none; }
```

Reorder About to data → classification → limits → validation → implementation. Put infrastructure details in native `<details>`. Link the 40-trip validation claim directly to the two existing hand-check reports:

```markdown
Validation reports:
[22 November](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261122.md)
and
[23 November](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261123.md).
```

Update `DESIGN.md` with the resulting conventions: persistent edition labels, outcome-first tables, explicit unavailable states, exact theme-preserved mode colours and chart/table equivalence.

---

**Verification required when implementing**

Check the changes at 390px and desktop widths, plus 320 CSS pixels and enlarged text. Exercise both themes independently of OS preference; keyboard navigation and sorting; zero-event versus unavailable selections; and replay hour rollover under delayed, failed and out-of-order responses.

Use the real published extract for visual checks. Keep fonts and application libraries self-hosted and add no tracking. Stadia remains an external map-tile dependency under the existing decision; that should be stated accurately in the methodology.
