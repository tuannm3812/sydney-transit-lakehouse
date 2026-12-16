-- Find a station's id by name, for the other queries.
-- set variable station_name = 'Strathfield';
select distinct
    stop_id as station_id,
    stop_name
from silver.timetable_stop
where location_type = 1
    and stop_name ilike '%' || getvariable('station_name') || '%'
order by stop_name;
