{#- Common grain "one played game between two teams, one of them at home" for the four team
    sports with a home side: NFL, baseball (MLB), basketball (NBA) and ice hockey (NHL).
    Same columns whatever the sport; phase separates regular season from playoffs.
    Neutral-site games are flagged and excluded from home-advantage analyses. -#}
select
    'nfl'                                      as sport,
    season,
    game_id                                    as match_key,
    game_date                                  as match_date,
    case when game_type = 'REG' then 'regular' else 'playoff' end as phase,
    home_team,
    away_team,
    home_score,
    away_score,
    coalesce(is_neutral, false)                as is_neutral
from {{ ref('stg_nfl__games') }}
where is_played

union all

select
    'baseball',
    season,
    game_id,
    game_date,
    'regular',
    home_team,
    visitor_team,
    home_score,
    visitor_score,
    false
from {{ ref('stg_baseball__games') }}

union all

select
    'basketball',
    season,
    game_id,
    game_date,
    case when is_playoffs then 'playoff' else 'regular' end,
    home_franchise,
    away_franchise,
    home_score,
    away_score,
    is_neutral
from {{ ref('stg_basketball__games') }}
where league = 'NBA'

union all

select
    'hockey',
    season,
    game_id,
    game_date,
    case when is_playoffs then 'playoff' else 'regular' end,
    home_team,
    away_team,
    home_score,
    away_score,
    false
from {{ ref('stg_hockey__games') }}
where is_played
