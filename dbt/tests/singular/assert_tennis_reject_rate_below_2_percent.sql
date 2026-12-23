{#- Fails if more than 2 % of the raw match rows were rejected by staging (10 % on the tiny synthetic data, which has 2 planted defects). -#}
with counts as (
    select
        (select count(*) from {{ ref('stg_tennis__matches_rejected') }}) as rejected,
        (select count(*) from {{ ref('base_tennis__matches_flagged') }}) as total
)
select rejected, total
from counts
where total > 0 and rejected::numeric / total > {{ 0.02 if var('volume_profile', 'real') == 'real' else 0.10 }}
