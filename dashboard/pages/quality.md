---
title: Data quality
hide_title: true
sidebar_position: 6
---

<div class="lede">
  <span class="eyebrow">Data quality</span>
  <h1 class="question">Can you trust these numbers?</h1>
  <p class="context">Every number on this site comes from a build that runs these checks. A failed check is shown here, not hidden, with what it means.</p>
</div>

```sql summary
select
    max(built_sydney) as built_sydney,
    count(*) filter (where resource_type = 'test') as tests,
    count(*) filter (where resource_type = 'test' and status = 'pass') as tests_passed,
    count(*) filter (where resource_type = 'model') as models
from transit.quality
```

```sql failed
select check_label, node as check_name, failures as failing_rows
from transit.quality
where status not in ('pass', 'success')
order by node
```

```sql edition
select
    count(*) as service_days,
    strftime(min(service_date), '%a %-d %b') as first_label,
    strftime(max(service_date), '%a %-d %b %Y') as last_label
from transit.service_days
```

{#if edition.length > 0 && edition[0].service_days > 0}
<p class="edition"><span>Edition: <b>{edition[0].first_label} to {edition[0].last_label}</b></span>{#if summary.length > 0 && summary[0].built_sydney}<span>Built {summary[0].built_sydney}, Sydney time</span>{/if}</p>
{/if}

{#if summary.length === 0 || summary[0].tests === 0}

<p class="notice" role="status">No test results are recorded for this edition.</p>

{:else if failed.length > 0}

<p class="notice" role="status"><b>{failed.length} {failed.length === 1 ? 'check needs' : 'checks need'} review.</b> The site is published with the result shown, not hidden. <a href="#checks-that-failed">See what failed</a>.</p>

{:else}

<p class="notice ok" role="status"><b>Every recorded check passed</b> in the build behind this edition.</p>

{/if}

{#if summary.length > 0 && summary[0].tests > 0}
<div class="figures three">
  <div class="figure" class:lead={failed.length === 0} class:attention={failed.length > 0}>
    <span class="label">Checks passed</span>
    <span class="value"><Value data={summary} column=tests_passed fmt=num0 /></span>
    <span class="note">of <Value data={summary} column=tests fmt=num0 /> run</span>
  </div>
  <div class="figure">
    <span class="label">Tables built</span>
    <span class="value"><Value data={summary} column=models fmt=num0 /></span>
    <span class="note">by dbt on DuckDB</span>
  </div>
  <div class="figure">
    <span class="label">Days in this edition</span>
    <span class="value"><Value data={edition} column=service_days fmt=num0 /></span>
    <span class="note">complete service days only</span>
  </div>
</div>
{/if}

## Realtime trips that match the timetable

```sql match
select
    service_date, mode_name, realtime_trips, matched_trips, match_share,
    unplanned_trips + blip_trips + unlisted_trips as set_aside
from transit.trip_match
order by service_date desc, mode_name
```

<p class="swipe-hint">Swipe the table sideways for the trip counts.</p>

<DataTable data={match} emptySet=pass emptyMessage="No trip-match results in this edition" rows=10 sortable=false>
  <Column id=service_date title="Day" />
  <Column id=mode_name title="Mode" />
  <Column id=match_share title="Matched" fmt=pct1 />
  <Column id=matched_trips title="Matched trips" fmt=num0 />
  <Column id=realtime_trips title="Live trips checked" fmt=num0 />
  <Column id=set_aside title="Set aside" fmt=num0 />
</DataTable>

A live trip is checked unless it is one the timetable could not hold, and those are set aside: Sydney Trains' unplanned runs, trip ids seen for only a moment, and train and metro trip ids in no published timetable (D-059, D-099).

## Checks that failed

{#if failed.length > 0}

<DataTable data={failed} sortable=false>
  <Column id=check_label title="What was checked" wrap=true />
  <Column id=failing_rows title="Failing rows" fmt=num0 />
  <Column id=check_name title="Test id" wrap=true />
</DataTable>

The public results do not yet say which service day a failure came from. Each build starts a day before the first day shown (I-21), so a failure can come from that extra, partly captured day; until the results carry the day, treat any failure as one that may affect the numbers.

{:else if summary.length > 0 && summary[0].tests > 0}

None: every check in the last build passed.

{:else}

No check results are recorded for this build.

{/if}

## Every check in the last build

```sql checks
select
    case when status in ('pass', 'success') then 'passed'
        else '✕ ' || upper(status) end
        as status,
    resource_type as kind, check_label, node, failures, seconds
from transit.quality
-- Raw status here: in ORDER BY, DuckDB reads the source column.
order by status in ('pass', 'success'), kind desc, node
```

<details>
  <summary>The full audit: every test and table</summary>

<DataTable data={checks} emptySet=pass emptyMessage="No checks recorded" rows=50 search=true sortable=false>
  <Column id=status title="Result" />
  <Column id=check_label title="What was checked" wrap=true />
  <Column id=kind title="Kind" />
  <Column id=failures title="Failing rows" fmt=num0 />
  <Column id=node title="Test or table id" wrap=true />
  <Column id=seconds title="Seconds" fmt=num1 />
</DataTable>

</details>
