# Case-study queries

Hand-run SQL for looking at one station on one night, as in the
[Strathfield case study](../../dashboard/pages/stories/strathfield-15-dec.md)
(15 Dec 2026). They read the gold database read-only: the per-day gold
tables (`gold.fct_trip_outcome`, `gold.fct_stop_arrival`) and the silver
timetable and alert views. The public extract has no stop-level rows, so
these run on the collector, not on the dashboard data.

| File | Answers |
|---|---|
| `00_find_station.sql` | a station's id from part of its name |
| `01_trains_between_stations.sql` | every train timetabled from station A to station B in a window: ran, cancelled or never seen, platform, when it left and how late (fills `leg_rows`) |
| `02_trains_by_line_and_hour.sql` | 01 summed by line and by hour |
| `03_gaps_between_trains.sql` | the timetabled wait from one train that ran to the next, per platform and across platforms |
| `04_alerts_at_the_time.sql` | TfNSW's own service alerts that named the station while the window was on |

## Running them

Open the gold database read-only, set the variables each file lists
at its top, and run 00 to 04 in one session (01 fills a temp table that
02 and 03 read). The timetable views are enough for 00 to 03. The alert
view follows the last build's window and compaction replaces its files,
so 04 says how to read the alert files directly; `gold views` would fix
the view but writes to the database, so it is not a read-only step.

```sh
duckdb -readonly data/gold/transit.duckdb
```

```sql
set variable station_name = 'Strathfield';
.read docs/queries/00_find_station.sql
set variable day = date '2026-12-15';
set variable mode = 'train';
set variable from_station_id = '<Strathfield id>';
set variable to_station_id = '<Central id>';
set variable from_s = 22 * 3600;          -- 10 pm
set variable to_s = 25 * 3600 + 30 * 60;  -- 1:30 am
.read docs/queries/01_trains_between_stations.sql
.read docs/queries/02_trains_by_line_and_hour.sql
.read docs/queries/03_gaps_between_trains.sql
set variable window_start = timestamptz '2026-12-15 22:00:00+11';
set variable window_end = timestamptz '2026-12-16 01:30:00+11';
.read docs/queries/04_alerts_at_the_time.sql
```

Times past midnight belong to the service day before (GTFS counts past
24:00), so `from_s` and `to_s` are seconds of the service day. Don't run
these beside the nightly build (about 23:30 to 00:30 UTC): the server
has 2 GB of memory. Silver realtime rows older than 14 days are dropped
(D-090), but these queries read only gold and the timetable and alert
tables, so they work on any built day.

[WALKTHROUGH.md](WALKTHROUGH.md) runs them on Strathfield to Central,
15 Dec 2026, with the real output and the news check.

`tests/test_case_study_queries.py` runs every file on a test build, so a
renamed gold column breaks the test, not the next case study.
