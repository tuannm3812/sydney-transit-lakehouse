---
title: The night of 15 December at Strathfield
hide_title: true
hide_toc: true
---

<!--
  Case study (Mike, 16 Dec 2026). The figures come from the gold tables
  on the collector after 15 Dec was rebuilt at b38d354, by the queries
  in docs/queries (00 to 04). The public extract has no stop-level
  rows, so the tables here are written out, not queried.
-->

<div class="lede">
  <span class="eyebrow">Case study</span>
  <h1 class="question">Why did nothing come on platforms 4 and 5?</h1>
  <p class="context">Tuesday 15 December 2026, Strathfield, trains towards Central from 10 pm to 1:30 am. A storm brought a tree down on the North Shore line that afternoon. By night the platforms for Central had split in two: one ran on time, the other two had nothing.</p>
</div>

## What happened

- **A storm hit Sydney at about 4 pm.** Services between Gordon and Hornsby on the North Shore line were suspended after a tree came down on the tracks.
- **TfNSW's own alert said why trains stopped short.** From 5:48 pm, and posted again at 11:35 pm, the service alerts feed carried: "Now ending at Strathfield due to a tree blocking the track and damaging the overhead wiring at Waitara."
- **Every T1 and T9 train failed.** Of the 18 timetabled through Strathfield towards Central in the window, 15 were cancelled in the feed and 3 never appeared in it.
- **The rest ran on time.** Every T2 and T3 train from platform 7, and the six intercity trains, ran within a minute of the timetable.

## Trains towards Central, by line

| Line | Platform | Due | Ran | Cancelled | Never seen |
|---|---|---|---|---|---|
| T2 Leppington & Inner West | 7 | 11 | 11 | 0 | 0 |
| T1 North Shore & Western | 4 | 9 | 0 | 9 | 0 |
| T9 Northern | 5 | 9 | 0 | 6 | 3 |
| T3 Liverpool & Inner West | 7 | 5 | 5 | 0 | 0 |
| Blue Mountains | 1, 2 | 3 | 3 | 0 | 0 |
| Central Coast & Newcastle | 1 | 3 | 3 | 0 | 0 |
| **All** | | **40** | **22** | **15** | **3** |

## By hour

| Hour | Ran | Cancelled | Never seen |
|---|---|---|---|
| 10 pm | 10 | 6 | 2 |
| 11 pm | 8 | 7 | 1 |
| Midnight to 1:30 am | 4 | 2 | 0 |

## Every train from 10:45 pm

| Due | Line | Towards | Platform | Result | Left |
|---|---|---|---|---|---|
| 10:46 pm | T2 | City Circle via Granville | 7 | ran | 10:45 pm |
| 10:49 pm | T9 | Central | 5 | cancelled | |
| 10:52 pm | T2 | City Circle via Town Hall | 7 | ran | 10:51 pm |
| 10:56 pm | T1 | Hornsby via Gordon | 4 | cancelled | |
| 11:04 pm | Blue Mountains | Central | 2 | ran | no time |
| 11:04 pm | T9 | Central | 5 | cancelled | |
| 11:07 pm | T3 | City Circle via Regents Park | 7 | ran | 11:06 pm |
| 11:11 pm | T1 | Lindfield via Central | 4 | cancelled | |
| 11:12 pm | Central Coast | Central | 1 | ran | no time |
| 11:16 pm | T2 | City Circle via Granville | 7 | ran | 11:15 pm |
| 11:19 pm | T9 | Central | 5 | cancelled | |
| 11:22 pm | T2 | City Circle via Town Hall | 7 | ran | 11:21 pm |
| 11:26 pm | T1 | Hornsby via Gordon | 4 | cancelled | |
| 11:34 pm | T9 | Central | 5 | cancelled | |
| 11:37 pm | T3 | City Circle via Regents Park | 7 | ran | 11:36 pm |
| 11:41 pm | T1 | Lindfield via Central | 4 | cancelled | |
| 11:46 pm | T2 | City Circle via Granville | 7 | ran | 11:45 pm |
| 11:49 pm | T9 | Central | 5 | never seen | |
| 11:52 pm | T2 | City Circle via Town Hall | 7 | ran | 11:51 pm |
| 11:56 pm | T1 | Hornsby via Gordon | 4 | cancelled | |
| 12:04 am | T9 | Central | 5 | cancelled | |
| 12:07 am | T3 | City Circle via Regents Park | 7 | ran | 12:06 am |
| 12:11 am | T1 | Berowra via Gordon | 4 | cancelled | |
| 12:15 am | Central Coast | Central | 1 | ran | no time |
| 12:16 am | T2 | City Circle via Granville | 7 | ran | 12:15 am |
| 12:29 am | Blue Mountains | Central | 1 | ran | no time |

"No time" means the feed tracked the train but gave no usable time at Strathfield. Times are Sydney time; trains after midnight still belong to the service day of 15 December.

## What a rider waited

- **On platform 4 or 5, nothing came** after 10:45 pm.
- **On platform 7, a train left for Central about every 15 minutes,** as timetabled. The longest waits there were 11:22 to 11:37 pm and 11:52 pm to 12:07 am.
- A rider who moved from platform 4 or 5 to platform 7 waited at most about 15 minutes. One who stayed waited for a train that never came.

## How this was found

The tables come from the gold tables on the collector, read with the queries in [docs/queries](https://github.com/tuannm3812/sydney-transit-lakehouse/tree/main/docs/queries): every train timetabled from Strathfield to Central, what the live feed showed for it, and the service alerts that named the station. The same queries work for any station pair and night the lakehouse has built.

The daily brief for this day said 98.8% of checked trips ran, which is true across the whole network and hides a night like this one. "Cancelled" is what the feed said; "never seen" means the trip never appeared in it at all (see [About](/about)).

News coverage: [N Globe, 15 Dec](https://nglobenews.com/en/article/sydney-severe-thunderstorm-15000-without-power-bankstown-2026-12-15).
