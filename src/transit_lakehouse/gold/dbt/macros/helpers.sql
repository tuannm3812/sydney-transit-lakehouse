{# Seconds since the GTFS service-day origin -> UTC timestamp.
   GTFS times count from noon minus 12 h local time, which is local
   midnight except on daylight-saving change days. #}
{% macro gtfs_to_utc(origin, seconds) -%}
    ({{ origin }} + to_seconds(({{ seconds }})::bigint))
{%- endmacro %}

{# The UTC instant a service day's GTFS clock starts. #}
{% macro service_day_origin(service_date) -%}
    ((({{ service_date }})::timestamp + interval 12 hour)
        at time zone '{{ var("sydney_tz") }}') - interval 12 hour
{%- endmacro %}

{% macro gtfs_date(text) -%}
    try_strptime({{ text }}, '%Y%m%d')::date
{%- endmacro %}

{# Fallback mode for a route type the network seed does not cover
   (GTFS and extended route types). #}
{% macro mode_of_route_type(rt) -%}
    case
        when {{ rt }} = 401 or {{ rt }} = 1 then 'metro'
        when {{ rt }} = 2 or {{ rt }} between 100 and 117 then 'train'
        when {{ rt }} = 0 or {{ rt }} between 900 and 906 then 'lightrail'
        when {{ rt }} = 4 or {{ rt }} between 1000 and 1200 then 'ferry'
        when {{ rt }} = 3 or {{ rt }} between 700 and 716 then 'bus'
        when {{ rt }} between 200 and 209 then 'coach'
        else 'other'
    end
{%- endmacro %}

{# The service_date_from/to window as extra where-terms. days_before
   widens it at the start: the timetable of the day before is needed to
   move that day's after-midnight trips back to it (I-21). #}
{% macro in_service_window(col, days_before=0) -%}
    {%- set lo = var("service_date_from") -%}
    {%- set hi = var("service_date_to") -%}
    {%- if lo %} and {{ col }} >= date '{{ lo }}'
        - interval {{ days_before }} day{% endif -%}
    {%- if hi %} and {{ col }} <= date '{{ hi }}'{% endif -%}
{%- endmacro %}

{# A model that holds one row set per service day (D-060). A windowed
   build (service_date_from/to) replaces only the days in its window and
   keeps the rest, so a nightly build reads one day of silver however
   long the history grows (I-23). Without a window it replaces every day
   it produces.
   delete+insert alone deletes only the keys its new rows carry, so a
   day rebuilt to no rows (a correction that removes its last ghost)
   kept its old rows. The pre-hook clears the whole window first, in
   the same transaction (review 2026-11-29, #3). days_before widens it
   as in_service_window does, for a model keyed by poll date. #}
{% macro per_day(key="service_date", days_before=0) -%}
    {%- set hooks = [] -%}
    {%- if var("service_date_from") or var("service_date_to") -%}
        {%- set where = "true " ~ in_service_window(key, days_before) -%}
        {%- do hooks.append(
            "{% if is_incremental() %}delete from {{ this }} where "
            ~ where ~ "{% endif %}"
        ) -%}
    {%- endif -%}
    {{ config(
        materialized="incremental",
        incremental_strategy="delete+insert",
        unique_key=key,
        on_schema_change="sync_all_columns",
        pre_hook=hooks
    ) }}
{%- endmacro %}

{# Closes a per_day model: keeps only the build window's days. #}
{% macro window_rows(sql_col="service_date") -%}
    where true {{ in_service_window(sql_col) }}
{%- endmacro %}

{# A realtime run seen from seen_from to seen_to can be the scheduled
   trip that runs from sched_start to sched_end: seen from 6 hours
   before its start to 3 hours after its end, as stg_rt_run matches
   train runs. A trip id runs every day, and feeds date a night run
   differently (buses by calendar day, metro by operating day), so the
   time, not the start date, tells a run of one night from the next
   night's (D-077, D-078). #}
{% macro near_schedule(seen_from, seen_to, sched_start, sched_end) -%}
    ({{ seen_from }} <= {{ sched_end }} + interval 3 hour
        and {{ seen_to }} >= {{ sched_start }} - interval 6 hour)
{%- endmacro %}

{# fct_stop_arrival rows whose feed scheduled time is judged against
   the timetable (dq_stop_arrival): not left early (D-075), not an
   origin without a real arrival time, and for scheduled_only_agree
   modes a run the feed kept SCHEDULED to the stop (D-080). #}
{% macro agree_judged() -%}
    (method <> 'left_early'
        and not (at_origin and mode in {{ mode_list('untimed_origin_modes') }})
        and (mode not in {{ mode_list('scheduled_only_agree_modes') }}
            or coalesce(scheduled_run, false)))
{%- endmacro %}

{# Great-circle distance in metres. #}
{% macro haversine_m(lat1, lon1, lat2, lon2) -%}
    (2 * 6371000 * asin(sqrt(
        pow(sin(radians({{ lat2 }} - {{ lat1 }}) / 2), 2)
        + cos(radians({{ lat1 }})) * cos(radians({{ lat2 }}))
        * pow(sin(radians({{ lon2 }} - {{ lon1 }}) / 2), 2)
    )))
{%- endmacro %}

{# A SQL list of the modes in a list variable, e.g. ('train'). #}
{% macro mode_list(name) -%}
    ('{{ var(name) | join("', '") }}')
{%- endmacro %}

{# A zero delay from a feed that never reports early running (D-059),
   read from the delay rebuilt from the D-028 encoding, not the stop
   row's own, which a uniform trip-delay shift leaves stale. Not at an
   origin whose time is a stale departure estimate. Used in
   fct_stop_arrival's last select, over its timed CTE. #}
{% macro early_hidden() -%}
    (mode in {{ mode_list('no_early_modes') }}
        and predicted_arrival_utc <= left_feed_at
        and timed.delay_s = 0
        and not (at_origin
            and mode in {{ mode_list('untimed_origin_modes') }}))
{%- endmacro %}

{# A capped stop that left the feed more than left_early_minutes before
   its timetabled time, the feed's last prediction and the feed's own
   scheduled time: not passed, so no arrival time (D-073). The feed's
   own time keeps a wrong timetable join from passing as early (D-076);
   least() skips it when the feed gave none. #}
{% macro left_early() -%}
    (left_feed_at < least(predicted_arrival_utc, sched_arrival_utc,
            feed_sched_arrival_utc)
        - to_minutes({{ var('left_early_minutes') }}))
{%- endmacro %}
