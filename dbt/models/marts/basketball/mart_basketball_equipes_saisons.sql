{#- Regular-season record per franchise and season (NBA only). -#}
with sides as (

    select season, home_franchise as franchise, (winner_side = 'home') as won,
           home_score as points_for, away_score as points_against
    from {{ ref('stg_basketball__games') }}
    where league = 'NBA' and not is_playoffs
    union all
    select season, away_franchise, (winner_side = 'away'),
           away_score, home_score
    from {{ ref('stg_basketball__games') }}
    where league = 'NBA' and not is_playoffs

)

select
    season,
    franchise,
    count(*)                                          as games_played,
    count(*) filter (where won)                       as wins,
    (count(*) filter (where won))::numeric / count(*) as win_pct,
    avg(points_for)::numeric(6, 2)                    as avg_points_for,
    avg(points_against)::numeric(6, 2)                as avg_points_against
from sides
group by season, franchise
