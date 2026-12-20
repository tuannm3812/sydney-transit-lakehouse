---
title: Punctuality
hide_title: true
sidebar_position: 4
---

<script>
  // TfNSW mode colours (lakehouse-deck scripts/colours.py).
  const modeColours = {
    'Bus': ['#00B5EF', '#00B5EF'], 'Trains': ['#F6891F', '#F6891F'],
    'Metro': ['#00959A', '#00959A'], 'Light rail': ['#EE343F', '#EE343F'],
    'Ferries': ['#5AB031', '#5AB031'], 'NSW TrainLink': ['#B9C0C7', '#B9C0C7'],
    'Coaches': ['#B9C0C7', '#B9C0C7']
  };
  // Integer hours on a 0 to 23 axis (LineChart has no xMin or xMax).
  const hourAxis = {
    textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' },
    xAxis: { min: -1, max: 24, interval: 3,
      axisLabel: { showMinLabel: false, showMaxLabel: false,
        formatter: (h) => (h < 0 || h > 23 ? '' : String(h).padStart(2, '0') + ':00') } }
  };
  // A small trend line: one point per service day (see ghosts.md).
  const spark = (rows, key) => {
    const v = Array.from(rows ?? []).map((r) => Number(r[key]) || 0);
    if (v.length < 2) return '';
    const max = Math.max(...v) || 1;
    return v.map((x, i) => `${(100 * i / (v.length - 1)).toFixed(1)},${(26 - 24 * x / max).toFixed(1)}`).join(' ');
  };
  const chartFont = { textStyle: { fontFamily: '"Google Sans", Inter, sans-serif' } };
  // Day labels thin out on a phone instead of collapsing to an ellipsis.
  const dayAxis = { ...chartFont, xAxis: { axisLabel: { interval: 'auto', hideOverlap: true } } };
</script>

<div class="lede">
  <span class="eyebrow">Punctuality</span>
  <h1 class="question">Do services arrive when the timetable says?</h1>
  <p class="context">A stop arrival is on time from one minute early to five minutes late. Trains and metro mostly are; buses miss that window about one time in three, and most of all for trips that start around 3 pm, when school finishes.</p>
</div>

```sql edition
select
    count(*) as service_days,
    strftime(min(service_date), '%a %-d %b') as first_label,
    strftime(max(service_date), '%a %-d %b %Y') as last_label
from transit.service_days
```

