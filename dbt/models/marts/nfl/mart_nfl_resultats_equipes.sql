{#- Regular season record per team and season (played games only). -#}
with played as (

    select * from {{ ref('stg_nfl__games') }}
    where is_played and game_type = 'REG'

),

team_games as (

    select season, home_team as team_code, home_score as points_for, away_score as points_against,
           case winner_side when 'home' then 'W' when 'away' then 'L' else 'T' end as outcome
    from played
    union all
    select season, away_team, away_score, home_score,
           case winner_side when 'away' then 'W' when 'home' then 'L' else 'T' end
    from played

)

select
    g.season,
    g.team_code,
    t.team_name,
    t.conference,
    t.division,
    count(*)                                         as games_played,
    count(*) filter (where g.outcome = 'W')          as wins,
    count(*) filter (where g.outcome = 'L')          as losses,
    count(*) filter (where g.outcome = 'T')          as ties,
    ((count(*) filter (where g.outcome = 'W')) + 0.5 * (count(*) filter (where g.outcome = 'T')))::numeric
        / count(*)                                   as win_pct,
    sum(g.points_for)                                as points_for,
    sum(g.points_against)                            as points_against,
    sum(g.points_for) - sum(g.points_against)        as point_differential
from team_games g
left join {{ ref('stg_nfl__teams') }} t using (team_code)
group by 1, 2, 3, 4, 5
