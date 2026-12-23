{#- Regular-season record per team and season. Overtime losses are not in the source,
    so only wins and games are reported (win_pct = wins / games). -#}
with sides as (

    select season, home_team as team, (winner_side = 'home') as won,
           home_score as goals_for, away_score as goals_against
    from {{ ref('stg_hockey__games') }}
    where is_played and not is_playoffs
    union all
    select season, away_team, (winner_side = 'away'), away_score, home_score
    from {{ ref('stg_hockey__games') }}
    where is_played and not is_playoffs

)

select
    season,
    team,
    count(*)                                          as games_played,
    count(*) filter (where won)                       as wins,
    (count(*) filter (where won))::numeric / count(*) as win_pct,
    avg(goals_for)::numeric(5, 2)                     as avg_goals_for,
    avg(goals_against)::numeric(5, 2)                 as avg_goals_against
from sides
group by season, team
