{#- One row per charted match: typed, cleaned, deduplicated (the rule is in the base model). -#}
select
    match_id,
    gender_code                                   as gender,
    to_date("date", 'YYYYMMDD')                   as match_date,
    extract(year from to_date("date", 'YYYYMMDD'))::int as season,
    trim(player_1)                                as player_1,
    trim(player_2)                                as player_2,
    nullif(pl_1_hand, '')                         as player_1_hand,
    nullif(pl_2_hand, '')                         as player_2_hand,
    trim(tournament)                              as tournament,
    nullif(trim(round), '')                       as round,
    surface,
    nullif(best_of, '')::int                      as best_of,
    (final_tb = '1')                              as has_final_tiebreak,
    nullif(trim(charted_by), '')                  as charted_by
from {{ ref('base_tennis__matches_flagged') }}
where reject_reason is null
