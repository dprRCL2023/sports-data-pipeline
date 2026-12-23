{#-
Analyse 03. Saisonnalité du calendrier.
Question : à quels mois se jouent les matchs de chaque sport ?
Méthode : part des matchs de chaque mois (toutes saisons chargées, tous types de matchs) pour les six sports
          à deux camps, plus les Grands Prix de Formule 1. share = matchs du mois / matchs du sport.
Limites : mélange des époques (le calendrier de la NFL ou du hockey a changé), et le tennis et le cricket
          se jouent presque toute l'année sur des circuits différents.
-#}
with all_matches as (

    select sport, extract(month from match_date)::int as month_no
    from {{ ref('int_matchs_tous_sports') }}
    union all
    select 'f1', extract(month from race_date)::int
    from {{ ref('stg_f1__races') }}

)

select
    sport,
    month_no,
    count(*)                                                                  as matches,
    (count(*)::numeric / sum(count(*)) over (partition by sport))::numeric(7, 5) as share
from all_matches
group by sport, month_no
