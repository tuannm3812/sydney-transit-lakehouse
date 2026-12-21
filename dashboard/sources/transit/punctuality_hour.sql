-- Punctuality page: route_hour pre-summed by day, region, mode and
-- hour, so the page never ships route-hour rows (Cloudflare Pages
-- caps a file at 25 MiB). Shares are weighted by trips ran, as the
-- extract has no arrival count: divide the *_w sums by trips.
with p as (
    select
        r.service_date,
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
        r.local_hour,
        sum(r.trips_ran) as trips,
        sum(r.on_time_share * r.trips_ran) as on_time_w,
        sum(r.mean_delay_s * r.trips_ran) as delay_w,
        -- trips in route-hours whose mean arrival was over a minute early
        -- or over five minutes late
        coalesce(sum(r.trips_ran) filter (where r.mean_delay_s < -60), 0)
            as early_trips,
        coalesce(sum(r.trips_ran) filter (where r.mean_delay_s > 300), 0)
            as late_trips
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
    null::date, 'none', 'none', 'none', 'none', null::bigint,
    null::hugeint, null::double, null::double, null::hugeint, null::hugeint
where not exists (select 1 from p)
