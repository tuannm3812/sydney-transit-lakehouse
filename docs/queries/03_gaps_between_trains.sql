-- The waits a rider had: for each platform, the gap from one train
-- that ran to the next. The gap is the timetabled one: Sydney Trains
-- reports most trains as 0 minutes late and never early (D-059), so a
-- measured time exists for few of them. reported_gap_min is filled
-- only where both trains had a measured time. Run 01 first.
with ran as (
    select platform, sched_s, due, left_at, left_utc
    from leg_rows
    where result = 'ran'
)
select
    platform,
    lag(due) over w as after_train_due,
    due as next_train_due,
    round((sched_s - lag(sched_s) over w) / 60.0) as timetabled_gap_min,
    round(epoch(left_utc - lag(left_utc) over w) / 60.0) as reported_gap_min
from ran
window w as (partition by platform order by sched_s)
qualify lag(sched_s) over w is not null
order by platform, sched_s;

-- The longest wait across every platform for the same destination: the
-- timetabled gap from one train that ran to the next, whatever the
-- platform.
select
    lag(due) over w as after_train_due,
    due as next_train_due,
    round((sched_s - lag(sched_s) over w) / 60.0) as gap_min
from leg_rows
where result = 'ran'
window w as (order by sched_s)
qualify lag(sched_s) over w is not null
order by gap_min desc
limit 5;
