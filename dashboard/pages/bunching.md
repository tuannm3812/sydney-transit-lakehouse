---
title: Bunching radar
hide_title: true
sidebar_position: 3
---

<script>
  // TfNSW mode colours (lakehouse-deck scripts/colours.py); the map's
  // colour scale is Viridis, from the site theme.
  const modeColours = {
    'Bus': ['#00B5EF', '#00B5EF'], 'Trains': ['#F6891F', '#F6891F'],
    'Metro': ['#00959A', '#00959A'], 'Light rail': ['#EE343F', '#EE343F'],
    'Ferries': ['#5AB031', '#5AB031'], 'NSW TrainLink': ['#B9C0C7', '#B9C0C7'],
    'Coaches': ['#B9C0C7', '#B9C0C7']
  };
  // Integer hours on a 0 to 23 axis (LineChart has no xMin or xMax).
  // Hours as the page's text writes them: midnight, 3 am, noon, 3 pm.
  const hourLabel = (h) => (h < 0 || h > 23 ? ''
    : h === 0 ? 'midnight' : h === 12 ? 'noon'
    : h < 12 ? `${h} am` : `${h - 12} pm`);
  const hourAxis = {
    textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' },
    xAxis: { min: -1, max: 24, interval: 3,
      axisLabel: { showMinLabel: false, showMaxLabel: false,
        formatter: hourLabel } }
  };
  // A small trend line: one point per service day (see ghosts.md).
  const spark = (rows, key) => {
    const v = Array.from(rows ?? []).map((r) => Number(r[key]) || 0);
    if (v.length < 2) return '';
    const max = Math.max(...v) || 1;
    return v.map((x, i) => `${(100 * i / (v.length - 1)).toFixed(1)},${(26 - 24 * x / max).toFixed(1)}`).join(' ');
  };
  const chartFont = { textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' } };
  // Stadia Maps (D-074): authorised by the site's domain, no key.
  const baseTiles = 'https://tiles.stadiamaps.com/tiles/alidade_smooth/{z}/{x}/{y}.png';
  // Linked credits, as OpenStreetMap asks (Leaflet takes HTML).
  const tileCredit =
    '<a href="https://stadiamaps.com/" target="_blank" rel="noopener">© Stadia Maps</a> ' +
    '<a href="https://openmaptiles.org/" target="_blank" rel="noopener">© OpenMapTiles</a> ' +
    '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a>';
</script>

<div class="lede">
  <span class="eyebrow">Bunching radar</span>
  <h1 class="question">Where do vehicles arrive in clumps?</h1>
  <p class="context">When two vehicles on a route run much closer together than the timetable planned, riders further down the route wait longer, then see two at once. Buses, Metro and ferries are measured; light rail is not yet.</p>
</div>

```sql edition
select
    count(*) as service_days,
    strftime(min(service_date), '%a %-d %b') as first_label,
    strftime(max(service_date), '%a %-d %b %Y') as last_label
from transit.service_days
```

{#if edition.length > 0 && edition[0].service_days > 0}
<p class="edition"><span>Edition: <b>{edition[0].first_label} to {edition[0].last_label}</b></span><a href="/about#how-a-trip-is-judged">How bunching is measured</a></p>
{/if}


```sql day_types
select distinct day_type from transit.bunching_hotspots order by day_type desc
```

```sql bunch_modes
select distinct mode_name from transit.bunching_hotspots order by mode_name
```

<div class="toolbar">

<Dropdown name=day_type data={day_types} value=day_type title="Days">
  <DropdownOption value="%" valueLabel="Weekdays and weekends" />
</Dropdown>

<Dropdown name=mode data={bunch_modes} value=mode_name title="Mode">
  <DropdownOption value="%" valueLabel="All modes" />
</Dropdown>

</div>

<p class="caption">Both filters apply to everything on this page.</p>

```sql bunch_daily
select
    service_date,
    strftime(service_date, '%-d/%-m') as service_day,
    count(*) as bunches,
    count(distinct mode || ':' || region || ':' || route_id) as routes
from transit.bunching_events
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
group by service_date
order by service_date
```

```sql bunch_sel
select
    (select count(*) from transit.bunching_events
        where day_type like '${inputs.day_type.value}'
            and mode_name like '${inputs.mode.value}') as bunches,
    (select count(distinct mode || ':' || region || ':' || route_id)
        from transit.bunching_events
        where day_type like '${inputs.day_type.value}'
            and mode_name like '${inputs.mode.value}') as routes,
    sum(bunched) / nullif(sum(headways), 0) as bunched_share,
    format('{:,}', sum(headways)::bigint) as gaps_label,
    (select count(*) from ${bunch_daily}) as days
from transit.bunching_by_hour
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
```

```sql bunch_hours
select
    local_hour,
    case when sum(headways) >= 50
        then sum(bunched) / sum(headways) else 0 end as bunched_share
from transit.bunching_by_hour
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
group by local_hour
order by local_hour
```

```sql bunch_peak
select
    case
        when local_hour = 0 then 'midnight'
        when local_hour = 12 then 'noon'
        when local_hour < 12 then local_hour::int::varchar || ' am'
        else (local_hour - 12)::int::varchar || ' pm'
    end as hour_label,
    sum(bunched) / sum(headways) as bunched_share
from transit.bunching_by_hour
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
group by local_hour
having sum(headways) >= 50
order by bunched_share desc
limit 1
```

{#if bunch_sel.length > 0 && bunch_sel[0].bunches > 0}
<div class="figures">
  <div class="figure lead">
    <span class="label">Bunches spotted</span>
    <span class="value"><Value data={bunch_sel} column=bunches fmt=num0 /></span>
    <span class="note">by service day</span>
    {#if bunch_sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(bunch_daily, 'bunches')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label">Routes with a bunch</span>
    <span class="value"><Value data={bunch_sel} column=routes fmt=num0 /></span>
    <span class="note">routes bunching, by service day</span>
    {#if bunch_sel[0].days > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(bunch_daily, 'routes')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label">Gaps bunched</span>
    <span class="value"><Value data={bunch_sel} column=bunched_share fmt=pct1 /></span>
    <span class="note">of {bunch_sel[0].gaps_label} gaps measured</span>
  </div>
  {#if bunch_peak.length > 0}
  <div class="figure">
    <span class="label">Worst hour</span>
    <span class="value">{bunch_peak[0].hour_label}</span>
    <span class="note"><Value data={bunch_peak} column=bunched_share fmt=pct1 /> of its gaps bunched, the most of any hour, for the modes and days chosen above</span>
    <svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(bunch_hours, 'bunched_share')} /></svg>
  </div>
  {/if}
</div>
{/if}

```sql bunch_top
select route_short_name as route, mode_name, count(*) as bunches,
    format('{:,}', count(*)) as bunches_label
from transit.bunching_events
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
group by mode_name, region, route_id, route_short_name
order by bunches desc
limit 1
```

{#if bunch_peak.length > 0 && bunch_top.length > 0}
<div class="takeaway">
  <span class="tk-label">Takeaway</span>
  <ol>
    <li><span class="mk">1</span><span><b>Bunching peaks around {bunch_peak[0].hour_label},</b> when <Value data={bunch_peak} column=bunched_share fmt=pct1 /> of gaps were bunched.</span></li>
    <li><span class="mk">2</span><span><b>Route {bunch_top[0].route} bunched most often:</b> {bunch_top[0].bunches_label} bunches. A count, so busy routes rank higher.</span></li>
  </ol>
</div>
{/if}

<p class="caption">Circle size shows the number of bunched gaps; colour shows their share of the stop's gaps. Each circle is one route at one stop, both directions and all hours together, with at least ten gaps and three bunched. Stop-hours with fewer than three gaps are left out here; the by-hour chart counts every gap. Tap a circle for its numbers.</p>

```sql spots
select
    stop_name,
    stop_lat,
    stop_lon,
    mode_name as mode,
    upper(region[1]) || region[2:] as region,
    route_id,
    route_short_name as route,
    sum(headways) as gaps,
    sum(bunched) as bunched_gaps,
    sum(bunched) / sum(headways) as "Bunched share"
from transit.bunching_hotspots
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
group by all
having sum(headways) >= 10 and sum(bunched) >= 3
order by bunched_gaps desc
```

<BubbleMap
  colorPalette=hotspots
  emptySet=pass
  emptyMessage="No data for this selection"
  data={spots}
  lat=stop_lat
  long=stop_lon
  size=bunched_gaps
  value="Bunched share"
  valueFmt=pct0
  pointName=stop_name
  startingLat={-33.87}
  startingLong={151.1}
  startingZoom={10}
  basemap={baseTiles}
  attribution={tileCredit}
  height={520}
  title="Where gaps are bunched"
  tooltipType=click
  tooltip={[
    {id: 'stop_name', showColumnName: false, valueClass: 'font-semibold'},
    {id: 'route'},
    {id: 'mode', title: 'Mode'},
    {id: 'region', title: 'Region'},
    {id: 'bunched_gaps', title: 'Bunched gaps', fmt: 'num0'},
    {id: 'gaps', title: 'Gaps', fmt: 'num0'},
    {id: 'Bunched share', fmt: 'pct0'}
  ]}
/>

<details>
  <summary>The map as a table</summary>

<DataTable data={spots} rows=10 search=true sortable=false emptySet=pass emptyMessage="No stop has ten gaps and three bunched in this selection">
  <Column id=stop_name title="Stop" wrap=true />
  <Column id=route title="Route" />
  <Column id="Bunched share" fmt=pct1 />
  <Column id=bunched_gaps title="Bunched gaps" fmt=num0 />
  <Column id=gaps title="Gaps" fmt=num0 />
  <Column id=mode title="Mode" />
  <Column id=region title="Region" />
</DataTable>

</details>

<details>
  <summary>The exact rule</summary>

A gap between two consecutive vehicles on a route and direction at a stop is **bunched** when it is under a third of the gap the timetable planned between the same two trips. A **bunch** is a pair that stays bunched at three or more stops. A vehicle that overtakes the one ahead counts as bunched.

</details>

## When it happens

<div class="grid2">
<div>

```sql by_hour
-- Every hour, for each mode that bunched at all in the selection: a
-- well-observed hour with no bunching stays on the chart at zero.
with hours as (
    select
        local_hour as hour,
        mode_name,
        sum(headways) as gaps,
        sum(bunched) as bunched,
        sum(bunched) / sum(headways) as bunched_share
    from transit.bunching_by_hour
    where day_type like '${inputs.day_type.value}'
        and mode_name like '${inputs.mode.value}'
    group by all
)
-- An hour with fewer than 50 gaps keeps its row with no share, so the
-- line breaks there instead of joining across it.
select
    hour, mode_name, gaps,
    case when gaps >= 50 then bunched_share end as bunched_share
from hours
qualify sum(bunched) over (partition by mode_name) > 0
order by hour
```

<LineChart
  emptySet=pass
  emptyMessage="No data for this selection"
  data={by_hour}
  x=hour
  y=bunched_share
  series=mode_name
  seriesColors={modeColours}
  xType=value
  sort=false
  markers=true
  handleMissing=gap
  echartsOptions={hourAxis}
  yFmt=pct1
  title="Gaps bunched, by hour"
  subtitle="Sydney time; hours under 50 gaps left blank"
/>

</div>
<div>

<BarChart
  emptySet=pass
  emptyMessage="No bunches for this selection"
  data={bunch_daily}
  x=service_day
  y=bunches
  xType=category
  xLabelWrap=true
  sort=false
  fillColor="#2a788e"
  yFmt=num0
  title="Bunches, by day"
  subtitle="A count: weekdays run more services"
  echartsOptions={chartFont}
/>

</div>
</div>

## Routes that bunch most

```sql routes
with ev as (
    select
        mode, mode_name,
        upper(region[1]) || region[2:] as region_label,
        region,
        route_id,
        route_short_name as route,
        count(*) as bunches,
        median(stops_bunched) as median_stops_together,
        median(min_gap_s) / 60 as median_closest_gap_min,
        median(scheduled_gap_s) / 60 as median_timetabled_gap_min
    from transit.bunching_events
    where day_type like '${inputs.day_type.value}'
        and mode_name like '${inputs.mode.value}'
    group by all
),
gaps as (
    -- share of the route's measured gaps that were bunched (stops with
    -- three or more gaps and a known position, as on the map)
    select mode, region, route_id,
        sum(bunched) / nullif(sum(headways), 0) as bunched_share
    from transit.bunching_hotspots
    where day_type like '${inputs.day_type.value}'
        and mode_name like '${inputs.mode.value}'
    group by all
)
select
    ev.mode_name,
    ev.region_label as region,
    ev.route_id,
    ev.route,
    ev.bunches,
    gaps.bunched_share,
    ev.median_stops_together,
    ev.median_closest_gap_min,
    ev.median_timetabled_gap_min,
    '/modes/' || case ev.mode_name when 'Bus' then 'bus' when 'Trains' then 'train'
        when 'Metro' then 'metro' when 'Light rail' then 'lightrail'
        when 'Ferries' then 'ferry' else 'bus' end || '.png' as mode_icon
from ev
left join gaps using (mode, region, route_id)
order by ev.bunches desc
```

Ranked by how many bunches were detected, so busy routes rank higher: a count of events, not a reliability league table. Search finds any route.

<DataTable data={routes} emptySet=pass emptyMessage="No bunches for this selection" rows=10 search=true sortable=false>
  <Column id=mode_icon title=" " contentType=image height=20 alt=mode_name />
  <Column id=route title="Route" />
  <Column id=bunches title="Bunches" fmt=num0 contentType=bar barColor="#a9d6d2" />
  <Column id=bunched_share title="Gaps bunched" fmt=pct1 />
  <Column id=median_stops_together title="Median stops bunched" fmt=num0 />
  <Column id=median_closest_gap_min title="Median closest gap, min" fmt=num1 />
  <Column id=median_timetabled_gap_min title="Median planned gap, min" fmt=num1 />
  <Column id=mode_name title="Mode" />
  <Column id=region title="Region" />
</DataTable>

## Every bunch

```sql events
select
    service_date,
    first_bunched as from_time,
    mode_name as mode,
    route_short_name as route,
    stops_bunched,
    stops_paired,
    min_gap_s,
    scheduled_gap_s,
    lead_trip_id,
    follow_trip_id
from transit.bunching_events
where day_type like '${inputs.day_type.value}'
    and mode_name like '${inputs.mode.value}'
order by service_date desc, from_time
```

<DataTable data={events} emptySet=pass emptyMessage="No bunches for this selection" rows=10 search=true sortable=false>
  <Column id=route title="Route" />
  <Column id=from_time title="From" />
  <Column id=stops_bunched title="Stops bunched" fmt=num0 />
  <Column id=stops_paired title="Stops compared" fmt=num0 />
  <Column id=min_gap_s title="Closest, s" fmt=num0 />
  <Column id=scheduled_gap_s title="Planned, s" fmt=num0 />
  <Column id=service_date title="Day" />
  <Column id=mode title="Mode" />
  <Column id=lead_trip_id title="Leading trip" />
  <Column id=follow_trip_id title="Following trip" />
</DataTable>
