-- Punctuality page: route_hour pre-summed per route and operator, for
-- each day type and region (see punctuality_hour.sql).
with p as (
    select
        d.day_type,
        r.region,
        r.mode,
        case r.mode
            when 'bus' then 'Bus'
            when 'train' then 'Trains'
            when 'metro' then 'Metro'
            when 'lightrail' then 'Light rail'
            when 'ferry' then 'Ferries'
            when 'nswtrains' then 'NSW TrainLink'
            when 'coach' then 'Coaches'
            else r.mode
        end as mode_name,
        r.route_short_name,
        r.agency_name,
        sum(r.trips_ran) as trips,
        sum(r.on_time_share * r.trips_ran) as on_time_w,
        sum(r.mean_delay_s * r.trips_ran) as delay_w
    from read_parquet('../data/gold/public/route_hour.parquet') r
    join read_parquet('../data/gold/public/service_days.parquet') d
        using (service_date)
    where r.on_time_share is not null
        and r.trips_ran > 0
    group by all
)
select * from p
-- Evidence cannot load an empty source, so an extract with no measured
-- arrivals keeps one placeholder row that no filter matches.
union all
select
    'none', 'none', 'none', 'none', null, null, null::hugeint,
    null::double, null::double
where not exists (select 1 from p)
