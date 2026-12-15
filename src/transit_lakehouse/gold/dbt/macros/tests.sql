{# A share column must be at least `threshold` on every row. With
   `sample_column`, a row whose share comes from fewer than the var
   `share_min_sample` rows is not judged, as the gate warns on it
   instead (gate.MIN_SAMPLE; D-059, D-080). #}
{% test share_at_least(model, column_name, threshold, sample_column=none) %}
select *
from {{ model }}
where {{ column_name }} is not null
  and {{ column_name }} < {{ threshold }}
  {%- if sample_column %}
  and {{ sample_column }} >= {{ var('share_min_sample') }}
  {%- endif %}
{% endtest %}

{# The listed columns identify a row. With `window_col`, a windowed
   build (service_date_from/to) checks only its own days, widened by
   `days_around` on each side: a per-day model only changes inside the
   window, so a duplicate can only involve its rows, and checking every
   day ever built outgrew the build's 300 MB (I-48). A key without the
   service day (fct_stop_arrival's start_date) can meet a row of the
   next or previous day, so it widens by one. Without a window the
   whole table is checked. #}
{% test unique_combination(model, columns, window_col=none, days_around=0) %}
{%- set lo = var("service_date_from") -%}
{%- set hi = var("service_date_to") -%}
select {{ columns | join(", ") }}, count(*) as n
from {{ model }}
where true
{%- if window_col and lo %}
  and {{ window_col }} >= date '{{ lo }}' - interval {{ days_around }} day
{%- endif %}
{%- if window_col and hi %}
  and {{ window_col }} <= date '{{ hi }}' + interval {{ days_around }} day
{%- endif %}
group by all
having count(*) > 1
{% endtest %}
