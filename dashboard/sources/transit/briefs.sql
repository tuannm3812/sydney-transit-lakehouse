-- The daily brief (gold/brief.py, D-091): each service day written up
-- from fixed templates by `python -m transit_lakehouse.gold publish`.
-- day is the page's URL part (/brief/2026-12-10); short_label names the
-- day in the archive list.
select
    *,
    strftime(service_date, '%Y-%m-%d') as day,
    strftime(service_date, '%a %-d %b') as short_label
from read_parquet('../data/gold/public/briefs.parquet')
