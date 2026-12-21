{{ config(materialized="table") }}
-- Every trip the timetable in effect schedules on each service day,
-- with its route, operator, mode, region and UTC start and end. Each
-- mode reads the version chosen for it (stg_service_day_mode, I-42),
-- or the day's version when it had no realtime trips. The trips of
-- every version a day reads are built first, apart
-- (stg_scheduled_trip_version, I-52).
with mode_version as (
    select service_date, mode, version
    from {{ ref('stg_service_day_mode') }}
)

select t.*
from {{ ref('stg_scheduled_trip_version') }} t
join {{ ref('stg_service_day') }} d on d.service_date = t.service_date
left join mode_version m
    on m.service_date = t.service_date and m.mode = t.mode
where t.version = coalesce(m.version, d.version)
