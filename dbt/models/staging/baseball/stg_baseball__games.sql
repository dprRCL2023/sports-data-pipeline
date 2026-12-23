{#- One row per game. Retrosheet has no game id: build one from date, home team and game number. -#}
select
    game_date || '_' || home_team || '_' || game_number as game_id,
    to_date(game_date, 'YYYYMMDD')                      as game_date,
    extract(year from to_date(game_date, 'YYYYMMDD'))::int as season,
    game_number::int                                    as game_number,
    day_of_week,
    visitor_team,
    visitor_league,
    home_team,
    home_league,
    visitor_score::int                                  as visitor_score,
    home_score::int                                     as home_score,
    (visitor_score::int + home_score::int)              as total_runs,
    case
        when home_score::int > visitor_score::int then 'home'
        when home_score::int < visitor_score::int then 'visitor'
        else 'tie'
    end                                                 as winner_side,
    length_outs::int                                    as length_outs,
    day_night,
    park_id,
    nullif(attendance, '')::int                         as attendance,
    nullif(duration_minutes, '')::int                   as duration_minutes
from {{ source('raw_baseball', 'gamelogs') }}
