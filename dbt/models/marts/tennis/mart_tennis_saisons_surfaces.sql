{#- Charted matches per season, tour and surface, with the share of the season. -#}
with matches as (

    select * from {{ ref('stg_tennis__matches') }}

),

players as (

    select season, gender, surface, player_1 as player from matches
    union
    select season, gender, surface, player_2 as player from matches

),

player_counts as (

    select season, gender, surface, count(*) as nb_players
    from players
    group by 1, 2, 3

),

match_counts as (

    select
        season,
        gender,
        surface,
        count(*)                                   as nb_matches,
        avg((best_of = 5)::int)::numeric(5, 4)     as share_best_of_five
    from matches
    group by 1, 2, 3

)

select
    m.season,
    m.gender,
    m.surface,
    m.nb_matches,
    p.nb_players,
    m.share_best_of_five,
    (m.nb_matches::numeric / sum(m.nb_matches) over (partition by m.season, m.gender))::numeric(5, 4)
        as share_of_season
from match_counts m
join player_counts p
  on p.season = m.season
 and p.gender = m.gender
 and p.surface is not distinct from m.surface
