---
title: The delay at Campsie that wasn't there
hide_title: true
hide_toc: true
---

<!--
  Case study (Mike, 17 Dec 2026). The figures come from the gold tables
  on the collector after the 16 Dec nightly build (b38d354, green), by
  the queries in docs/queries (00 to 04), run read-only on 17 Dec. The
  one extra check is marked as such. The public extract has no
  stop-level rows, so the tables here are written out, not queried.
-->

<div class="lede">
  <span class="eyebrow">Case study</span>
  <h1 class="question">Was the metro late at Campsie?</h1>
  <p class="context">Wednesday 16 December 2026, about 7:30 pm. One rider told Google Maps there were delays at Campsie on the M1 towards Tallawong. The official feed said nothing. This page checks the evening train by train.</p>
</div>

## What we found

- **Every train ran.** All 22 metro trains timetabled to leave Campsie towards Tallawong from 6:30 to 9 pm ran. None was cancelled, and none was missing from the feed. The 24 trains the other way, from Central towards Bankstown, all ran too.
- **TfNSW posted no alert.** No service alert that evening named Campsie, Metro or M1.
- **The trains the feed measured were on time.** None of them was a minute late.
- **The timetable changed at 7:14 pm.** Until the 7:14, a train left Campsie every 4 minutes. After it, a train left every 10 minutes. A rider who reached the platform just after 7:14 waited 10 minutes. That wait was timetabled, but it can feel like a delay.

## How much the feed could see

The feed gave a measured time at Campsie for only 2 of the 22 trains. They left 0 and 0.4 minutes late. A wider check looked at every M1 stop from 6:30 to 9 pm. It is not one of the saved queries. It found 89 stop times on 8 trips, all measured, and none of them was a minute or more late. The latest was 29 seconds late.

So the data shows no delay on any train it measured. It can't prove that every train was on time, because most trips that evening have no stop-level times.

## Trains towards Tallawong, by hour

| Hour | Due | Ran | Cancelled | Never seen |
|---|---|---|---|---|
| 6:30 to 7 pm | 8 | 8 | 0 | 0 |
| 7 pm | 8 | 8 | 0 | 0 |
| 8 pm to 9 pm | 6 | 6 | 0 | 0 |
| **All** | **22** | **22** | **0** | **0** |

## Every train from 7 pm

| Due | Towards | Platform | Result | Left | Minutes late |
|---|---|---|---|---|---|
| 7:02 pm | Tallawong | 1 | ran | | |
| 7:06 pm | Tallawong | 1 | ran | 7:05 pm | 0.0 |
| 7:10 pm | Tallawong | 1 | ran | | |
| 7:14 pm | Tallawong | 1 | ran | | |
| 7:24 pm | Tallawong | 1 | ran | | |
| 7:34 pm | Tallawong | 1 | ran | | |
| 7:44 pm | Tallawong | 1 | ran | | |
| 7:54 pm | Tallawong | 1 | ran | | |
| 8:04 pm | Tallawong | 1 | ran | | |
| 8:14 pm | Tallawong | 1 | ran | | |
| 8:24 pm | Tallawong | 1 | ran | 8:24 pm | 0.4 |
| 8:34 pm | Tallawong | 1 | ran | | |
| 8:44 pm | Tallawong | 1 | ran | | |
| 8:54 pm | Tallawong | 1 | ran | | |

A blank time means the feed gave no measured time for that train at Campsie. Times are Sydney time.

## The rider's own train

The person who saw the report boarded at Marrickville, closer to the city on the same line. Google Maps showed their 7:43 pm train as live and on time. Our data agrees that it ran as timetabled. All 8 trains from Marrickville towards Central from 7:15 to 8:15 pm ran. The gap there also grew from 4 minutes to 10 after the 7:23.

## Two cases side by side

At [Strathfield on 15 December](/stories/strathfield-15-dec), riders saw nothing on two platforms and the feed showed why: 15 trains cancelled and 3 never seen. At Campsie a day later, one rider reported a delay and the feed showed none. In both cases the timetable and the live feed, read together, explain what riders saw: a real outage in one case and a timetabled step from 4-minute to 10-minute gaps in the other.

A trip-planning app shows one trip at one moment. This lakehouse keeps every train on every night, so a report like this one can be checked the next morning.

## How this was found

The tables come from the gold tables on the collector, read with the queries in [docs/queries](https://github.com/tuannm3812/sydney-transit-lakehouse/tree/main/docs/queries) with `mode = 'metro'`, `day = 2026-12-16`, Campsie (219410) and Central (200060), from 6:30 to 9 pm. The alert check (04) read the alert files directly, from 6 to 9:30 pm. "Never seen" means the trip never appeared in the feed at all (see [About](/about)).
