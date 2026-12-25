---
title: Ghost trips
hide_title: true
sidebar_position: 2
---

<script>
  // TfNSW mode colours (lakehouse-deck scripts/colours.py), as
  // [light, dark] pairs so dark mode keeps the exact values.
  const modeColours = {
    'Bus': ['#00B5EF', '#00B5EF'], 'Trains': ['#F6891F', '#F6891F'],
    'Metro': ['#00959A', '#00959A'], 'Light rail': ['#EE343F', '#EE343F'],
    'Ferries': ['#5AB031', '#5AB031'], 'NSW TrainLink': ['#B9C0C7', '#B9C0C7'],
    'Coaches': ['#B9C0C7', '#B9C0C7']
  };
  const chartFont = { textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' } };
  // Narrow charts: hours on a numeric axis padded by an hour each side,
  // labelled every three hours (Evidence resets label settings on
  // category axes); days on a date axis, which thins its own labels.
  // Hours as the page's text writes them: midnight, 3 am, noon, 3 pm.
  const hourLabel = (h) => (h < 0 || h > 23 ? ''
    : h === 0 ? 'midnight' : h === 12 ? 'noon'
    : h < 12 ? `${h} am` : `${h - 12} pm`);
  const hourLabels = { ...chartFont,
    xAxis: { min: -1, max: 24, interval: 3,
      axisLabel: { showMinLabel: false, showMaxLabel: false,
        formatter: hourLabel } } };
  // A small trend line: one point per service day, scaled to 0..100 by
  // 0..28, drawn with a non-scaling stroke so it stays crisp at any width.
  const spark = (rows, key) => {
    const v = Array.from(rows ?? []).map((r) => Number(r[key]) || 0);
    if (v.length < 2) return '';
    const max = Math.max(...v) || 1;
    return v.map((x, i) => `${(100 * i / (v.length - 1)).toFixed(1)},${(26 - 24 * x / max).toFixed(1)}`).join(' ');
  };
</script>

```sql edition
select
    count(*) as service_days,
    strftime(min(service_date), '%a %-d %b') as first_label,
    strftime(max(service_date), '%a %-d %b %Y') as last_label
from transit.service_days
```

<div class="lede">
  <span class="eyebrow"><svg class="ghost" viewBox="0 0 22 24" aria-hidden="true"><path d="M1 23V11a10 10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z" fill="currentColor" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><circle cx="7.6" cy="10.5" r="2" fill="var(--ground)"/><circle cx="14.4" cy="10.5" r="2" fill="var(--ground)"/></svg>Ghost trips</span>
  <h1 class="question">Which timetabled trips were missing from the live feed?</h1>
  <p class="context">A trip is flagged when it was in the timetable but never appeared in the live feed (<b>never seen</b>), or appeared and left it well before the end of the route (<b>vanished</b>). A flag is a lead, not proof: a vehicle can run with a broken tracker.</p>
</div>

{#if edition.length > 0 && edition[0].service_days > 0}
<p class="edition"><span>Edition: <b>{edition[0].first_label} to {edition[0].last_label}</b></span><a href="/about#how-a-trip-is-judged">How trips are classified</a></p>
{/if}

```sql modes
select distinct mode_name from transit.route_honesty order by mode_name
```

```sql days
select distinct service_date::varchar as service_day from transit.service_days order by service_day desc
```

<div class="toolbar">

<Dropdown name=mode data={modes} value=mode_name title="Mode">
  <DropdownOption value="%" valueLabel="All modes" />
</Dropdown>

<Dropdown name=day data={days} value=service_day title="Service day">
  <DropdownOption value="%" valueLabel="All days" />
</Dropdown>

<Dropdown name=kind title="Kind">
  <DropdownOption value="%" valueLabel="Never seen or vanished" />
  <DropdownOption value="missing" valueLabel="Never seen" />
  <DropdownOption value="vanished" valueLabel="Vanished" />
</Dropdown>

</div>

<p class="caption">The three filters apply to everything on this page. Shares are out of all checked trips in the mode and day selected.</p>

```sql daily
-- One row per service day in the selection, for the figures and their
-- trend lines.
select
    service_date,
    sum(trips_judged) as checked,
    sum(trips_missing) as never_seen,
    sum(trips_vanished) as vanished,
    sum(case '${inputs.kind.value}'
        when 'missing' then trips_missing
        when 'vanished' then trips_vanished
        else trips_missing + trips_vanished
    end) as flagged,
    sum(case '${inputs.kind.value}'
        when 'missing' then trips_missing
        when 'vanished' then trips_vanished
        else trips_missing + trips_vanished
    end) / nullif(sum(trips_judged), 0) as flagged_share,
    strftime(service_date, '%-d/%-m') as service_day
from transit.route_honesty
where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
group by service_date
order by service_date
```

```sql sel
select
    sum(flagged) as flagged,
    sum(flagged) / nullif(sum(checked), 0) as flagged_share,
    sum(never_seen) as never_seen,
    sum(vanished) as vanished,
    format('{:,}', sum(checked)::bigint) as checked_label,
    count(*) as days
from ${daily}
```

{#if sel.length > 0 && sel[0].days > 0}
<div class="figures">
  <div class="figure lead">
    <span class="label">Share of checked trips flagged</span>
    <span class="value"><Value data={sel} column=flagged_share fmt=pct2 /></span>
    <span class="note">of {sel[0].checked_label} checked</span>
    {#if sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(daily, 'flagged_share')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label">Flagged trips</span>
    <span class="value"><Value data={sel} column=flagged fmt=num0 /></span>
    <span class="note">by service day</span>
    {#if sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(daily, 'flagged')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label"><svg class="ghost ghost-line" viewBox="0 0 22 24" aria-hidden="true"><path d="M1 23V11a10 10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7.6" cy="10.5" r="2" fill="currentColor"/><circle cx="14.4" cy="10.5" r="2" fill="currentColor"/></svg>Never seen live</span>
    <span class="value"><Value data={sel} column=never_seen fmt=num0 /></span>
    <span class="note">by service day</span>
    {#if sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(daily, 'never_seen')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label"><svg class="ghost" viewBox="0 0 22 24" aria-hidden="true"><path d="M1 23V11a10 10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z" fill="currentColor" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><circle cx="7.6" cy="10.5" r="2" fill="var(--ground)"/><circle cx="14.4" cy="10.5" r="2" fill="var(--ground)"/></svg>Vanished mid-route</span>
    <span class="value"><Value data={sel} column=vanished fmt=num0 /></span>
    <span class="note">by service day</span>
    {#if sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(daily, 'vanished')} /></svg>{/if}
  </div>
</div>
{/if}


```sql top_flagged
select
    any_value(route_short_name) as route,
    any_value(agency_name) as operator,
    sum(trips_missing + trips_vanished) as flagged,
    format('{:.1f}%', 100 * sum(trips_missing + trips_vanished)
        / nullif(sum(trips_judged), 0)) as share_label,
    format('{:,}', sum(trips_judged)::bigint) as checked_label
from transit.route_honesty
where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
group by mode, region, route_id
having sum(trips_judged) >= 10
order by flagged desc
limit 1
```

{#if sel.length > 0 && sel[0].days > 0 && top_flagged.length > 0 && top_flagged[0].flagged > 0}
<div class="takeaway">
  <span class="tk-label">Takeaway</span>
  <ol>
    <li><span class="mk">1</span><span><b>Route {top_flagged[0].route} ({top_flagged[0].operator}) had the most flagged trips:</b> {Number(top_flagged[0].flagged).toLocaleString('en-AU')}, or {top_flagged[0].share_label} of its {top_flagged[0].checked_label} checked trips.</span></li>
    {#if sel[0].vanished > sel[0].never_seen}
    <li><span class="mk">2</span><span><b>Most flagged trips vanished mid-route</b> ({Number(sel[0].vanished).toLocaleString('en-AU')}) rather than never appearing at all ({Number(sel[0].never_seen).toLocaleString('en-AU')}).</span></li>
    {:else if sel[0].never_seen > 0}
    <li><span class="mk">2</span><span><b>Most flagged trips never appeared at all</b> ({Number(sel[0].never_seen).toLocaleString('en-AU')}), rather than vanishing mid-route ({Number(sel[0].vanished).toLocaleString('en-AU')}).</span></li>
    {/if}
  </ol>
</div>
{/if}

<div class="grid2">
<div>

```sql by_hour
select
    lpad(local_hour::varchar, 2, '0') || ':00' as hour_label,
    local_hour,
    mode_name,
    count(*) as ghost_trips
from transit.ghost_trips
where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
    and ghost_kind like '${inputs.kind.value}'
group by all
order by local_hour
```

<BarChart
  emptySet=pass
  emptyMessage="No flagged trips for this selection"
  data={by_hour}
  x=local_hour
  y=ghost_trips
  series=mode_name
  seriesColors={modeColours}
  outlineColor=base-heading
  outlineWidth={0.5}
  type=stacked
  xType=value
  sort=false
  title="Flagged trips by start hour"
  subtitle="Sydney time; a count, so busy hours rank higher"
  echartsOptions={hourLabels}
/>

</div>
<div>

<LineChart
  emptySet=pass
  emptyMessage="No checked trips for this selection"
  data={daily}
  x=service_day
  y=flagged_share
  xType=category
  xLabelWrap=true
  sort=false
  markers=true
  yFmt=pct2
  title="Share flagged, by day"
  subtitle="Out of the checked trips in the selection"
  echartsOptions={chartFont}
/>

</div>
</div>

## Routes with the most flagged trips

Every route with at least ten checked trips and one flag in the selection. Search finds any of them.

```sql routes
with grouped as (
    select
        mode_name,
        upper(region[1]) || region[2:] as region,
        any_value(route_short_name) as route,
        any_value(agency_name) as operator,
        sum(trips_judged) as trips_checked,
        sum(case '${inputs.kind.value}'
            when 'missing' then trips_missing
            when 'vanished' then trips_vanished
            else trips_missing + trips_vanished
        end) as flagged,
        sum(trips_missing_high) as never_seen_high_confidence,
        count(distinct case when trips_missing + trips_vanished > 0
            then service_date end) as days_flagged,
        count(distinct service_date) as days_run
    from transit.route_honesty
    where mode_name like '${inputs.mode.value}'
        and service_date::varchar like '${inputs.day.value}'
    -- One route is mode, region and route id (D-035).
    group by mode_name, region, route_id
)
select
    *,
    flagged / nullif(trips_checked, 0) as flagged_share,
    days_flagged::varchar || ' of ' || days_run::varchar as days_label,
    '/modes/' || case mode_name when 'Bus' then 'bus' when 'Trains' then 'train'
        when 'Metro' then 'metro' when 'Light rail' then 'lightrail'
        when 'Ferries' then 'ferry' else 'bus' end || '.png' as mode_icon
from grouped
where trips_checked >= 10 and flagged > 0
order by flagged desc, flagged_share desc
```

<DataTable data={routes} emptySet=pass emptyMessage="No route with ten or more checked trips was flagged in this selection" rows=10 search=true sortable=false>
  <Column id=mode_icon title=" " contentType=image height=20 alt=mode_name />
  <Column id=route title="Route" />
  <Column id=flagged_share title="Share flagged" fmt=pct1 contentType=bar barColor="#c9b6e4" />
  <Column id=flagged title="Flagged" fmt=num0 />
  <Column id=trips_checked title="Checked" fmt=num0 />
  <Column id=days_label title="Days flagged" align=right />
  <Column id=operator title="Operator" />
</DataTable>

<details>
  <summary>Full route details</summary>

<DataTable data={routes} emptySet=pass emptyMessage="No route with ten or more checked trips was flagged in this selection" rows=10 search=true>
  <Column id=route title="Route" />
  <Column id=mode_name title="Mode" />
  <Column id=region title="Region" />
  <Column id=operator title="Operator" wrap=true />
  <Column id=trips_checked title="Checked" fmt=num0 />
  <Column id=flagged title="Flagged" fmt=num0 />
  <Column id=never_seen_high_confidence title="Never seen, high confidence" fmt=num0 />
  <Column id=flagged_share title="Share flagged" fmt=pct2 />
</DataTable>

</details>

## By operator

```sql operators
select
    mode_name,
    agency_name as operator,
    sum(trips_judged) as trips_checked,
    sum(case '${inputs.kind.value}'
        when 'missing' then trips_missing
        when 'vanished' then trips_vanished
        else trips_missing + trips_vanished
    end) as flagged,
    sum(case '${inputs.kind.value}'
        when 'missing' then trips_missing
        when 'vanished' then trips_vanished
        else trips_missing + trips_vanished
    end) / nullif(sum(trips_judged), 0) as flagged_share,
    sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
    '/modes/' || case mode_name when 'Bus' then 'bus' when 'Trains' then 'train'
        when 'Metro' then 'metro' when 'Light rail' then 'lightrail'
        when 'Ferries' then 'ferry' else 'bus' end || '.png' as mode_icon
from transit.route_honesty
where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
group by all
order by trips_checked desc
```

<DataTable data={operators} emptySet=pass emptyMessage="No operator has checked trips in this selection" rows=10 sortable=false>
  <Column id=mode_icon title=" " contentType=image height=20 alt=mode_name />
  <Column id=operator title="Operator" wrap=true />
  <Column id=flagged_share title="Share flagged" fmt=pct2 />
  <Column id=flagged title="Flagged" fmt=num0 />
  <Column id=ran_share title="Ran" fmt=pct1 />
  <Column id=trips_checked title="Checked" fmt=num0 />
  <Column id=mode_name title="Mode" />
</DataTable>

## Every flagged trip

**Confidence**: for never-seen trips, **high** when other trips of the same route were seen that day and vehicle positions were captured for the whole run, **medium** when other trips of the route were seen, **low** otherwise. Vanished trips are always **medium**. A sample of flagged trips is checked by hand against the raw snapshots for every report ([22 Nov](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261122.md), [23 Nov](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261123.md)).

```sql trips
select
    service_date,
    sched_start as due,
    mode_name as mode,
    route_short_name as route,
    trip_headsign as towards,
    agency_name as operator,
    case ghost_kind when 'missing' then 'never seen' else ghost_kind end as kind,
    confidence,
    case when ghost_kind = 'vanished'
        then stops_done::int || ' of ' || stop_count::int
        else '0 of ' || stop_count::int end as stops_passed,
    trip_id
from transit.ghost_trips
where mode_name like '${inputs.mode.value}'
    and service_date::varchar like '${inputs.day.value}'
    and ghost_kind like '${inputs.kind.value}'
order by service_date desc, due
```

<DataTable data={trips} emptySet=pass emptyMessage="No flagged trips for this selection" rows=10 search=true sortable=false>
  <Column id=route title="Route" />
  <Column id=due title="Due" />
  <Column id=kind title="Kind" />
  <Column id=confidence title="Confidence" />
  <Column id=towards title="Towards" wrap=true />
  <Column id=stops_passed title="Stops passed" align=right />
  <Column id=service_date title="Day" />
  <Column id=mode title="Mode" />
  <Column id=operator title="Operator" wrap=true />
  <Column id=trip_id title="Trip id" />
</DataTable>
