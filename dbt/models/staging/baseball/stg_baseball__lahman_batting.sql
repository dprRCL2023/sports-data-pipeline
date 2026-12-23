{#- One row per player, season and stint (a stint is one spell with one team). Empty strings become null. -#}
select
    playerid                       as player_id,
    yearid::int                    as season,
    stint::int                     as stint,
    teamid                         as team_id,
    lgid                           as league,
    coalesce(nullif(g, '')::int, 0)       as games,
    coalesce(nullif(ab, '')::int, 0)      as at_bats,
    coalesce(nullif(h, '')::int, 0)       as hits,
    coalesce(nullif(c_2b, '')::int, 0)    as doubles,
    coalesce(nullif(c_3b, '')::int, 0)    as triples,
    coalesce(nullif(hr, '')::int, 0)      as home_runs,
    coalesce(nullif(bb, '')::int, 0)      as walks,
    coalesce(nullif(hbp, '')::int, 0)     as hit_by_pitch,
    coalesce(nullif(sf, '')::int, 0)      as sac_flies
from {{ source('raw_baseball_lahman', 'lahman_batting') }}
