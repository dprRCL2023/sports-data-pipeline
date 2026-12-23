{#- Value test of the common indicator: every match has 2 entities, so
    matchs_par_entite * nb_entites must equal 2 * nb_matchs (rounding of numeric(8,3) tolerated).
    Returns the (sport, season) rows where it does not. -#}
select sport, season, nb_matchs, nb_entites, matchs_par_entite
from {{ ref('mart_saisons_tous_sports') }}
where abs(matchs_par_entite * nb_entites - 2 * nb_matchs) > 0.001 * nb_entites
