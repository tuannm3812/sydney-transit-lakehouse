---
title: Did the bus turn up?
hide_title: true
sidebar_position: 1
---

<script>
  // TfNSW mode colours, the same as the decks and the poster
  // (lakehouse-deck scripts/colours.py). Every other chart uses Viridis.
  // [light, dark] pairs: a bare hex is converted in dark mode.
  const modeColours = {
    'Bus': ['#00B5EF', '#00B5EF'], 'Trains': ['#F6891F', '#F6891F'],
    'Metro': ['#00959A', '#00959A'], 'Light rail': ['#EE343F', '#EE343F'],
    'Ferries': ['#5AB031', '#5AB031'], 'NSW TrainLink': ['#B9C0C7', '#B9C0C7'],
    'Coaches': ['#B9C0C7', '#B9C0C7']
  };
  const chipColour = (m) => (modeColours[m] ?? ['#B9C0C7'])[0];
  const chartFont = { textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' } };
</script>

```sql totals
select
    min(service_date) as first_day,
    max(service_date) as last_day,
    count(*) as service_days,
    sum(trips_scheduled) as trips_scheduled,
    sum(trips_judged) as trips_judged,
    sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
    sum(trips_missing) as trips_missing,
    sum(trips_missing) / nullif(sum(trips_judged), 0) as missing_share,
    sum(trips_vanished) as trips_vanished,
    sum(trips_vanished) / nullif(sum(trips_judged), 0) as vanished_share,
    sum(trips_cancelled) as trips_cancelled,
    strftime(min(service_date), '%a %-d %b') as first_label,
    strftime(max(service_date), '%a %-d %b %Y') as last_label,
    format('{:,}', sum(trips_judged)::bigint) as judged_label,
    format('{:,}', sum(trips_cancelled)::bigint) as cancelled_label,
    format('{:,}', (sum(trips_scheduled) - sum(trips_judged))::bigint)
        as unjudged_label
from transit.service_days
```

```sql modes
select mode_name, sum(trips_judged) as trips
from transit.route_honesty
group by all
order by trips desc
```

```sql bunch_total
select
    count(*) as bunches,
    count(distinct mode || ':' || route_id) as routes
from transit.bunching_events
```

```sql worst_route
select
    any_value(route_short_name) as route,
    any_value(agency_name) as operator,
    sum(trips_missing + trips_vanished) as ghosts,
    sum(trips_judged) as checked,
    format('{:,}', sum(trips_missing + trips_vanished)::bigint) as ghosts_label,
    format('{:,}', sum(trips_judged)::bigint) as checked_label
from transit.route_honesty
-- One route is mode, region and route id: a short name and operator
-- can repeat across regions (D-035).
group by mode, region, route_id
having sum(trips_judged) >= 10
order by ghosts desc, checked
limit 1
```

<div class="lede">
  <span class="eyebrow">Sydney timetable honesty</span>
  <h1 class="question">Did the bus turn up?</h1>
  <p class="context">Every timetabled trip we could judge, checked against what Transport for NSW's live feeds showed while we were recording them.</p>
  {#if modes.length > 0}
  <ul class="chips static" aria-label="Modes judged in this edition">
    {#each modes as m}
      <li class="chip" style="--c: {chipColour(m.mode_name)}"><span class="dot"></span>{m.mode_name}</li>
    {/each}
  </ul>
  {/if}
</div>

{#if totals.length > 0 && totals[0].service_days > 0}

<p class="edition"><span>Edition: <b>{totals[0].first_label} to {totals[0].last_label}</b></span><span>{totals[0].judged_label} trips checked</span><a href="/about#how-a-trip-is-judged">How trips are classified</a></p>

<div class="figures">
  <div class="figure lead">
    <span class="label">Showed up and ran</span>
    <span class="value"><Value data={totals} column=ran_share fmt=pct1 /></span>
    <span class="note">of {totals[0].judged_label} trips checked</span>
  </div>
  <div class="figure">
    <span class="label">Never seen live</span>
    <span class="value"><Value data={totals} column=trips_missing fmt=num0 /></span>
    <span class="note"><Value data={totals} column=missing_share fmt=pct2 /> of trips checked</span>
  </div>
  <div class="figure">
    <span class="label">Vanished mid-route</span>
    <span class="value"><Value data={totals} column=trips_vanished fmt=num0 /></span>
    <span class="note"><Value data={totals} column=vanished_share fmt=pct2 /> of trips checked</span>
  </div>
  <div class="figure other">
    <span class="label">Bunches spotted</span>
    <span class="value"><Value data={bunch_total} column=bunches fmt=num0 /></span>
    <span class="note">on <Value data={bunch_total} column=routes fmt=num0 /> routes; a separate measure</span>
  </div>
</div>

<p class="caption">The rest of the checked trips were cancelled in the feed ({totals[0].cancelled_label}). Another {totals[0].unjudged_label} timetabled trips could not be judged, because the feed was not being captured for their whole run or their operator published no live data that day.</p>

{#if worst_route.length > 0 && worst_route[0].ghosts > 0}
<p>The route with the most flagged trips was <b>route {worst_route[0].route}</b>, run by {worst_route[0].operator}: {worst_route[0].ghosts_label} of its {worst_route[0].checked_label} checked trips were never seen live or vanished. A flag is a lead, not proof: a vehicle's tracker can fail. See <a href="/ghosts">Ghost trips</a> for every route.</p>
{/if}

{#if totals[0].service_days < 7}
<p class="notice"><b>Early results.</b> A few days are not a pattern, so treat route rankings as leads, not verdicts.</p>
{/if}

{:else}

<p class="notice" role="status">No judged service days are published in this edition yet.</p>

{/if}

<div class="next">
  <a href="/ghosts"><b>Ghost trips</b>Which routes and operators have flagged trips, and every flagged trip.</a>
  <a href="/bunching"><b>Bunching radar</b>Where and when vehicles arrive in clumps.</a>
  <a href="/replay"><b>Map replay</b>An hour of recorded vehicle positions, played back.</a>
  <a href="/quality"><b>Data quality</b>Checks and limitations in the latest build.</a>
</div>

## By mode

A trip is checked only when the feed was being captured from ten minutes before it was due to start until three hours after it was due to end, and only for operators that published live data that day. A gap in our own collection never reads as a missing bus.

```sql by_mode
select
    mode_name,
    sum(trips_judged) as trips_judged,
    sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
    sum(trips_missing) / nullif(sum(trips_judged), 0) as missing_share,
    sum(trips_vanished) / nullif(sum(trips_judged), 0) as vanished_share,
    sum(trips_missing + trips_vanished) / nullif(sum(trips_judged), 0)
        as ghost_share
from transit.route_honesty
group by all
order by trips_judged desc
```

<DataTable data={by_mode} emptySet=pass emptyMessage="No mode has checked trips in this edition" sortable=false>
  <Column id=mode_name title="Mode" />
  <Column id=ghost_share title="Flagged" fmt=pct2 />
  <Column id=missing_share title="Never seen" fmt=pct2 />
  <Column id=vanished_share title="Vanished" fmt=pct2 />
  <Column id=ran_share title="Ran" fmt=pct1 />
  <Column id=trips_judged title="Trips checked" fmt=num0 />
</DataTable>

```sql by_mode_day
select
    strftime(service_date, '%a %-d %b') as service_day,
    mode_name,
    sum(trips_missing + trips_vanished) / nullif(sum(trips_judged), 0)
        as ghost_share,
    sum(trips_judged) as trips_judged
from transit.route_honesty
group by all
order by min(service_date), mode_name
```

<BarChart
  emptySet=pass
  emptyMessage="No checked trips in this edition"
  data={by_mode_day}
  x=service_day
  sort=false
  y=ghost_share
  series=mode_name
  seriesColors={modeColours}
  outlineColor=base-heading
  outlineWidth={0.5}
  type=grouped
  xType=category
  yFmt=pct1
  title="Share of checked trips flagged, by service day"
  subtitle="Never seen live or vanished mid-route, out of each mode's checked trips that day"
  echartsOptions={chartFont}
/>

## What the words mean

<dl class="terms">
  <div><dt>Ran</dt><dd>The trip appeared in the live feed and got within two stops of its last stop, or left the feed within ten minutes of its scheduled end.</dd></div>
  <div><dt>Never seen</dt><dd>The trip was in the timetable, the feed was captured the whole time, the operator published other trips that day, and nothing in the feed ever named it. A ghost candidate, not proof: a vehicle's tracker can fail.</dd></div>
  <div><dt>Vanished</dt><dd>The trip appeared, then left the feed with more than two stops to go, more than ten minutes before its scheduled end.</dd></div>
  <div><dt>Bunch</dt><dd>Two consecutive vehicles on a route and direction ran closer than a third of their timetabled gap at three or more stops.</dd></div>
</dl>
