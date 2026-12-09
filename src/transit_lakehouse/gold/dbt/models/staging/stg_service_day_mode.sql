{{ config(materialized="table") }}
-- The timetable version each mode reads on each service day: the one
-- that carries the most of that mode's realtime trip ids, among the
-- same candidates as stg_service_day (D-047), with its tie-break.
-- stg_service_day picks one version for the whole day by all modes'
-- trips together, and TfNSW renumbers Sydney Metro trip ids in each
-- publish: on 8 Dec 2026 a version that carried 368 more train ids
-- won, though it held only 151 of the 401 metro ids that ran and none
-- of them was scheduled that day, so metro matched no trip (I-42).
-- A mode with no realtime trips that day reads the day's version.
with day as (
    select service_date, day_origin_utc from {{ ref('stg_service_day') }}
),

versions as (
    select version, fetched_at from {{ source('silver', 'timetable_version') }}
),

undated as (
    select distinct
        mode,
        trip_id,
        timezone('{{ var("sydney_tz") }}', fetched_at)::date as d,
        hour(timezone('{{ var("sydney_tz") }}', fetched_at)) < 4 as early
    from {{ source('silver', 'trip_status') }}
    where start_date is null and trip_id is not null
),

rt_trips as (
    select distinct
        mode, {{ gtfs_date('start_date') }} as service_date, trip_id
    from {{ source('silver', 'trip_status') }}
    where start_date is not null and trip_id is not null

    union

    select mode, d as service_date, trip_id from undated

    union

    select mode, (d - interval 1 day)::date, trip_id from undated where early
),

candidates as (
    select w.service_date, w.day_origin_utc, v.version, v.fetched_at
    from day w
    join versions v
        on v.fetched_at < w.day_origin_utc + interval 24 hour
        and v.fetched_at >= coalesce(
            (
                select max(b.fetched_at) from versions b
                where b.fetched_at <= w.day_origin_utc
            ),
            w.day_origin_utc
        )
),

scored as (
    select
        c.service_date,
        r.mode,
        c.day_origin_utc,
        c.version,
        c.fetched_at,
        count(*) as rt_trips_carried
    from candidates c
    join {{ source('silver', 'timetable_trip') }} t
        on t.version = c.version
    join rt_trips r
        on r.service_date = c.service_date and r.trip_id = t.trip_id
    where r.mode is not null
    group by all
)

select service_date, mode, version
from scored
qualify row_number() over (
    partition by service_date, mode
    order by
        rt_trips_carried desc,
        fetched_at <= day_origin_utc desc,
        case when fetched_at <= day_origin_utc then fetched_at end desc,
        fetched_at
) = 1
