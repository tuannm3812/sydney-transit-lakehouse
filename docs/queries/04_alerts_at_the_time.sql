-- TfNSW's own service alerts (silver.alert, the statewide feed polled
-- every minute) active during the window whose text names the station,
-- latest version of each. Run 01 first for nothing: this one stands
-- alone. Times are Sydney time.
--
-- set variable station_name = 'Strathfield';
-- set variable window_start = timestamptz '2026-12-15 22:00:00+11';
-- set variable window_end = timestamptz '2026-12-16 01:30:00+11';
--
-- silver.alert follows the last build's window, and the hourly
-- compaction replaces its files, so on the collector the view can
-- point at files that are gone. Refreshing it (gold views) writes to
-- the gold database, so for a read-only look read the table's files
-- directly instead: replace silver.alert below with
--   read_parquet('data/lakehouse/warehouse/silver/alert/data/**/*.parquet',
--       hive_partitioning = true)
select
    alert_id,
    strftime(timezone('Australia/Sydney', min(fetched_at)), '%d %b %H:%M')
        as first_seen,
    strftime(timezone('Australia/Sydney', max(fetched_at)), '%d %b %H:%M')
        as last_seen,
    arg_max(effect, fetched_at) as effect,
    arg_max(header_text, fetched_at) as header,
    arg_max(description_text, fetched_at) as description
from silver.alert
where event <> 'removed'
    and fetched_at <= getvariable('window_end')
    and (active_end is null or active_end >= getvariable('window_start'))
    and (header_text ilike '%' || getvariable('station_name') || '%'
        or description_text ilike '%' || getvariable('station_name') || '%')
group by alert_id
having max(fetched_at) >= getvariable('window_start')
order by first_seen;
