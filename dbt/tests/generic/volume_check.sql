{#- Volume test: the model must have at least `min_real` rows when
    var volume_profile = real, and at least `min_synthetic` otherwise. -#}
{% test volume_check(model, min_real, min_synthetic=1) %}
{%- set threshold = min_real if var('volume_profile', 'real') == 'real' else min_synthetic -%}
select count(*) as row_count
from {{ model }}
having count(*) < {{ threshold }}
{% endtest %}
