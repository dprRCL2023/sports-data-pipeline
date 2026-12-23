{#- One row per NHL game; future games have no score (is_played = false).
    Regular season (R) and playoffs (P). Overtime and shootout are not in this source. -#}
select
    game_id,
    season::int                                         as season,
    game_type,
    (game_type = 'P')                                   as is_playoffs,
    game_date::date                                     as game_date,
    home_team_abbr                                      as home_team,
    away_team_abbr                                      as away_team,
    home_score::int                                     as home_score,
    away_score::int                                     as away_score,
    (home_score is not null and away_score is not null
        and game_state = 'OFF')                         as is_played,
    (home_score::int + away_score::int)                 as total_goals,
    case
        when home_score is null or away_score is null then null
        when home_score::int > away_score::int then 'home'
        when home_score::int < away_score::int then 'away'
        else 'tie'
    end                                                 as winner_side,
    venue
from {{ source('raw_hockey', 'nhl_schedule') }}
