{#-
Analyse 01. Avantage à domicile par sport.
Question : à quel point jouer à domicile augmente-t-il les chances de gagner, et est-ce que cela a changé ?
Méthode : matchs de saison régulière (pas de séries éliminatoires), hors sites neutres, hors nuls.
          home_win_rate = victoires à domicile / matchs décidés. Une ligne par sport et par décennie,
          plus une ligne period = 'toutes' pour la période entière.
Limites : le basket couvre 1946 à 2015, le hockey 2010 à aujourd'hui, le baseball 1871-1965 et 2023-2025 (trou 1966-2022).
Sources : int_matchs_equipes (NFL, baseball, NBA, NHL).
-#}
with games as (

    select
        sport,
        (season / 10) * 10                            as decade,
        (home_score > away_score)                     as home_won
    from {{ ref('int_matchs_equipes') }}
    where phase = 'regular' and not is_neutral and home_score <> away_score

)

select
    sport,
    coalesce(decade::text || 's', 'toutes')           as period,
    count(*)                                          as games,
    count(*) filter (where home_won)                  as home_wins,
    ((count(*) filter (where home_won))::numeric / count(*))::numeric(6, 4) as home_win_rate
from games
group by grouping sets ((sport, decade), (sport))
having count(*) >= 100
