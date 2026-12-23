select
    yearid::int                    as season,
    teamid                         as team_id,
    franchid                       as franchise_id,
    lgid                           as league,
    name                           as team_name,
    w::int                         as wins,
    l::int                         as losses,
    r::int                         as runs_scored,
    ra::int                        as runs_allowed,
    (wswin = 'Y')                  as is_world_series_winner,
    (lgwin = 'Y')                  as is_league_winner
from {{ source('raw_baseball_lahman', 'lahman_teams') }}
