-- Every train timetabled to call at one station and then another on a
-- service day, inside a window of its departure from the first: what
-- happened to it (gold.fct_trip_outcome) and when it left
-- (gold.fct_stop_arrival). Times are Sydney time. left_at is empty
-- where the feed gave no measured time. Sydney Trains never reports a
-- train early, so a delay of 0 means on time or early (D-059). A trip after
-- midnight still belongs to the service day before (GTFS times past
-- 24:00), so the window is given in seconds of the service day.
--
-- set variable day = date '2026-12-15';
-- set variable mode = 'train';
-- set variable from_station_id = '<id from 00_find_station.sql>';
-- set variable to_station_id = '<id>';
-- set variable from_s = 22 * 3600;          -- 10 pm
-- set variable to_s = 25 * 3600 + 30 * 60;  -- 1:30 am
--
-- It keeps its rows in the temp table leg_rows, which 02 to 04 read.
create or replace temp table leg_rows as
with trip as (
    select
        o.service_date,
        o.trip_id,
        o.route_short_name,
        o.trip_headsign,
        o.outcome,
        o.timetable_version,
        t.pattern_id,
        -- the UTC instant the service day's GTFS clock starts
        ((o.service_date::timestamp + interval 12 hour)
            at time zone 'Australia/Sydney') - interval 12 hour as origin
    from gold.fct_trip_outcome o
    join silver.timetable_trip t
        on t.version = o.timetable_version and t.trip_id = o.trip_id
    where o.service_date = getvariable('day')
        and o.mode = getvariable('mode')
),

call as (
    select
        t.*,
        ps.stop_sequence,
        ps.stop_id,
        coalesce(ps.departure_s, ps.arrival_s) as sched_s,
        coalesce(nullif(s.parent_station, ''), s.stop_id) as station_id,
        s.platform_code
    from trip t
    join silver.timetable_pattern_stop ps on ps.pattern_id = t.pattern_id
    join silver.timetable_stop s
        on s.version = t.timetable_version and s.stop_id = ps.stop_id
),

leg as (
    select a.*
    from call a
    where a.station_id = getvariable('from_station_id')
        and a.sched_s between getvariable('from_s') and getvariable('to_s')
        and exists (
            select 1 from call b
            where b.trip_id = a.trip_id
                and b.station_id = getvariable('to_station_id')
                and b.stop_sequence > a.stop_sequence
        )
)

select
    l.sched_s,
    strftime(
        timezone('Australia/Sydney', l.origin + to_seconds(l.sched_s)),
        '%H:%M'
    ) as due,
    l.route_short_name as line,
    l.trip_headsign as towards,
    l.platform_code as platform,
    case l.outcome
        when 'ran' then 'ran'
        when 'partial' then 'ran'
        when 'cancelled' then 'cancelled'
        when 'never_seen' then 'never seen'
        else l.outcome
    end as result,
    case when a.time_known then strftime(
        timezone('Australia/Sydney', a.observed_arrival_utc), '%H:%M'
    ) end as left_at,
    case when a.time_known then a.observed_arrival_utc end as left_utc,
    case when a.time_known then round(a.delay_s / 60.0, 1) end
        as delay_min,
    l.trip_id
from leg l
left join gold.fct_stop_arrival a
    on a.service_date = l.service_date
    and a.trip_id = l.trip_id
    and a.stop_sequence = l.stop_sequence;

select due, line, towards, platform, result, left_at, delay_min
from leg_rows
order by sched_s, line;
