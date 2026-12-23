{#- One row per game. The source has two rows per game (one per team); the row flagged
    iscopy = 0 is the home team (or the first team when the venue is neutral). -#}
select
    game_id,
    lg_id                                         as league,
    year_id::int                                  as season,
    to_date(date_game, 'MM/DD/YYYY')              as game_date,
    (is_playoffs = '1')                           as is_playoffs,
    team_id                                       as home_team,
    fran_id                                       as home_franchise,
    opp_id                                        as away_team,
    opp_fran                                      as away_franchise,
    pts::int                                      as home_score,
    opp_pts::int                                  as away_score,
    (pts::int + opp_pts::int)                     as total_points,
    (game_location = 'N')                         as is_neutral,
    case when pts::int > opp_pts::int then 'home' else 'away' end as winner_side,
    forecast::numeric                             as home_win_forecast,
    elo_i::numeric                                as home_elo_before,
    opp_elo_i::numeric                            as away_elo_before
from {{ source('raw_basketball', 'nba_elo_games') }}
where iscopy = '0'
