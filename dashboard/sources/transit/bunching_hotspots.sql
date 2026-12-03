-- Public extract written by `python -m transit_lakehouse.gold publish`,
-- summed over direction and hour to one row per stop, route and day
-- type: that is all the map draws, and the hour grain made the site
-- ship over 100 MB of rows to every browser (27 Nov build).
select
    mode,
    case mode
        when 'bus' then 'Bus'
        when 'train' then 'Trains'
        when 'metro' then 'Metro'
        when 'lightrail' then 'Light rail'
        when 'ferry' then 'Ferries'
        when 'nswtrains' then 'NSW TrainLink'
        when 'coach' then 'Coaches'
        else mode
    end as mode_name,
    region,
    route_id,
    arg_max(route_short_name, last_day) as route_short_name,
    stop_id,
    -- the stop as the newest day had it (a timetable change can rename
    -- or move it within the window)
    arg_max(stop_name, last_day) as stop_name,
    arg_max(stop_lat, last_day) as stop_lat,
    arg_max(stop_lon, last_day) as stop_lon,
    day_type,
    sum(headways) as headways,
    sum(bunched) as bunched,
    sum(overtaken) as overtaken
from read_parquet('../data/gold/public/bunching_hotspots.parquet')
group by mode, region, route_id, stop_id, day_type
