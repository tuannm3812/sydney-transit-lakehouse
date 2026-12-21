-- Punctuality page: bus route-hours with 20 or more gaps, in fifths by
-- their 90th percentile delay, worked out separately for each region
-- and for weekdays, weekends and all days (day_scope '%'), as fifths do
-- not add up across a filter.
with rh as (
    select r.*, d.day_type
    from read_parquet('../data/gold/public/route_hour.parquet') r
    join read_parquet('../data/gold/public/service_days.parquet') d
        using (service_date)
    where r.mode = 'bus'
        and r.headways >= 20
        and r.p90_delay_s is not null
        and r.bunched_share is not null
),
scoped as (
    select *, day_type as day_scope from rh
    union all
    select *, '%' as day_scope from rh
),
x as (
    select
        *,
        ntile(5) over (
            partition by day_scope, region order by p90_delay_s
        ) as fifth
    from scoped
)
select
    day_scope,
    region,
    fifth,
    case fifth
        when 1 then 'Most punctual fifth'
        when 5 then 'Least punctual fifth'
        else 'Fifth ' || fifth::varchar
    end as fifth_label,
    round(min(p90_delay_s) / 60, 1) as p90_from_min,
    round(max(p90_delay_s) / 60, 1) as p90_to_min,
    sum(bunched_share * headways) / sum(headways) as bunched_share,
    sum(headways) as gaps
from x
group by all
-- Evidence cannot load an empty source, so a build with no such
-- route-hours keeps one placeholder row that no filter matches.
union all
select
    'none', 'none', null::bigint, null, null::double, null::double,
    null::double, null::double
where not exists (select 1 from x)
order by day_scope, region, fifth
