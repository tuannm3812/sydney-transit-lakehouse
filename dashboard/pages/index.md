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
  // Hours on a numeric axis padded by one hour each side, so no bar or
  // label is cut off; labels every three hours (Evidence overrides label
  // settings on category axes, so this stays a value axis).
  const hourAxis = {
    textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' },
    xAxis: { min: -1, max: 24, interval: 3,
      axisLabel: { showMinLabel: false, showMaxLabel: false,
        formatter: (h) => (h < 0 || h > 23 ? '' : String(h).padStart(2, '0') + ':00') } }
  };
  // Day squares: the rate of trips cancelled or flagged per 1,000
  // checked, in six Viridis steps (classes .s0 to .s5 in +layout.svelte:
  // light to dark on a light page, dark to light on a dark one, so the
  // worst days always stand out). The thresholds are in by_mode below.
  const steps = [0, 1, 2, 3, 4, 5];
  const stepLabels = ['under 2', '2 to 5', '5 to 10', '10 to 20', '20 to 50', '50 or more'];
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
    sum(trips_vanished) as trips_vanished,
    sum(trips_cancelled) as trips_cancelled,
    sum(trips_judged) - sum(trips_ran) as trips_not_run,
    strftime(min(service_date), '%A %-d %B') as first_label,
    strftime(max(service_date), '%A %-d %B %Y') as last_label,
    format('{:,}', sum(trips_judged)::bigint) as judged_label,
    format('{:,}', (sum(trips_judged) - sum(trips_ran))::bigint)
        as not_run_label,
    format('{:,}', (sum(trips_scheduled) - sum(trips_judged))::bigint)
        as unjudged_label,
    -- the answer under the question, from the share that ran
    case
        when sum(trips_ran) / nullif(sum(trips_judged), 0) >= 0.98
            then 'Almost always.'
        when sum(trips_ran) / nullif(sum(trips_judged), 0) >= 0.95
            then 'Mostly.'
        else 'Not as often as it should.'
    end as answer
from transit.service_days
```

```sql by_mode
-- One row per mode, with its day squares as strings (one character
-- per service day), so the page can draw them without a chart.
with day_rows as (
    select
        mode_name,
        service_date,
        sum(trips_judged) as judged,
        sum(trips_cancelled + trips_missing + trips_vanished) as not_ran
    from transit.route_honesty
    group by all
),
binned as (
    select
        *,
        1000 * not_ran / nullif(judged, 0) as per_1k,
        case
            when 1000 * not_ran / nullif(judged, 0) < 2 then 0
            when 1000 * not_ran / nullif(judged, 0) < 5 then 1
            when 1000 * not_ran / nullif(judged, 0) < 10 then 2
            when 1000 * not_ran / nullif(judged, 0) < 20 then 3
            when 1000 * not_ran / nullif(judged, 0) < 50 then 4
            else 5
        end as step
    from day_rows
)
select
    b.mode_name,
    string_agg(b.step::varchar, '' order by b.service_date) as steps,
    string_agg(
        strftime(b.service_date, '%a %-d %b') || ': '
            || round(b.per_1k, 1)::varchar || ' per 1,000',
        '|' order by b.service_date) as step_titles,
    m.ran_share,
    m.cancelled,
    m.flagged,
    m.checked
from binned b
join (
    select
        mode_name,
        sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
        sum(trips_cancelled) as cancelled,
        sum(trips_missing + trips_vanished) as flagged,
        sum(trips_judged) as checked
    from transit.route_honesty
    group by all
) m using (mode_name)
group by all
order by m.checked desc
```

```sql worst_mode
-- The mode with the lowest share that ran, among modes with enough
-- checked trips to say so.
select
    mode_name,
    sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
    format('{:.1f}%', 100 * sum(trips_ran) / nullif(sum(trips_judged), 0))
        as ran_label,
    sum(trips_cancelled) > sum(trips_missing + trips_vanished)
        as mostly_cancelled,
    sum(trips_ran) / nullif(sum(trips_judged), 0) < 0.97 as stands_out
from transit.route_honesty
group by all
having sum(trips_judged) >= 1000
order by ran_share
limit 1
```

```sql days
select
    service_date,
    strftime(service_date, '%a') as dow,
    strftime(service_date, '%-d') as dom,
    strftime(service_date, '%A %-d %B') as day_label,
    1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0) as per_1k,
    round(1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0), 1)::varchar as per_1k_label,
    100 * (1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0))
        / max(1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0)) over () as height,
    (1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0))
        = max(1000 * (trips_cancelled + trips_missing + trips_vanished)
        / nullif(trips_judged, 0)) over () as worst
