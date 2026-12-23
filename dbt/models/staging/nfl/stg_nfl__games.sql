{#- One row per NFL game; future games have no score (is_played = false). -#}
select
    game_id,
    season::int                          as season,
    game_type,
    week::int                            as week,
    gameday::date                        as game_date,
    away_team,
    home_team,
    away_score::int                      as away_score,
    home_score::int                      as home_score,
    (home_score is not null and away_score is not null) as is_played,
    (home_score::int + away_score::int)  as total_points,
    case
        when home_score is null or away_score is null then null
        when home_score::int > away_score::int then 'home'
        when home_score::int < away_score::int then 'away'
        else 'tie'
    end                                  as winner_side,
    coalesce(nullif(overtime, '')::int, 0) = 1 as went_to_overtime,
    stadium,
    nullif(spread_line, '')::numeric     as spread_line,
    (location = 'Neutral')               as is_neutral
from {{ source('raw_nfl', 'games') }}
