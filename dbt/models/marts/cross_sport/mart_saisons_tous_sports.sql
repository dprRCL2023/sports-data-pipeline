{#- Multi-source model: one row per (sport, season) with the same indicators
    whatever the sport. "matchs_par_entite" is the common indicator:
    appearances (each match counts for its 2 entities) divided by distinct entities
    (players or teams): the average number of matches played per entity in the
    season, e.g. 162 for a full MLB season. -#}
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
    (count(*)::numeric / count(distinct entity))::numeric(8, 3)
                                                                     as matchs_par_entite,
    min(match_date)                                                  as premier_match,
    max(match_date)                                                  as dernier_match,
    count(distinct match_date)                                       as nb_jours_avec_match
from entities
group by sport, season
