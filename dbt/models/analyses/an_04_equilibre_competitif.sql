{#-
Analyse 04. Équilibre compétitif (parité entre équipes).
Question : certains sports sont-ils plus inégaux que d'autres ?
Méthode : pour chaque sport et saison (saison régulière), écart type des pourcentages de victoires des équipes
          (un nul compte 0,5). On le compare à l'écart type théorique d'un sport où toutes les équipes auraient
          la même force (racine de 0,25 / nombre de matchs par équipe). balance_ratio = réel / théorique :
          1 = parité parfaite, plus c'est grand plus les écarts de niveau sont marqués.
Limites : équipes avec moins de 15 matchs écartées ; au moins 8 équipes par saison ;
          la dernière saison d'un sport est écartée tant qu'elle est en cours (moins de 95 % des matchs par équipe
          de la saison précédente : à 80 %, une saison NFL entrait dès 15 matchs sur 17) ; à niveau égal entre les équipes, le ratio monte avec le nombre de matchs par
          équipe (17 en NFL, 82 en NBA) : la comparaison entre sports de calendriers très différents est fragile ; le basket utilise les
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

),

per_season as (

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

),

flagged as (

    select *,
           lag(avg_games_per_team) over (partition by sport order by season) as previous_games,
           season = max(season) over (partition by sport)                    as is_last_season
    from per_season

)

-- the latest season of a sport is dropped while it is under way (far fewer games per team than the
-- season before; 95 % because 80 % let an NFL season in after 15 games out of 17): a partial season would pull the ratio towards 1
select sport, season, nb_teams, avg_games_per_team, actual_sd, ideal_sd, balance_ratio
from flagged
where not (is_last_season and avg_games_per_team < 0.95 * previous_games)
