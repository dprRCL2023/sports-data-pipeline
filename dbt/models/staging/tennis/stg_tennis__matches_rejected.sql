{#- Audit trail: raw rows refused by the staging rules (not exposed to marts). -#}
select
    match_id,
    _source_file,
    player_1,
    player_2,
    "date" as raw_date,
    surface
from {{ ref('base_tennis__matches_flagged') }}
where not is_valid
