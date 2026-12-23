{#-
Analyse 04. Équilibre compétitif (parité entre équipes).
Question : certains sports sont-ils plus inégaux que d'autres ?
Méthode : pour chaque sport et saison (saison régulière), écart type des pourcentages de victoires des équipes
          (un nul compte 0,5). On le compare à l'écart type théorique d'un sport où toutes les équipes auraient
          la même force (racine de 0,25 / nombre de matchs par équipe). balance_ratio = réel / théorique :
          1 = parité parfaite, plus c'est grand plus les écarts de niveau sont marqués.
Limites : équipes avec moins de 15 matchs écartées ; au moins 8 équipes par saison ; le basket utilise les
          franchises, pas les noms d'équipe.
-#}
with sides as (

    select sport, season, home_team as team,
           case when home_score > away_score then 1.0 when home_score = away_score then 0.5 else 0.0 end as pts
    from {{ ref('int_matchs_equipes') }}
    where phase = 'regular'
    union all
    select sport, season, away_team,
           case when away_score > home_score then 1.0 when home_score = away_score then 0.5 else 0.0 end
    from {{ ref('int_matchs_equipes') }}
    where phase = 'regular'

),

teams as (

    select sport, season, team, count(*) as games, avg(pts) as win_pct
    from sides
    group by sport, season, team
    having count(*) >= 15

)

select
    sport,
    season,
    count(*)                                              as nb_teams,
    avg(games)::numeric(6, 1)                             as avg_games_per_team,
    stddev_pop(win_pct)::numeric(7, 4)                    as actual_sd,
    sqrt(0.25 / avg(games))::numeric(7, 4)                as ideal_sd,
    (stddev_pop(win_pct) / sqrt(0.25 / avg(games)))::numeric(7, 3) as balance_ratio
from teams
group by sport, season
having count(*) >= 8
