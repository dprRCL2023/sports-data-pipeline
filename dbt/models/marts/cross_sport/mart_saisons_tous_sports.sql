{#- Multi-source model: one row per (sport, season) with the same indicators
    whatever the sport. "matchs_par_entite" is the common indicator:
    matches divided by distinct entities (players or teams), a rough measure
    of how much each entity plays in the season. -#}
with entities as (

    select sport, season, match_key, match_date, entity_a as entity from {{ ref('int_matchs_tous_sports') }}
    union all
    select sport, season, match_key, match_date, entity_b from {{ ref('int_matchs_tous_sports') }}

)

select
    sport,
    season,
    count(distinct match_key)                                        as nb_matchs,
    count(distinct entity)                                           as nb_entites,
    (count(distinct match_key)::numeric / count(distinct entity))::numeric(8, 3)
                                                                     as matchs_par_entite,
    min(match_date)                                                  as premier_match,
    max(match_date)                                                  as dernier_match,
    count(distinct match_date)                                       as nb_jours_avec_match
from entities
group by sport, season
