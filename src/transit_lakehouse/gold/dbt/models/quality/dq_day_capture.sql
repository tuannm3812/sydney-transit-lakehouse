-- How far trip updates were captured when each service day was last
-- built, for the Phase 2 gate (D-057): a day is complete once capture
-- passes its last trip's end plus the grace. Kept per day, because
-- stg_capture_window holds only the latest build's window (D-060): a
-- rebuild of an older day moved that window back, and every later day
-- read as open again until the next nightly build (7 Dec 2026).
{{ per_day() }}
select * from (
select
    d.service_date,
    c.tu_captured_to
from (
    select distinct service_date from {{ ref('fct_trip_outcome') }}
) as d
cross join (
    select max(covered_to) as tu_captured_to
    from {{ ref('stg_capture_window') }}
    where kind = 'trip_updates'
) as c
) as day_rows
{{ window_rows() }}
