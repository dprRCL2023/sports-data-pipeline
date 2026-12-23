{#- One row per NHL season (played games only; the in-progress season is partial). -#}
select
    season,
    count(*)                                                      as games_played,
    count(*) filter (where is_playoffs)                           as playoff_games,
    avg(total_goals)::numeric(6, 3)                               as avg_total_goals,
    ((count(*) filter (where winner_side = 'home'))::numeric / count(*))::numeric(6, 4)
                                                                  as home_win_rate,
    count(distinct home_team)                                     as nb_teams
from {{ ref('stg_hockey__games') }}
where is_played
group by season