{#if edition.length > 0 && edition[0].service_days > 0}
<p class="edition"><span>Edition: <b>{edition[0].first_label} to {edition[0].last_label}</b></span><a href="#how-punctuality-is-measured">How punctuality is measured</a></p>
{/if}

<div class="toolbar">

<Dropdown name=day_type title="Days" defaultValue="%">
  <DropdownOption value="%" valueLabel="Weekdays and weekends" />
  <DropdownOption value="weekday" valueLabel="Weekdays" />
  <DropdownOption value="weekend" valueLabel="Weekends" />
</Dropdown>

<Dropdown name=region title="Region" defaultValue="sydney">
  <DropdownOption value="sydney" valueLabel="Sydney" />
  <DropdownOption value="regional" valueLabel="Regional" />
</Dropdown>

</div>

<p class="caption">Both filters apply to everything on this page. Light rail is left out: its feed gives no stop arrivals.</p>

```sql rh
-- Route-hours with measured arrivals. The public extract carries no
-- arrival count, so shares are weighted by trips ran (close, not exact).
select
    r.*,
    d.day_type
from transit.route_hour r
join (select service_date, day_type from transit.service_days) d
    using (service_date)
where r.on_time_share is not null
    and r.trips_ran > 0
    and d.day_type like '${inputs.day_type.value}'
    and r.region like '${inputs.region.value}'
```

```sql by_mode
select
    mode_name,
    sum(trips_ran) as trips,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share,
    sum(mean_delay_s * trips_ran) / sum(trips_ran) / 60 as mean_delay_min
from ${rh}
group by mode_name
order by trips desc
```

```sql bus_daily
select
    service_date,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share
from ${rh}
where mode = 'bus'
group by service_date
order by service_date
```

```sql bus_worst_hour
select
    case
        when local_hour = 0 then 'midnight'
        when local_hour = 12 then 'noon'
        when local_hour < 12 then local_hour::int::varchar || ' am'
        else (local_hour - 12)::int::varchar || ' pm'
    end as hour_label,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share,
    sum(trips_ran) as trips
from ${rh}
where mode = 'bus'
group by local_hour
having sum(trips_ran) >= 500
order by on_time_share
limit 1
```

```sql headline
select
    max(case when mode = 'bus' then s end) as bus_share,
    max(case when mode = 'train' then s end) as train_share,
    max(case when mode = 'metro' then s end) as metro_share,
    max(case when mode = 'ferry' then s end) as ferry_share
from (
    select mode, sum(on_time_share * trips_ran) / sum(trips_ran) as s
    from ${rh}
    group by mode
)
```

{#if headline.length > 0 && headline[0].bus_share !== null}
<div class="figures">
  <div class="figure lead">
    <span class="label">Bus arrivals on time</span>
    <span class="value"><Value data={headline} column=bus_share fmt=pct0 /></span>
    <span class="note">by service day</span>
    {#if bus_daily.length > 1}<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points={spark(bus_daily, 'on_time_share')} /></svg>{/if}
  </div>
  <div class="figure">
    <span class="label">Trains on time</span>
    <span class="value"><Value data={headline} column=train_share fmt=pct0 /></span>
    <span class="note">the feed never reports a train early</span>
  </div>
  <div class="figure">
    <span class="label">Metro on time</span>
    <span class="value"><Value data={headline} column=metro_share fmt=pct0 /></span>
    <span class="note">M1, all stations</span>
  </div>
  {#if bus_worst_hour.length > 0}
  <div class="figure">
    <span class="label">Worst bus hour</span>
    <span class="value">{bus_worst_hour[0].hour_label}</span>
    <span class="note"><Value data={bus_worst_hour} column=on_time_share fmt=pct0 /> of arrivals on time, for trips starting in that hour</span>
  </div>
  {/if}
</div>
{/if}

```sql early_late
-- Bus route-hours whose mean arrival was over a minute early or over
-- five minutes late, in the worst hour and at 11 am for comparison.
select
    sum(trips_ran) filter (where mean_delay_s < -60) / sum(trips_ran) as early_share,
    sum(trips_ran) filter (where mean_delay_s > 300) / sum(trips_ran) as late_share
from ${rh}
where mode = 'bus'
    and local_hour = 15
```

```sql bunch_by_delay
-- Bus route-hours with 20 or more gaps, split into fifths by their
-- 90th percentile delay.
with x as (
    select *, ntile(5) over (order by p90_delay_s) as fifth
    from ${rh}
    where mode = 'bus' and headways >= 20 and p90_delay_s is not null
        and bunched_share is not null
)
select
    fifth,
    case fifth
        when 1 then 'Most punctual fifth'
        when 5 then 'Least punctual fifth'
        else 'Fifth ' || fifth::varchar
    end as fifth_label,
    round(min(p90_delay_s) / 60, 1) as p90_from_min,
    round(max(p90_delay_s) / 60, 1) as p90_to_min,
    sum(bunched_share * headways) / sum(headways) as bunched_share,
    sum(headways) as gaps
from x
group by fifth
order by fifth
```

{#if bus_worst_hour.length > 0 && bunch_by_delay.length === 5}
<div class="takeaway">
  <span class="tk-label">Takeaway</span>
  <ol>
    <li><span class="mk">1</span><span><b>Buses are least punctual around {bus_worst_hour[0].hour_label}:</b> <Value data={bus_worst_hour} column=on_time_share fmt=pct0 /> of arrivals on time.{' '}{#if early_late.length > 0 && early_late[0].early_share !== null} For trips starting at 3 pm, <Value data={early_late} column=early_share fmt=pct0 /> ran over a minute early on average and <Value data={early_late} column=late_share fmt=pct0 /> over five minutes late, weighted by trips.{/if}</span></li>
    <li><span class="mk">2</span><span><b>Late buses bunch.</b> In the least punctual fifth of bus route-hours, <Value data={bunch_by_delay} row=4 column=bunched_share fmt=pct1 /> of gaps were bunched, against <Value data={bunch_by_delay} row=0 column=bunched_share fmt=pct1 /> in the most punctual fifth.</span></li>
  </ol>
</div>
{/if}

## When it slips

<div class="grid2">
<div>

```sql by_hour
-- An hour with fewer than 50 trips keeps its row with no share, so the
-- line breaks there instead of joining across it.
select
    local_hour as hour,
    mode_name,
    sum(trips_ran) as trips,
    case when sum(trips_ran) >= 50
        then sum(on_time_share * trips_ran) / sum(trips_ran) end as on_time_share
from ${rh}
group by all
order by hour
```

<LineChart
  emptySet=pass
  emptyMessage="No data for this selection"
  data={by_hour}
  x=hour
  y=on_time_share
  series=mode_name
  seriesColors={modeColours}
  xType=value
  sort=false
  markers=true
  handleMissing=gap
  echartsOptions={hourAxis}
  yFmt=pct0
  yMax=1
  title="Arrivals on time, by hour"
  subtitle="Hour of the trip's start; under 50 trips left blank"
/>

</div>
<div>

```sql delay_by_hour
select
    local_hour as hour,
    mode_name,
    case when sum(trips_ran) >= 50
        then sum(mean_delay_s * trips_ran) / sum(trips_ran) / 60 end as mean_delay_min
from ${rh}
group by all
order by hour
```

<LineChart
  emptySet=pass
  emptyMessage="No data for this selection"
  data={delay_by_hour}
  x=hour
  y=mean_delay_min
  series=mode_name
  seriesColors={modeColours}
  xType=value
  sort=false
  markers=true
  handleMissing=gap
  echartsOptions={hourAxis}
  yFmt=num1
  title="Mean delay, minutes, by hour"
  subtitle="Above zero is late"
/>

</div>
</div>

```sql by_day
select
    service_date,
    strftime(service_date, '%-d/%-m') as service_day,
    mode_name,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share
from ${rh}
group by all
order by service_date
```

<LineChart
  emptySet=pass
  emptyMessage="No data for this selection"
  data={by_day}
  x=service_day
  y=on_time_share
  series=mode_name
  seriesColors={modeColours}
  xType=category
  sort=false
  markers=true
  yFmt=pct0
  yMax=1
  title="Arrivals on time, by day"
  subtitle="Each mode, each service day"
  echartsOptions={dayAxis}
/>

## Late buses bunch

When a bus falls behind, more riders are waiting at each stop, it slows further and the one behind catches up. The bunching radar and punctuality are two views of the same problem.

<BarChart
  emptySet=pass
  emptyMessage="No bus route-hours with 20 gaps in this selection"
  data={bunch_by_delay}
  x=fifth_label
  y=bunched_share
  xType=category
  sort=false
  fillColor="#2a788e"
  yFmt=pct1
  title="Bus gaps bunched, by how late the route-hour ran"
  subtitle="Route-hours with 20+ gaps, by 90th percentile delay"
  echartsOptions={chartFont}
/>

<details>
  <summary>The fifths as a table</summary>

<DataTable data={bunch_by_delay} sortable=false emptySet=pass emptyMessage="No data for this selection">
  <Column id=fifth_label title="Route-hours" />
  <Column id=bunched_share title="Gaps bunched" fmt=pct1 />
  <Column id=p90_from_min title="90th percentile delay from, min" fmt=num1 />
  <Column id=p90_to_min title="to, min" fmt=num1 />
  <Column id=gaps title="Gaps" fmt=num0 />
</DataTable>

</details>

## Train and metro lines

```sql lines
select
    route_short_name as line,
    mode_name,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share,
    sum(mean_delay_s * trips_ran) / sum(trips_ran) / 60 as mean_delay_min,
    sum(trips_ran) as trips,
    '/modes/' || case mode when 'metro' then 'metro' else 'train' end || '.png' as mode_icon
from ${rh}
where mode in ('train', 'metro')
group by all
having sum(trips_ran) >= 50
order by on_time_share
```

Intercity lines (Central Coast and Newcastle, South Coast, Blue Mountains) run late more often than the suburban lines.

<DataTable data={lines} rows=20 sortable=false emptySet=pass emptyMessage="No train or metro data for this selection">
  <Column id=mode_icon title=" " contentType=image height=20 alt=mode_name />
  <Column id=line title="Line" />
  <Column id=on_time_share title="On time" fmt=pct1 />
  <Column id=mean_delay_min title="Delay, min" fmt=num1 />
  <Column id=trips title="Trips" fmt=num0 />
</DataTable>

## Bus routes

```sql routes
select
    route_short_name as route,
    agency_name as operator,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share,
    sum(mean_delay_s * trips_ran) / sum(trips_ran) / 60 as mean_delay_min,
    sum(p90_delay_s * trips_ran) / sum(trips_ran) / 60 as p90_delay_min,
    sum(trips_ran) as trips
from ${rh}
where mode = 'bus'
group by all
having sum(trips_ran) >= 200
order by on_time_share
```

Routes with at least 200 trips in the selection, least punctual first. Delay is the mean, and a negative one means the route ran early on average, which is also off time. Search finds any route.

<DataTable data={routes} rows=10 search=true sortable=false emptySet=pass emptyMessage="No bus route has 200 trips in this selection">
  <Column id=route title="Route" />
  <Column id=on_time_share title="On time" fmt=pct1 />
  <Column id=mean_delay_min title="Delay, min" fmt=num1 />
  <Column id=trips title="Trips" fmt=num0 />
  <Column id=operator title="Operator" />
</DataTable>

<details>
  <summary>Bus operators</summary>

```sql operators
select
    agency_name as operator,
    sum(on_time_share * trips_ran) / sum(trips_ran) as on_time_share,
    sum(mean_delay_s * trips_ran) / sum(trips_ran) / 60 as mean_delay_min,
    sum(trips_ran) as trips
from ${rh}
where mode = 'bus'
group by all
having sum(trips_ran) >= 2000
order by on_time_share
```

<DataTable data={operators} rows=20 sortable=false emptySet=pass emptyMessage="No operator has 2,000 trips in this selection">
  <Column id=operator title="Operator" wrap=true />
  <Column id=on_time_share title="On time" fmt=pct1 />
  <Column id=mean_delay_min title="Mean delay, min" fmt=num1 />
  <Column id=trips title="Trips" fmt=num0 />
</DataTable>

</details>

## How punctuality is measured

<details>
  <summary>The exact rule and its limits</summary>

- **On time** is a stop arrival from 1 minute early to 5 minutes late against the timetable. Each arrival is the feed's own last time for that stop before the vehicle passed it.
- **Trains:** the Sydney Trains feed sends delays, never an early time, so an early train counts as on time, and a train's first stop has no arrival.
- **Ferries:** F4, F5, F6 and F8 have no measured arrivals in the feed, and F3 and F10 only some, so ferry figures cover the other routes.
- **Light rail** is left out: its feed gives no stop arrivals.
- **Weights:** the public extract gives each route and hour its share of on-time arrivals, not the number of arrivals, so this page weights each route-hour by the trips that ran in it. The result is close to an arrival-weighted share but not exact.
- **Hours** are the Sydney hour of each trip's scheduled start, not of each arrival.
- This is not Transport for NSW's official on-time performance, which uses its own measures.

</details>
