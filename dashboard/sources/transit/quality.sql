-- Public extract written by `python -m transit_lakehouse.gold publish`.
-- built_on and built_sydney are the build time as text (UTC date, and
-- Sydney time): the browser's DuckDB has no time zone functions, so the
-- pages cannot format run_at themselves. check_label is a plain-English
-- name for each dbt test, from its generated name.
select
    *,
    strftime(timezone('UTC', run_at::timestamptz), '%-d %b %Y') as built_on,
    strftime(timezone('Australia/Sydney', run_at::timestamptz),
        '%a %-d %b %Y, %-I:%M %p') as built_sydney,
    case
        when node like 'share_at_least_dq_trip_match%'
            then 'Realtime trips matching the timetable: at least 95% a day'
        when node like 'share_at_least_%'
            then 'Minimum share met: ' || replace(substr(node, 16), '_', ' ')
        when node like 'not_null_%'
            then 'No missing values: ' || replace(substr(node, 10), '_', ' ')
        when node like 'unique_combination_of_columns_%'
            then 'No duplicate rows: ' || replace(substr(node, 31), '_', ' ')
        when node like 'unique_%'
            then 'No duplicates: ' || replace(substr(node, 8), '_', ' ')
        when node like 'accepted_values_%'
            then 'Only allowed values: ' || replace(substr(node, 17), '_', ' ')
        when node like 'relationships_%'
            then 'Every key has a match: ' || replace(substr(node, 15), '_', ' ')
        else replace(node, '_', ' ')
    end as check_label
from read_parquet('../data/gold/public/quality.parquet')
