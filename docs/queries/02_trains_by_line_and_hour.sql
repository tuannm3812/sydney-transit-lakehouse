-- 01's trains summed by line, then by hour of the Sydney clock: how
-- many ran, were cancelled or never appeared in the feed. Run 01 first
-- in the same session (it fills leg_rows).
select
    line,
    count(*) as due,
    count(*) filter (result = 'ran') as ran,
    count(*) filter (result = 'cancelled') as cancelled,
    count(*) filter (result = 'never seen') as never_seen
from leg_rows
group by line
order by due desc, line;

select
    -- 22 = 10 pm, 24 and later = after midnight of the same service day
    (sched_s // 3600)::int as hour,
    count(*) filter (result = 'ran') as ran,
    count(*) filter (result = 'cancelled') as cancelled,
    count(*) filter (result = 'never seen') as never_seen
from leg_rows
group by hour
order by hour;
