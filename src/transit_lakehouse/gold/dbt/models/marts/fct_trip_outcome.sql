-- One row per scheduled trip x service day for every mode whose trip
-- updates were captured that day: ran, partial, cancelled, never_seen
-- (the "ghost" candidate) or not_judged, with a confidence level.
-- REMOVED rows (D-036) only set left_feed_at: a trip that left the
-- feed with more than ran_max_stops_left stops to go is partial.
-- Stops to go is the smaller of the fewest stops a trip update listed
-- and the stops whose latest predicted time was still ahead when the
-- trip left the feed (or, if it never left, when a stop of it last
-- changed). Bus feeds drop each stop once passed, so the first count
-- shrinks; the metro, light rail and ferry feeds keep passed stops
-- listed to the end, so only the second one does (D-047).
-- Stop predictions are stored relative to the trip delay (D-028): a
-- late bus whose every stop moves by the same amount writes only a new
-- trip delay. So a stop's latest prediction is shifted by the trip's
-- delay at exit minus the delay its row was written against, as in
-- fct_stop_arrival; without it a late trip's stale times look passed.
-- A trip that left the feed less than partial_min_early_minutes before
-- its scheduled end also ran: on 22 and 23 Nov 2026 most trips that
-- left with stops to go left within minutes of their scheduled end,
-- which is the feed retiring them on schedule, not a trip cut short.
--
-- A trip is judged only when its trip-update feed was captured from
-- outcome_lead_minutes before its scheduled start to
-- outcome_grace_minutes after its scheduled end, so capture gaps and
-- late running are never read as missing buses. That holds for every
-- outcome, ran and cancelled included: judging only the trips that
-- were seen in a gap would inflate the ran share (D-035, D-048). "never_seen" means no
-- trip update and no vehicle position mentioned the trip; it is not
-- proof the bus did not run (docs/7_data_model.md).
--
-- An empty feed is treated the same way: one that dropped from many
-- trips to none and stayed empty for minutes (stg_empty_gap, D-092).
--
-- A trip is not judged either when its trip-update feed was frozen
-- (an ops.quiet_gap, D-084) at any time from outcome_lead_minutes
-- before its start to its scheduled end. The feed answered, so the trip
-- stays tu_covered for the capture checks, but a frozen snapshot shows
-- no trip starting or leaving: on 28 Nov 2026 the bus feeds served the
-- same bytes for 2.8 hours from 01:51 Sydney, and every bus due then
-- read as never seen. A bus due near the end of the freeze may have
-- finished before the feed came back, so a few fresh minutes are not
-- enough either: the feed has to be live over the whole run (D-085).
--
-- A trip is partial ("vanished", D-045) only if it left the feed. One
-- still listed after its scheduled end, with stale stops, was retired
-- late by the feed, not cut short: the Central Coast & Newcastle
-- intercity trains stop updating past Wyee yet stay in the trip
-- updates for hours, while their positions run to Newcastle (D-085).
-- Such a run is ran, with medium confidence.
--
-- Two habits of the feed are not judged either (D-094). The bus
-- trip-update feed stops listing a trip about two hours after its
-- timetabled start: every judged bus trip timetabled for longer left
-- the feed by then (30 Nov to 11 Dec 2026), so one that leaves
-- listing_cap_minutes or more after its start may still be running.
-- Only up to listing_cap_max_minutes, though: one that leaves later
-- was listed past the cap, so its leaving is judged as usual (D-095).
-- And some train runs are never tracked at all, such as the four-stop
-- Bathurst to Lithgow shuttles of the Blue Mountains line: a train trip
-- that was not in the trip updates is judged only when another trip of
-- its route between the same two end stations (platforms folded into
-- their parent station, D-097) was in them that service day. Buses keep the confidence ladder instead (a route with no trip
-- seen gives low confidence): many school runs have one trip a day.
--
-- A mode's feed does not carry every operator of that mode: the
-- light rail feed is the Inner West line only (agency LR, not L2/L3
-- or Parramatta), the ferry feed is Sydney Ferries only, and some bus
-- operators publish no realtime. So a trip can be never_seen only when
-- another trip of its operator and mode appeared in trip updates that
-- service day (operator_covered, D-038); otherwise it is not_judged.
{{ per_day() }}
select * from (
with sched as (
    select * from {{ ref('stg_scheduled_trip') }}
),

captured_modes as (
    select distinct
        mode,
        kind,
        covered_from,
        covered_to
    from {{ ref('stg_capture_window') }}
),

-- Every realtime CTE is keyed on mode as well as trip and start date,
-- as stg_rt_trip_state is, so a trip id two modes share never mixes.
-- A trip left the feed only if a REMOVED row came after its last state.
-- The train feed lists and drops carried-over trips at 01:00 Sydney; with
-- no start_date such a row is dated to the next real run's day, and as
-- that group's left_feed_at it made the run seem gone hours before its
-- start, so rt_match found no run (I-35).
rt_rows as (
    select
        mode,
        trip_id,
        start_date,
        min(fetched_at) as first_seen_at,
        max(fetched_at) filter (trip_status <> 'REMOVED') as last_state_at,
        max(fetched_at) filter (trip_status = 'REMOVED') as last_removed_at,
        min(stop_count) filter (trip_status <> 'REMOVED') as min_stops_left,
        arg_max(trip_status, fetched_at) filter (trip_status <> 'REMOVED')
            as last_status,
        arg_max(current_delay_s, fetched_at)
            filter (trip_status <> 'REMOVED') as exit_delay_s,
        count(*) filter (trip_status <> 'REMOVED') as states
    from {{ ref('stg_rt_trip_state') }}
    group by all
),

rt as (
    select
        * exclude (last_removed_at),
        case
            when last_state_at is null or last_removed_at > last_state_at
                then last_removed_at
        end as left_feed_at
    from rt_rows
),

last_prediction as (
    select * from {{ ref('stg_rt_last_prediction') }}
),

-- Each listed stop's latest predicted time, shifted to the trip delay
-- at exit. A row with a delay but no time (most Sydney Trains rows,
-- D-059) is placed at its timetabled time plus that delay, as
-- fct_stop_arrival does. A stop with neither (a skipped stop, a trip
-- no timetable places) is left out; a trip none of whose stops has a
-- time gets no count at all, not 0, and falls back to the stop counts:
-- before, a delay-only train read as 0 stops ahead, so one that
-- vanished early was judged ran (review 2026-11-29, #1).
stop_eta as (
    select
        p.mode,
        p.trip_id,
        p.start_date,
        case
            when p.raw_predicted_at is not null then p.raw_predicted_at
            when p.row_delay_s is not null
                then {{ gtfs_to_utc(
                    's.day_origin_utc',
                    'coalesce(ps.arrival_s, ps.departure_s)'
                ) }} + to_seconds(p.row_delay_s::bigint)
        end as eta,
        p.row_trip_delay_s,
        p.changed_at
    from last_prediction p
    left join sched s
        on s.mode = p.mode
        and s.trip_id = p.trip_id
        -- by time, not start date: feeds date night runs differently
        and {{ near_schedule(
            'p.changed_at', 'p.changed_at',
            's.sched_start_utc', 's.sched_end_utc'
        ) }}
    left join {{ ref('stg_pattern_stop') }} ps
        on ps.pattern_id = s.pattern_id
        and ps.stop_sequence = p.stop_sequence
),

stops_ahead as (
    select
        rt.mode,
        rt.trip_id,
        rt.start_date,
        case when count(e.eta) > 0 then
            count(*) filter (
                where case
                    when e.row_trip_delay_s is null or rt.exit_delay_s is null
                        then e.eta
                    else e.eta + to_seconds(
                        (rt.exit_delay_s - e.row_trip_delay_s)::bigint
                    )
                end > ref.left_at
            )
        end as stops_ahead
    from rt
    join stop_eta e
        on e.mode = rt.mode
        and e.trip_id = rt.trip_id
        and e.start_date = rt.start_date
    join (
        select
            e.mode,
            e.trip_id,
            e.start_date,
            coalesce(any_value(r.left_feed_at), max(e.changed_at)) as left_at
        from stop_eta e
        join rt r
            on r.mode = e.mode
            and r.trip_id = e.trip_id
            and r.start_date = e.start_date
        group by all
    ) ref
        on ref.mode = rt.mode
        and ref.trip_id = rt.trip_id
        and ref.start_date = rt.start_date
    group by all
),

vp as (
    select
        mode,
        trip_id,
        start_date,
        min(fetched_at) as first_position_at,
        max(fetched_at) as last_position_at,
        count(*) as positions
    from {{ ref('stg_rt_vehicle_position') }}
    where trip_id is not null and not coalesce(quarantined, false)
    group by all
),

-- Quiet gaps of each mode's trip-update feed (D-084), for D-085, and
-- stretches it answered empty after carrying many trips (D-092).
quiet as (
    select distinct c.mode, q.gap_from, q.gap_to
    from {{ source('ops', 'quiet_gap') }} q
    join (
        select distinct feed, mode
        from {{ ref('stg_capture_window') }}
        where kind = 'trip_updates'
    ) c on c.feed = q.feed
    union
    select mode, gap_from, gap_to
    from {{ ref('stg_empty_gap') }}
),

judged as (
    select
        s.*,
        exists (
            select 1 from quiet q
            where q.mode = s.mode
                and q.gap_from < s.sched_end_utc
                and q.gap_to > s.sched_start_utc
                    - to_minutes({{ var('outcome_lead_minutes') }})
        ) as tu_quiet,
        exists (
            select 1 from captured_modes c
            where c.mode = s.mode
                and c.kind = 'trip_updates'
                and c.covered_from <= s.sched_start_utc
                    - to_minutes({{ var('outcome_lead_minutes') }})
                and c.covered_to >= s.sched_end_utc
                    + to_minutes({{ var('outcome_grace_minutes') }})
        ) as tu_covered,
        exists (
            select 1 from captured_modes c
            where c.mode = s.mode
                and c.kind = 'vehicle_positions'
                and c.covered_from <= s.sched_start_utc
                and c.covered_to >= s.sched_end_utc
        ) as vp_covered
    from sched s
    where s.mode in (
        select mode from captured_modes where kind = 'trip_updates'
    )
),

-- The realtime run of each scheduled trip: the one seen nearest its
-- timetabled time, from 6 hours before its start to 3 hours after its
-- end. Joining on start_date instead read every Sydney Metro trip after
-- midnight as never seen, as that feed dates them by the operating day
-- (D-078).
rt_match as (
    select j.service_date, j.mode, j.trip_id, r.start_date as rt_start_date
    from judged j
    join rt r
        on r.mode = j.mode
        and r.trip_id = j.trip_id
        and {{ near_schedule(
            'r.first_seen_at',
            'coalesce(r.left_feed_at, r.last_state_at, r.first_seen_at)',
            'j.sched_start_utc', 'j.sched_end_utc'
        ) }}
    qualify row_number() over (
        partition by j.service_date, j.mode, j.trip_id
        order by abs(epoch(r.first_seen_at - j.sched_start_utc))
    ) = 1
),

vp_match as (
    select j.service_date, j.mode, j.trip_id, v.start_date as vp_start_date
    from judged j
    join vp v
        on v.mode = j.mode
        and v.trip_id = j.trip_id
        and {{ near_schedule(
            'v.first_position_at', 'v.last_position_at',
            'j.sched_start_utc', 'j.sched_end_utc'
        ) }}
    qualify row_number() over (
        partition by j.service_date, j.mode, j.trip_id
        order by abs(epoch(v.first_position_at - j.sched_start_utc))
    ) = 1
),

base as (
    select
        j.*,
        rt.first_seen_at,
        rt.last_state_at,
        rt.left_feed_at,
        least(rt.min_stops_left, sa.stops_ahead) as min_stops_left,
        rt.last_status,
        vp.first_position_at,
        vp.last_position_at,
        coalesce(vp.positions, 0) as positions,
        rt.trip_id is not null as seen_tu,
        vp.trip_id is not null as seen_vp
    from judged j
    left join rt_match rm
        on rm.service_date = j.service_date
        and rm.mode = j.mode
        and rm.trip_id = j.trip_id
    left join rt
        on rt.mode = j.mode
        and rt.trip_id = j.trip_id
        and rt.start_date = rm.rt_start_date
    left join stops_ahead sa
        on sa.mode = j.mode
        and sa.trip_id = j.trip_id
        and sa.start_date = rm.rt_start_date
    left join vp_match vm
        on vm.service_date = j.service_date
        and vm.mode = j.mode
        and vm.trip_id = j.trip_id
    left join vp
        on vp.mode = j.mode
        and vp.trip_id = j.trip_id
        and vp.start_date = vm.vp_start_date
),

operator_seen as (
    select distinct service_date, mode, agency_id
    from base
    where seen_tu
),

route_seen as (
    select
        service_date,
        mode,
        route_id,
        count(*) filter (seen_tu or seen_vp) as seen
    from base
    group by all
),

-- Trips of the same route between the same two end stations that were in
-- the trip updates (D-094, D-097).
run_seen as (
    select
        service_date,
        mode,
        route_id,
        first_station_id,
        last_station_id,
        count(*) filter (seen_tu) as seen
    from base
    group by all
),

outcome as (
    select
        b.*,
        coalesce(rs.seen, 0) - (b.seen_tu or b.seen_vp)::int as route_trips_seen,
        os.mode is not null as operator_covered,
        case
            when not b.tu_covered or b.tu_quiet then 'not_judged'
            when b.last_status = 'CANCELED' then 'cancelled'
            when b.min_stops_left <= {{ var('ran_max_stops_left') }} then 'ran'
            when b.left_feed_at >= b.sched_end_utc
                - to_minutes({{ var('partial_min_early_minutes') }})
                then 'ran'
            -- still listed when capture ended past its end: not vanished
            when b.seen_tu and b.left_feed_at is null then 'ran'
            -- the bus feed's listing cap, not a trip cut short (D-094)
            -- only near the cap: a bus that leaves the feed well after
            -- it did not meet the cap, so it is judged (D-095)
            when b.mode = 'bus'
                and b.left_feed_at >= b.sched_start_utc
                    + to_minutes({{ var('listing_cap_minutes') }})
                and b.left_feed_at < b.sched_start_utc
                    + to_minutes({{ var('listing_cap_max_minutes') }})
                then 'not_judged'
            -- a train run TfNSW does not track at all that day (D-094)
            when b.mode = 'train' and not b.seen_tu
                and coalesce(un.seen, 0) = 0
                then 'not_judged'
            -- Only an operator in the trip-update feed that day can
            -- have a partial trip; a trip seen only in positions of an
            -- uncovered operator is not judged, as never_seen is not.
            when (b.seen_tu or b.seen_vp) and os.mode is not null
                then 'partial'
            when os.mode is not null then 'never_seen'
            else 'not_judged'
        end as outcome
    from base b
    left join route_seen rs
        on rs.service_date = b.service_date
        and rs.mode = b.mode
        and rs.route_id = b.route_id
    left join operator_seen os
        on os.service_date = b.service_date
        and os.mode = b.mode
        and os.agency_id is not distinct from b.agency_id
    left join run_seen un
        on un.service_date = b.service_date
        and un.mode = b.mode
        and un.route_id is not distinct from b.route_id
        and un.first_station_id is not distinct from b.first_station_id
        and un.last_station_id is not distinct from b.last_station_id
)

select
    service_date,
    trip_id,
    start_date,
    mode,
    region,
    route_id,
    route_short_name,
    network,
    agency_id,
    agency_name,
    direction_id,
    trip_headsign,
    stop_count,
    sched_start_utc,
    sched_end_utc,
    outcome,
    case
        when outcome = 'never_seen' and route_trips_seen > 0 and vp_covered
            then 'high'
        when outcome = 'never_seen' and route_trips_seen > 0 then 'medium'
        when outcome = 'never_seen' then 'low'
        when outcome = 'ran' and seen_tu
            and (left_feed_at is not null
                or min_stops_left <= {{ var('ran_max_stops_left') }})
            then 'high'
        when outcome = 'not_judged' then null
        else 'medium'
    end as confidence,
    seen_tu,
    seen_vp,
    tu_covered,
    tu_quiet,
    vp_covered,
    operator_covered,
    first_seen_at,
    last_state_at,
    left_feed_at,
    min_stops_left,
    last_status,
    first_position_at,
    last_position_at,
    positions,
    route_trips_seen,
    version as timetable_version,
    version_fallback
from outcome
) as day_rows
{{ window_rows() }}
