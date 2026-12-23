{#- One row per player (GSIS id). Birth dates are missing for some old players. -#}
select
    gsis_id                                  as player_id,
    display_name                             as player_name,
    nullif(birth_date, '')::date             as birth_date,
    position,
    position_group,
    nullif(rookie_season, '')::int           as rookie_season,
    nullif(last_season, '')::int             as last_season
from {{ source('raw_nfl', 'players') }}
where gsis_id is not null
