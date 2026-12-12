{{ config(materialized="table") }}
-- Stretches in which a trip-update feed answered every poll with no
-- trips at all, right after or right before carrying many (D-092). On
-- 11 Dec 2026 at 07:07:33 UTC both Sydney Metro feeds dropped from 82
-- trips to none in one poll and stayed empty while metro ran; every
-- poll succeeded, so capture held and every metro trip due then read as
-- never seen. Like a frozen feed (ops.quiet_gap, D-085), an empty one
-- shows no trip starting or leaving, so fct_trip_outcome does not judge
-- the trips it overlaps.
-- A feed that runs down to empty at night passes through a few trips
-- first, so only a stretch next to at least mass_removal_min_trips
-- counts, and only one of empty_gap_min_minutes or more: the Sydney
-- Trains feed empties for about 90 s at 1 am (D-059). A stretch still
-- empty at the end of the window runs to the last snapshot read.
with snaps as (
    select
        feed,
        mode,
        fetched_at,
        entities,
        sum((entities > 0)::int) over (
            partition by feed order by fetched_at
            rows unbounded preceding
        ) as run
    from {{ source('bronze', 'snapshot') }}
    where kind = 'trip_updates'
        and (decode_error is null or decode_error like 'partial_decode%')
),

marked as (
    select
        *,
        lag(entities) over w as prev_entities,
        lead(entities) over w as next_entities,
        lead(fetched_at) over w as next_at
    from snaps
    window w as (partition by feed order by fetched_at)
),

-- An empty stretch shares its run number with the non-empty snapshot
-- just before it, so its rows are those of the run with no trips.
stretches as (
    select
        feed,
        mode,
        min(fetched_at) as gap_from,
        coalesce(
            max(next_at) filter (next_entities > 0),
            max(fetched_at)
        ) as gap_to,
        max(prev_entities) filter (prev_entities > 0) as before_trips,
        max(next_entities) filter (next_entities > 0) as after_trips
    from marked
    where entities = 0
    group by feed, mode, run
)

select feed, mode, gap_from, gap_to, before_trips, after_trips
from stretches
where epoch(gap_to - gap_from) >= {{ var('empty_gap_min_minutes') }} * 60
    and greatest(coalesce(before_trips, 0), coalesce(after_trips, 0))
        >= {{ var('mass_removal_min_trips') }}
