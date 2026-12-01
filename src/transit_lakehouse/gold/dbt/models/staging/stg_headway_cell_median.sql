{{ config(materialized="table") }}
-- The bunching radar's cell medians (stg_headway_cell). Its own table:
-- in one query with the cell counts it did not fit the build's 300 MB
-- on a real day (I-23). Each median is the middle row(s) of a sort by
-- cell, not median(): DuckDB holds every value of every cell in memory
-- for median() and cannot spill it, and two live days (2.3 million
-- headways) ran out of the 300 MB (I-28, D-071). A window sort spills
-- to disk. Same result as median(): the mean of the two middle values
-- when a cell has an even count.
{% set columns = ["gap_ratio", "scheduled_s", "observed_s"] %}
with
{% for col in columns %}
{{ col }}_ranked as (
    select
        cell,
        {{ col }} as v,
        row_number() over (partition by cell order by {{ col }}) as rn,
        count(*) over (partition by cell) as n
    from {{ ref('stg_headway_cell') }}
    where {{ col }} is not null
),

{{ col }}_median as (
    select cell, avg(v) as m
    from {{ col }}_ranked
    where rn in ((n + 1) // 2, (n + 2) // 2)
    group by cell
){{ "," if not loop.last }}
{% endfor %}

select
    c.cell,
    round(g.m, 3)::float as median_gap_ratio,
    round(s.m) as median_scheduled_s,
    round(o.m) as median_observed_s
from (select distinct cell from {{ ref('stg_headway_cell') }}) c
left join gap_ratio_median g using (cell)
left join scheduled_s_median s using (cell)
left join observed_s_median o using (cell)
