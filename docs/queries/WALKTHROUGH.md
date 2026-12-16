# Walkthrough: Strathfield to Central, night of 15 Dec 2026

A rider waited a long time at Strathfield after 11 pm on Tuesday 15 Dec
2026 for a train to Central. This walks through how the lakehouse shows
what happened, with each query in this folder, the output it gave, and a
check of the cause against outside reports.

- **Data:** the gold database on the collector after 15 Dec was rebuilt
  at b38d354 (16 Dec 2026), opened read-only. Run 16 Dec, Sydney.
- **Window:** trains timetabled to leave Strathfield for Central from
  10 pm to 1:30 am (service-day seconds 79200 to 91800).
- **Times:** Sydney time. Trains after midnight still belong to the
  service day of 15 Dec.
- **Screenshots:** each step ends with the session from a read-only
  re-run on the collector, 16 Dec 2026 about 21:52 UTC at b38d354 (gold
  image, data mounted read-only). The text is in
  `decks/tools/assets/terminal/case/`; the tools deck shows the same.

**Correction, 17 Dec 2026.** The first version of step 2 showed a time
each train left and said 15 of the 22 trains that ran were reported 0
minutes late. Those times came from an earlier quick query that did
not check `time_known`, not from `01`: run on the same gold, `01` has a
measured time for only 3 of the 22. Step 2 and the case-study page now
show what `01` returns. Every count of trains that ran, were cancelled
or were never seen is unchanged.

## Step 1. Find the stations (`00_find_station.sql`)

```sql
set variable station_name = 'Strathfield';
.read docs/queries/00_find_station.sql
```

| station_id | stop_name |
|---|---|
| 213510 | Strathfield Station |

The same with `'Central'` gives `200060`, Central Station.

![Step 1 on the collector](img/00.png)

## Step 2. Every train from Strathfield to Central (`01_trains_between_stations.sql`)

```sql
set variable day = date '2026-12-15';
set variable mode = 'train';
set variable from_station_id = '213510';
set variable to_station_id = '200060';
set variable from_s = 22 * 3600;
set variable to_s = 25 * 3600 + 30 * 60;
.read docs/queries/01_trains_between_stations.sql
```

It finds 40 trains. The rows from 10:45 pm:

| due | line | towards | platform | result |
|---|---|---|---|---|
| 22:46 | T2 | City Circle via Granville | 7 | ran |
| 22:49 | T9 | Central | 5 | cancelled |
| 22:52 | T2 | City Circle via Town Hall | 7 | ran |
| 22:56 | T1 | Hornsby via Gordon | 4 | cancelled |
| 23:04 | Blue Mountains | Central | 2 | ran |
| 23:04 | T9 | Central | 5 | cancelled |
| 23:07 | T3 | City Circle via Regents Park | 7 | ran |
| 23:11 | T1 | Lindfield via Central | 4 | cancelled |
| 23:12 | Central Coast | Central | 1 | ran |
| 23:16 | T2 | City Circle via Granville | 7 | ran |
| 23:19 | T9 | Central | 5 | cancelled |
| 23:22 | T2 | City Circle via Town Hall | 7 | ran |
| 23:26 | T1 | Hornsby via Gordon | 4 | cancelled |
| 23:34 | T9 | Central | 5 | cancelled |
| 23:37 | T3 | City Circle via Regents Park | 7 | ran |
| 23:41 | T1 | Lindfield via Central | 4 | cancelled |
| 23:46 | T2 | City Circle via Granville | 7 | ran |
| 23:49 | T9 | Central | 5 | never seen |
| 23:52 | T2 | City Circle via Town Hall | 7 | ran |
| 23:56 | T1 | Hornsby via Gordon | 4 | cancelled |
| 00:04 | T9 | Central | 5 | cancelled |
| 00:07 | T3 | City Circle via Regents Park | 7 | ran |
| 00:11 | T1 | Berowra via Gordon | 4 | cancelled |
| 00:15 | Central Coast | Central | 1 | ran |
| 00:16 | T2 | City Circle via Granville | 7 | ran |
| 00:29 | Blue Mountains | Central | 1 | ran |

`left_at` and `delay_min` are empty on every one of these rows. Counted over all 40 trains:

| result | trains | with left_at |
|---|---|---|
| ran | 22 | 3 |
| cancelled | 15 | 1 |
| never seen | 3 | 0 |

**How to read it.** `result` is the trip's outcome in
`gold.fct_trip_outcome`: cancelled is what the feed said; never seen
means the trip never appeared in the feed at all. `left_at` is filled
only where `gold.fct_stop_arrival` has a measured time at the stop
(`time_known`). Sydney Trains sends most trains as 0 minutes late and
never early (D-059), and gold does not treat that as a measured time,
so only 3 of the 22 trains that ran have one at Strathfield. How late
the others left can't be told from the feed.

