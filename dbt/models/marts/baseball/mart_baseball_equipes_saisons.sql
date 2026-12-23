{#- Record per team and season (home and visitor games combined). win_pct counts a tie
    as half a win, like the NFL mart. -#}
with team_games as (

    select season, home_team as team, home_score as runs_for, visitor_score as runs_against,
           case winner_side when 'home' then 'W' when 'visitor' then 'L' else 'T' end as outcome
    from {{ ref('stg_baseball__games') }}
    union all
    select season, visitor_team, visitor_score, home_score,
           case winner_side when 'visitor' then 'W' when 'home' then 'L' else 'T' end
    from {{ ref('stg_baseball__games') }}

)

select
    season,
    team,
    count(*)                                  as games_played,
    count(*) filter (where outcome = 'W')     as wins,
    count(*) filter (where outcome = 'L')     as losses,
    count(*) filter (where outcome = 'T')     as ties,
    ((count(*) filter (where outcome = 'W')) + 0.5 * (count(*) filter (where outcome = 'T')))::numeric
        / count(*)                        as win_pct,
    sum(runs_for)                             as runs_for,
    sum(runs_against)                         as runs_against,
    sum(runs_for) - sum(runs_against)         as run_differential
from team_games
group by 1, 2
