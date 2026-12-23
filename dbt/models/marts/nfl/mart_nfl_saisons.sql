{#- One row per season, all game types. -#}
select
    season,
    count(*)                                               as games_scheduled,
    count(*) filter (where is_played)                      as games_played,
    avg(total_points) filter (where is_played)::numeric(6, 2)  as avg_total_points,
    (count(*) filter (where winner_side = 'home'))::numeric
        / nullif(count(*) filter (where is_played), 0)     as home_win_rate,
    count(*) filter (where went_to_overtime)               as overtime_games,
    count(distinct home_team)                              as nb_teams
from {{ ref('stg_nfl__games') }}
group by season