One row before 10:45 pm is odd: a T1 due at 10:41 pm is cancelled in
the feed but has a time at Strathfield of 10:51 pm. It counts as
cancelled, as the feed said.

The re-run on 16 Dec matched every count above, but `left_at` was
empty on every row from 22:45: only 4 of the 40 trains (3 that ran, 1
cancelled) had a measured time at Strathfield. So the `left_at` column
and the lateness counts above are from the first run and are not
quoted in the deck until they are checked against current gold.

![Step 2 on the collector](img/01.png)

## Step 3. Totals by line and hour (`02_trains_by_line_and_hour.sql`)

| line | due | ran | cancelled | never_seen |
|---|---|---|---|---|
| T2 | 11 | 11 | 0 | 0 |
| T1 | 9 | 0 | 9 | 0 |
| T9 | 9 | 0 | 6 | 3 |
| T3 | 5 | 5 | 0 | 0 |
| Blue Mountains | 3 | 3 | 0 | 0 |
| Central Coast | 3 | 3 | 0 | 0 |

| hour | ran | cancelled | never_seen |
|---|---|---|---|
| 22 | 10 | 6 | 2 |
| 23 | 8 | 7 | 1 |
| 24 and 25 (midnight to 1:30 am, combined here) | 4 | 2 | 0 |

**How to read it.** 22 of 40 trains ran. Every T1 (platform 4) and T9
(platform 5) train failed; every other line ran. These counts matched an
independent count made the same morning.

![Step 3 on the collector](img/02.png)

## Step 4. Waits between trains (`03_gaps_between_trains.sql`)

On platform 7, the trains that ran were timetabled 6 to 15 minutes
apart. Across all platforms, the longest timetabled gaps between trains
that ran:

| after_train_due | next_train_due | gap_min |
|---|---|---|
| 23:22 | 23:37 | 15 |
| 23:52 | 00:07 | 14 |
| 00:16 | 00:29 | 13 |

**How to read it.** These are timetabled gaps between trains that ran.
The feed gave measured times for too few of them to time the real gaps,
so `reported_gap_min` was empty. A rider on platform 4 or 5 had no train
at all; one who moved to platform 7 waited at most about 15 minutes.

![Step 4 on the collector](img/03.png)

## Step 5. The feed's own reason (`04_alerts_at_the_time.sql`)

```sql
set variable station_name = 'Strathfield';
set variable window_start = timestamptz '2026-12-15 22:00:00+11';
set variable window_end = timestamptz '2026-12-16 01:30:00+11';
.read docs/queries/04_alerts_at_the_time.sql
```

| first_seen | last_seen | effect | header |
|---|---|---|---|
| 15 Dec 17:50 | 15 Dec 23:37 | NO_SERVICE | Now ending at Strathfield due to a tree blocking the track and damaging the overhead wiring at Waitara |

On the collector the alert view pointed at files the hourly compaction
had replaced, so this ran on the alert files read directly, as the
query's comment explains.

**How to read it.** TfNSW's alert names the cause and explains the
pattern: trains from the north via Waitara were ending at Strathfield,
so T1 and T9 trains towards Central did not run, while lines from the
west and south-west (T2, T3, intercity) were not affected.

![Step 5 on the collector](img/04.png)

## Step 6. Check the cause against outside reports

Reports from that evening say a severe thunderstorm hit Sydney at about
4 pm on 15 Dec: about 15,000 homes lost power, Bankstown had 49 mm of
rain between 3 and 6 pm, and a tree on the tracks suspended trains
between Gordon and Hornsby, the stretch that includes Waitara.

- [N Globe, 15 Dec 2026](https://nglobenews.com/en/article/sydney-severe-thunderstorm-15000-without-power-bankstown-2026-12-15):
  power, rain, and trains suspended between Gordon and Hornsby after a
  tree came down on the tracks.
- [News USA Today, 15 Dec 2026](https://news-usa.today/severe-storm-slams-sydney-cuts-power-to-15000-homes-and-halts-trains/):
  the same tree between Gordon and Hornsby, and the Bankstown metro line
  shut by a power cut at about 5 pm.
- [The Watchers, 15 Dec 2026](https://watchers.news/2026/12/15/sydney-severe-thunderstorm-flash-flooding/):
  the storm and flooding only; it does not mention trains.

Each link was opened again on 16 Dec 2026.

These are smaller outlets; no TfNSW media release or major paper report
of the Waitara tree itself was found. So the TfNSW alert is the main
source for the cause, and the news is supporting evidence.

## What it shows

The daily brief for 15 Dec said 98.8% of checked trips ran network-wide,
which is true and hides this night. Station and platform rows tell "my
train was cancelled" apart from "the network was fine". It is one
night, a case study, not a trend.
