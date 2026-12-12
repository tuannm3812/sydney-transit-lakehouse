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

{# The listed columns identify a row. #}
{% test unique_combination(model, columns) %}
select {{ columns | join(", ") }}, count(*) as n
from {{ model }}
group by all
having count(*) > 1
{% endtest %}
