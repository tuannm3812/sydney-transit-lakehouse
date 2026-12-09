-- Stretches of time each realtime feed was captured, from
-- bronze.snapshot: a new stretch starts after a gap longer than
-- coverage_max_gap_s. Outcomes are judged only inside a stretch, so a
-- missing hour of raw data never reads as missing buses. A snapshot
-- that could not be read or decoded as a whole is not capture: it
-- shows no trips, so a run of them would turn every trip into a ghost.
-- A partial decode keeps its readable entities and still counts.
-- A gap that a short TfNSW outage caused, within the D-037 allowance
-- (ops.upstream_gap, written before each build from the manifest), does
-- not start a new stretch either (D-081): on 6 Dec 2026 a six-minute
-- outage at 02:43 UTC otherwise left every earlier trip uncovered. The
-- gap in bronze may run up to coverage_max_gap_s past the outage at
-- either end, as unchanged polls land no snapshot.
-- A gap in which every poll succeeded but the feed did not change
-- (ops.quiet_gap) was captured and does not start a new stretch either
-- (D-084): on 7 Dec 2026 both ferry feeds were unchanged for 31 minutes
-- late at night, and 100 ferry trips read as uncovered.
with snaps as (
    select
        feed,
        mode,
        kind,
        fetched_at,
        lag(fetched_at) over (partition by feed order by fetched_at) as prev_at
    from {{ source('bronze', 'snapshot') }}
    where kind in ('trip_updates', 'vehicle_positions')
        and (decode_error is null or decode_error like 'partial_decode%')
),

flagged as (
    select
        *,
        case
            when prev_at is null then 1
            when epoch(fetched_at - prev_at) <= {{ var('coverage_max_gap_s') }}
                then 0
            when exists (
                select 1 from (
                    select feed, gap_from, gap_to
                    from {{ source('ops', 'upstream_gap') }}
                    union all
                    select feed, gap_from, gap_to
                    from {{ source('ops', 'quiet_gap') }}
                ) u
                where u.feed = snaps.feed
                    and prev_at >= u.gap_from
                        - to_seconds({{ var('coverage_max_gap_s') }})
                    and prev_at <= u.gap_from + interval 5 second
                    and fetched_at >= u.gap_to - interval 5 second
                    and fetched_at <= u.gap_to
                        + to_seconds({{ var('coverage_max_gap_s') }})
            ) then 0
            else 1
        end as new_stretch
    from snaps
),

numbered as (
    select
        *,
        sum(new_stretch) over (
            partition by feed order by fetched_at
            rows unbounded preceding
        ) as stretch
    from flagged
)

select
    feed,
    mode,
    kind,
    stretch,
    min(fetched_at) as covered_from,
    max(fetched_at) as covered_to,
    count(*) as snapshots
from numbered
group by all
