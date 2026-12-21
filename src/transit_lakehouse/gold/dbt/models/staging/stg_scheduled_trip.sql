{{ config(materialized="table") }}
-- Every trip the timetable in effect schedules on each service day,
-- with its route, operator, mode, region and UTC start and end. Each
-- mode reads the version chosen for it (stg_service_day_mode, I-42),
-- or the day's version when it had no realtime trips.
with day_versions as (
    select d.service_date, d.day_origin_utc, d.version_fallback, d.version
    from {{ ref('stg_service_day') }} d
    union
    select d.service_date, d.day_origin_utc, d.version_fallback, m.version
    from {{ ref('stg_service_day') }} d
    join {{ ref('stg_service_day_mode') }} m using (service_date)
),

day as (
    select * from day_versions
),

cal as (
    select
        d.service_date,
        d.version,
        c.service_id
    from day d
    join {{ source('silver', 'timetable_calendar') }} c
        on c.version = d.version
        and d.service_date between {{ gtfs_date('c.start_date') }}
            and {{ gtfs_date('c.end_date') }}
        and case isodow(d.service_date)
            when 1 then c.monday when 2 then c.tuesday
            when 3 then c.wednesday when 4 then c.thursday
            when 5 then c.friday when 6 then c.saturday
            else c.sunday
        end = 1
),

exceptions as (
    select
        d.service_date,
        d.version,
        x.service_id,
        x.exception_type
    from day d
    join {{ source('silver', 'timetable_calendar_date') }} x
        on x.version = d.version
        and {{ gtfs_date('x.date') }} = d.service_date
),

active as (
    select service_date, version, service_id from cal
    where not exists (
        select 1 from exceptions e
        where e.service_date = cal.service_date
            and e.version = cal.version
            and e.service_id = cal.service_id
            and e.exception_type = 2
    )
    union
    select service_date, version, service_id
    from exceptions where exception_type = 1
),

-- Only the patterns the days' versions use. pattern_stop keeps every
-- pattern any version ever used, and TfNSW now publishes a timetable a
-- day, so summing all of it grew with every build and ran out of the
-- build's memory on 19 Dec (I-52).
day_pattern as (
    select distinct pattern_id
    from {{ source('silver', 'timetable_trip') }}
    where version in (select version from day)
),

pattern as (
    select
        ps.pattern_id,
        arg_min(ps.stop_id, ps.stop_sequence) as first_stop_id,
        arg_max(ps.stop_id, ps.stop_sequence) as last_stop_id,
        max(coalesce(ps.arrival_s, ps.departure_s)) as last_arrival_s
    from {{ source('silver', 'timetable_pattern_stop') }} ps
    semi join day_pattern dp on dp.pattern_id = ps.pattern_id
    group by ps.pattern_id
),

-- A platform's station (D-097), for the versions the days read. One row
-- per platform, so the lookup stays small however many timetables a
-- day reads: on a timetable change day a per-trip lookup did not fit
-- the build's 300 MB (I-47, I-49).
stop_station as (
    select stop_id, max(parent_station) as station_id
    from {{ source('silver', 'timetable_stop') }}
    where parent_station <> ''
        and version in (select version from day)
    group by stop_id
),

-- The few platforms whose station differs between the versions read
-- (29 Partlins Lane on 15 Dec): their station is taken per version, so
-- a timetable change day still matches the per-trip lookup exactly.
moved_stop as (
    select version, stop_id, parent_station as station_id
    from {{ source('silver', 'timetable_stop') }}
    where parent_station <> ''
        and version in (select version from day)
        and stop_id in (
            select stop_id
            from {{ source('silver', 'timetable_stop') }}
            where parent_station <> ''
                and version in (select version from day)
            group by stop_id
            having count(distinct parent_station) > 1
        )
),

-- Each pattern's two ends as stations, looked up once per pattern.
pattern_end as (
    select
        p.pattern_id,
        coalesce(f.station_id, p.first_stop_id) as first_station_id,
        coalesce(l.station_id, p.last_stop_id) as last_station_id
    from pattern p
    left join stop_station f on f.stop_id = p.first_stop_id
    left join stop_station l on l.stop_id = p.last_stop_id
),

box as (
    select
        {{ var('sydney_box')['min_lat'] }} as min_lat,
        {{ var('sydney_box')['max_lat'] }} as max_lat,
        {{ var('sydney_box')['min_lon'] }} as min_lon,
        {{ var('sydney_box')['max_lon'] }} as max_lon
),

trips as (
select
    d.service_date,
    d.version,
    d.version_fallback,
    t.trip_id,
    -- the start_date TfNSW's realtime feeds give this trip
    strftime(
        case when t.first_departure_s >= 86400
            then d.service_date + interval 1 day
            else d.service_date end,
        '%Y%m%d'
    ) as start_date,
    t.route_id,
    r.route_short_name,
    r.route_type,
    r.route_desc as network,
    r.agency_id,
    a.agency_name,
    coalesce(n.mode, {{ mode_of_route_type('r.route_type') }}) as mode,
    case
        when n.region in ('sydney', 'regional') then n.region
        when s.stop_lat between box.min_lat and box.max_lat
            and s.stop_lon between box.min_lon and box.max_lon
            then 'sydney'
        else 'regional'
    end as region,
    t.direction_id,
    t.trip_headsign,
    t.pattern_id,
    -- the run's two ends, for the untracked-run rule (D-094)
    p.first_stop_id,
    p.last_stop_id,
    -- the same ends as stations, so a platform change still matches (D-097)
    coalesce(mf.station_id, pe.first_station_id) as first_station_id,
    coalesce(ml.station_id, pe.last_station_id) as last_station_id,
    t.stop_count,
    {{ gtfs_to_utc('d.day_origin_utc', 't.first_departure_s') }} as sched_start_utc,
    {{ gtfs_to_utc('d.day_origin_utc', 'p.last_arrival_s') }} as sched_end_utc,
    d.day_origin_utc
from day d
join active act
    on act.service_date = d.service_date and act.version = d.version
join {{ source('silver', 'timetable_trip') }} t
    on t.version = d.version and t.service_id = act.service_id
left join {{ source('silver', 'timetable_route') }} r
    on r.version = d.version and r.route_id = t.route_id
left join {{ source('silver', 'timetable_agency') }} a
    on a.version = d.version and a.agency_id = r.agency_id
left join {{ ref('network_region') }} n on n.network = r.route_desc
left join pattern p on p.pattern_id = t.pattern_id
left join {{ source('silver', 'timetable_stop') }} s
    on s.version = d.version and s.stop_id = p.first_stop_id
left join pattern_end pe on pe.pattern_id = t.pattern_id
left join moved_stop mf
    on mf.version = d.version and mf.stop_id = p.first_stop_id
left join moved_stop ml
    on ml.version = d.version and ml.stop_id = p.last_stop_id
cross join box
),

mode_version as (
    select service_date, mode, version
    from {{ ref('stg_service_day_mode') }}
)

select t.*
from trips t
join {{ ref('stg_service_day') }} d on d.service_date = t.service_date
left join mode_version m
    on m.service_date = t.service_date and m.mode = t.mode
where t.version = coalesce(m.version, d.version)