from transit.service_days
order by service_date
```

```sql worst_day
select day_label, per_1k_label from ${days} where worst limit 1
```

```sql bus_hours
-- Weekday bus gaps by hour; hours with fewer than 50 gaps stay blank.
select
    local_hour as hour,
    lpad(local_hour::varchar, 2, '0') || ':00' as hour_label,
    case when sum(headways) >= 50
        then sum(bunched) / sum(headways) end as bunched_share
from transit.bunching_by_hour
where mode = 'bus' and day_type = 'weekday'
group by all
order by hour
```

```sql bus_peak
select
    lpad(hour::varchar, 2, '0') || ':00' as hour_label,
    hour between 15 and 19 as evening,
    hour between 6 and 9 as morning,
    format('{:.1f}%', 100 * bunched_share) as share_label
from ${bus_hours}
where bunched_share is not null
order by bunched_share desc
limit 1
```

```sql top_routes
select
    route_short_name as route,
    mode_name,
    count(*) as bunches,
    format('{:,}', count(*)) as bunches_label,
    100 * count(*) / max(count(*)) over () as width
from transit.bunching_events
group by mode_name, region, route_id, route_short_name
order by bunches desc
limit 6
```

{#if totals.length > 0 && totals[0].service_days > 0}

<div class="lede report">
  <span class="eyebrow">Sydney timetable honesty</span>
  <h1 class="question">Did the bus turn up? <span class="answer">{totals[0].answer}{#if worst_mode.length > 0 && worst_mode[0].stands_out}{' '}{worst_mode[0].mode_name}, less often.{/if}</span></h1>
  <p class="context">We checked {totals[0].judged_label} timetabled trips against Transport for NSW's live feeds, from {totals[0].first_label} to {totals[0].last_label}. <a href="/about#how-a-trip-is-judged">How we check</a></p>
</div>

<div class="verdict">
  <div class="big">
    <span class="value"><Value data={totals} column=ran_share fmt=pct1 /></span>
    <span class="label">of checked trips ran</span>
  </div>
  <div class="rest">
    <p class="rest-title">The other {totals[0].not_run_label} trips</p>
    <dl>
      <div><dt>Cancelled in the feed</dt><dd><Value data={totals} column=trips_cancelled fmt=num0 /></dd></div>
      <div><dt>Vanished mid-route</dt><dd><Value data={totals} column=trips_vanished fmt=num0 /></dd></div>
      <div><dt>Never seen live</dt><dd><Value data={totals} column=trips_missing fmt=num0 /></dd></div>
    </dl>
  </div>
</div>

<div class="takeaway">
  <span class="tk-label">Takeaway</span>
  <ol>
    {#if worst_mode.length > 0 && worst_mode[0].stands_out}
    <li><span class="mk">1</span><span><b>{worst_mode[0].mode_name} did worst:</b> {worst_mode[0].ran_label} of its checked trips ran{#if worst_mode[0].mostly_cancelled}, and most of the rest were cancelled in the feed{/if}.</span></li>
    {/if}
    {#if worst_day.length > 0}
    <li><span class="mk">{worst_mode.length > 0 && worst_mode[0].stands_out ? 2 : 1}</span><span><b>{worst_day[0].day_label} was the worst day,</b> with {worst_day[0].per_1k_label} trips per 1,000 cancelled or flagged.</span></li>
    {/if}
    {#if bus_peak.length > 0 && top_routes.length > 0}
    <li><span class="mk">{worst_mode.length > 0 && worst_mode[0].stands_out ? 3 : 2}</span><span><b>Buses bunch most around {bus_peak[0].hour_label} on weekdays;</b> route {top_routes[0].route} bunched most often.</span></li>
    {/if}
  </ol>
</div>

## How each mode did

<p class="caption">Each square is one service day, coloured by how many trips were cancelled, vanished or never seen per 1,000 checked (key below the table).</p>

<div class="table-scroll">
<table class="modes">
  <thead>
    <tr><th scope="col">Mode</th><th scope="col" class="num">Ran</th><th scope="col">Day by day</th><th scope="col" class="num wide">Cancelled</th><th scope="col" class="num wide">Flagged</th><th scope="col" class="num wide">Checked</th></tr>
  </thead>
  <tbody>
    {#each by_mode as m}
    <tr class:worst={worst_mode.length > 0 && worst_mode[0].stands_out && m.mode_name === worst_mode[0].mode_name}>
      <th scope="row"><span class="chip-dot" style="--c: {chipColour(m.mode_name)}"></span>{m.mode_name}</th>
      <td class="num strong">{(100 * m.ran_share).toFixed(1)}%</td>
      <td><span class="squares">{#each m.steps.split('') as s, i}<span class="sq s{s}" title={m.step_titles.split('|')[i]}></span>{/each}</span></td>
      <td class="num wide">{Number(m.cancelled).toLocaleString('en-AU')}</td>
      <td class="num wide">{Number(m.flagged).toLocaleString('en-AU')}</td>
      <td class="num wide">{Number(m.checked).toLocaleString('en-AU')}</td>
    </tr>
    {/each}
  </tbody>
</table>
</div>

<p class="caption key"><span>Per 1,000 checked:</span>{#each steps as c, i}<span class="key-item"><span class="sq s{c}"></span>{stepLabels[i]}</span>{/each}</p>

<div class="pair">
<section>

{#if worst_day.length > 0}
<h2>{worst_day[0].day_label} was worst</h2>
{/if}

<p class="caption">Trips cancelled, vanished or never seen per 1,000 checked, all modes, by service day.</p>

<div class="columns" role="img" aria-label="Trips cancelled or flagged per 1,000 checked, by service day">
  {#each days as d}
  <div class="col" class:worst={d.worst}>
    <span class="col-value">{d.per_1k_label}</span>
    <span class="col-bar" style="height: {Math.max(d.height, 2)}%"></span>
    <span class="col-label">{d.dow}<br />{d.dom}</span>
  </div>
  {/each}
</div>

</section>
<section>

{#if bus_peak.length > 0}
<h2>Buses bunch most at {bus_peak[0].hour_label}</h2>
{/if}

<p class="caption">Share of weekday bus gaps under a third of the timetabled gap, by hour (Sydney time){#if bus_peak.length > 0 && bus_peak[0].evening}: the trip home{:else if bus_peak.length > 0 && bus_peak[0].morning}: the trip in{/if}.</p>

<BarChart
  emptySet=pass
  emptyMessage="No bus gaps in this edition"
  data={bus_hours}
  x=hour
  y=bunched_share
  xType=value
  sort=false
  fillColor="#00B5EF"
  yFmt=pct0
  chartAreaHeight={190}
  echartsOptions={hourAxis}
/>

</section>
</div>

{#if top_routes.length > 0}
<h2>Route {top_routes[0].route} bunches most</h2>

<p class="caption">Bunches spotted over the edition. A count, so busy routes rank higher. <a href="/bunching">Every route on the Bunching radar</a></p>

<ol class="bars">
  {#each top_routes as r}
  <li><span class="bar-label">{r.route}</span><span class="bar-track"><span class="bar" style="width: {r.width}%; --c: {chipColour(r.mode_name)}"></span></span><span class="bar-value">{r.bunches_label}</span></li>
  {/each}
</ol>
{/if}

<details>
  <summary>How to read these numbers</summary>

A flag is a lead, not proof: a vehicle can run with a broken tracker. A trip is checked only when the feed was being captured from ten minutes before it was due to start until three hours after it was due to end, and only for operators that published live data that day, so a gap in our own collection never reads as a missing bus. Another {totals[0].unjudged_label} timetabled trips could not be judged for those reasons.

<dl class="terms">
  <div><dt>Ran</dt><dd>The trip appeared in the live feed and got within two stops of its last stop, or left the feed within ten minutes of its scheduled end.</dd></div>
  <div><dt>Cancelled</dt><dd>The live feed marked the trip as cancelled.</dd></div>
  <div><dt>Never seen</dt><dd>The trip was in the timetable, the feed was captured the whole time, the operator published other trips that day, and nothing in the feed ever named it.</dd></div>
  <div><dt>Vanished</dt><dd>The trip appeared, then left the feed with more than two stops to go, more than ten minutes before its scheduled end.</dd></div>
  <div><dt>Bunch</dt><dd>Two consecutive vehicles on a route and direction ran closer than a third of their timetabled gap at three or more stops.</dd></div>
</dl>

</details>

{#if totals[0].service_days < 7}
<p class="notice"><b>Early results.</b> A few days are not a pattern, so treat route rankings as leads, not verdicts.</p>
{/if}

{:else}

<div class="lede">
  <span class="eyebrow">Sydney timetable honesty</span>
  <h1 class="question">Did the bus turn up?</h1>
</div>

<p class="notice" role="status">No judged service days are published in this edition yet.</p>

{/if}

<div class="next">
  <a href="/ghosts" style="--c: #825578"><b><svg class="ghost" viewBox="0 0 22 24" aria-hidden="true"><path d="M1 23V11a10 10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z" fill="currentColor" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><circle cx="7.6" cy="10.5" r="2" fill="var(--ground)"/><circle cx="14.4" cy="10.5" r="2" fill="var(--ground)"/></svg> Ghost trips</b>Which routes and operators have flagged trips, and every flagged trip.</a>
  <a href="/bunching" style="--c: #32658A"><b>Bunching radar</b>Where and when vehicles arrive in clumps.</a>
  <a href="/replay" style="--c: #896521"><b>Map replay</b>An hour of recorded vehicle positions, played back.</a>
  <a href="/quality" style="--c: #2E6B66"><b>Data quality</b>Checks and limitations in the latest build.</a>
</div>
