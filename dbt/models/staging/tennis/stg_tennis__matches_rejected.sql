{#- Audit trail: raw rows refused by the staging rules (not exposed to marts).
    reject_reason: 'malformed' (fails a validity rule) or 'duplicate' (valid, but the
    match_id was already kept from another row). -#}
select
    match_id,
    _source_file,
    reject_reason,
    player_1,
    player_2,
    "date" as raw_date,
    surface
from {{ ref('base_tennis__matches_flagged') }}
where reject_reason is not null
