---
title: About
hide_title: true
sidebar_position: 7
hide_toc: true
---

<script>
  // BibTeX shown as text: braces in markdown would be read as Svelte.
  const bibtex = `@misc{sydney_timetable_honesty_2026,
  title        = {Sydney timetable honesty: a live lakehouse on
                  Transport for NSW GTFS-realtime feeds},
  author       = {Nguyen, Manh Tuan},
  year         = {2026},
  note         = {UTS capstone project},
  howpublished = {\\url{https://sydney-transit-lakehouse.pages.dev}}
}`;
</script>

```sql totals
select
    min(service_date) as first_day,
    max(service_date) as last_day,
    count(*) as service_days,
    sum(trips_judged) as trips_judged,
    strftime(min(service_date), '%-d %b %Y') as first_label,
    strftime(max(service_date), '%-d %b %Y') as last_label,
    format('{:,}', sum(trips_judged)::bigint) as judged_label
from transit.service_days
```

```sql build
select
    max(run_at) as built_at,
    max(built_on) as built_label
from transit.quality
```

<div class="lede">
  <span class="eyebrow">About</span>
  <h1 class="question">How this site works</h1>
  <p class="context">When the timetable says a trip runs, does the live feed show it running, and do the vehicles keep their spacing? This is an independent data engineering project, not an official Transport for NSW service. For journey planning, use Transport for NSW's own apps.</p>
</div>

{#if totals.length > 0 && totals[0].service_days > 0}
<p class="edition"><span>Edition: <b>{totals[0].first_label} to {totals[0].last_label}</b>, {totals[0].service_days} service {totals[0].service_days === 1 ? 'day' : 'days'}</span><span>{totals[0].judged_label} trips checked</span>{#if build.length > 0 && build[0].built_label}<span>Built {build[0].built_label} (UTC)</span>{/if}</p>
{/if}

## How a trip is judged

1. Each realtime trip is matched to the timetable on its trip id and service day.
2. A trip is judged only if its operator published live data that day, and the feed was captured from ten minutes before its start until three hours after its scheduled end. A gap in our own collection makes a trip unjudged, never a ghost.
3. A judged trip that no trip update or vehicle position ever named is **never seen**. One that left the feed with more than two stops to go, more than ten minutes before its scheduled end, **vanished**. Everything else **ran**, or was cancelled in the feed.
4. Bunching compares each pair of consecutive vehicles at each stop with the gap the timetable planned between the same two trips. A gap under a third of the plan is bunched, and a pair bunched at three or more stops is a **bunch**. A bus that overtakes the one ahead counts.
5. Punctuality takes the feed's last arrival time at each stop before the vehicle passed it. An arrival is **on time** from one minute early to five minutes late; the [Punctuality](/punctuality) page weights each route and hour by the trips that ran in it.

## Case studies

- [The results in one page](/results/index.html): the final report for 30 November to 10 December 2026, with its limits. This dashboard shows the newest days, so its figures differ.
- [The night of 15 December at Strathfield](/stories/strathfield-15-dec): a storm tree near Waitara, every T1 and T9 train towards Central cancelled, while T2 and T3 kept running. Train by train, with the SQL behind it.
- [The delay at Campsie that wasn't there](/stories/campsie-16-dec): one rider reported an M1 delay on 16 December. Every train ran and none was late, but the timetable went from every 4 minutes to every 10 after 7:14 pm.

## What the numbers cannot tell you

- **A few days are not a pattern.** Rankings of routes and stops need weeks of data before they are fair. Every table shows how many trips or gaps a figure rests on.
- **Never seen is not proof.** A bus can run with a broken tracker. Every report hand-checks a seeded sample of flagged trips against the raw snapshots; in the first two days, none of the 40 trips checked was lost by the pipeline (hand checks for [22 Nov](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261122.md) and [23 Nov](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/handcheck-20261123.md)).
- **Only what the feeds carry.** Operators without live data are not judged. The Sydney Trains feed never reports a train early, so an early train counts as on time, and a train's first stop has no arrival time. Light rail is not in the bunching radar, because its feed gives no stop arrivals.
- **Times are Sydney time** on the charts. Service days follow the timetable, so a trip after midnight belongs to the day before.
- **Map tiles come from Stadia Maps**, a third party; the site itself sets no cookies and has no tracking.

## The data

- **Live feeds**: Transport for NSW's GTFS-realtime vehicle positions and trip updates for buses, Sydney Trains, Metro, Inner West light rail and ferries, and the statewide service alerts. A collector polls vehicle positions every 15 seconds (ferries 30), trip updates every 30 and alerts every 60, and keeps every distinct snapshot, untouched. Buses, trains and metro have been collected since 17 November 2026, light rail and ferries since 18 November.
- **Timetable**: Transport for NSW's complete static GTFS timetable, fetched as it is republished, so each day is judged against the timetable in effect that day.
- **Source and licence**: the [Transport for NSW Open Data Hub](https://opendata.transport.nsw.gov.au/), under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Map tiles © [Stadia Maps](https://stadiamaps.com/), © [OpenMapTiles](https://openmaptiles.org/), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## How it is built

<details>
  <summary>The pipeline, for technical readers</summary>

Raw snapshots land in object storage by feed and hour. A small worker decodes them into Apache Iceberg tables (vehicle positions, stop predictions, trip states, alerts and the timetable), and dbt on DuckDB builds the marts this site reads. The site itself is static: it reads a public extract of those marts and nothing else. The code, the decisions log and every report are in the [GitHub repository](https://github.com/tuannm3812/sydney-transit-lakehouse).

A command-line analyst, "ask the network", answers questions in plain English with SQL over the same public extract, and always shows the query behind its answer. On a 30-question eval it scored 18 of 30 on the first strict run, 28 after fixing reference bugs and 30 after an external review's fixes. The questions were tuned against, so a fresh held-out set is the honest next measure.

- [Final report](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/final-report-20261214.md): results for 30 Nov to 10 Dec 2026, each gate and its evidence, cost and limits
- [Data dictionary](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/14_data_dictionary.md): every column of every table
- [The analyst](https://github.com/tuannm3812/sydney-transit-lakehouse#readme): how to run it and its eval
- [Saved queries](https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/queries/WALKTHROUGH.md): the case-study queries, step by step

</details>

## Cite this project

<pre class="cite"><code>{bibtex}</code></pre>
