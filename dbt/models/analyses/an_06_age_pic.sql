{#-
Analyse 06. Âge de pic de performance.
Question : à quel âge un joueur est-il à son meilleur niveau, selon le sport ?
Méthode : pour chaque population, on mesure une performance par saison (voir ci-dessous), on la divise par la
          moyenne de carrière du même joueur (relative_level = 1 signifie "au niveau de sa propre moyenne"),
          puis on fait la moyenne par âge. Cela évite le biais "les meilleurs durent plus longtemps" : on compare
          chaque joueur à lui-même. On ne garde que les joueurs ayant assez de saisons et les âges observés au
          moins min_obs fois.
Populations et mesures :
  baseball      OPS (Lahman), au moins 100 présences au bâton, joueurs de 8 saisons ou plus
  tennis_atp    taux de victoire (circuit principal), au moins 20 matchs, 8 saisons ou plus (âge moyen arrondi)
  tennis_wta    idem, circuit principal WTA
  f1            taux de podiums, au moins 8 courses, 5 saisons ou plus
  nfl_qb        points fantasy PPR par match, quarterbacks, au moins 8 matchs et 100 passes, 6 saisons ou plus
  nfl_rb        idem, running backs, au moins 8 matchs et 80 courses, 6 saisons ou plus
          Les saisons à métrique nulle (0 podium en F1, 0 victoire au tennis) sont INCLUSES : les écarter biaiserait
          l'âge de pic (surtout en F1, où les podiums sont rares). Sont écartés : le baseball avec un OPS nul,
          la NFL avec zéro point fantasy, et les joueurs dont toute la carrière retenue est à zéro.
Limites : l'âge du baseball est une année de saison moins l'année de naissance (précision +/- 1 an) ;
          les âges aux extrémités ont peu d'observations et sont écartés par min_obs.
-#}
with tennis_sides as (

    select tour, winner_id as player_id, season, winner_age as age, 1 as won
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit = 'main' and not is_qualifying_round and not is_walkover and winner_age is not null
    union all
    select tour, loser_id, season, loser_age, 0
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit = 'main' and not is_qualifying_round and not is_walkover and loser_age is not null

),

tennis_seasons as (

    select
        'tennis_' || tour                       as population,
        player_id,
        season,
        round(avg(age))::int                    as age,
        avg(won::numeric)                       as metric,
        150                                     as min_obs
    from tennis_sides
    group by tour, player_id, season
    having count(*) >= 20

),

baseball_seasons as (

    select 'baseball' as population, player_id, season, age, ops as metric, 300 as min_obs
    from {{ ref('mart_baseball_joueurs_saisons') }}
    where ops > 0

),

f1_seasons as (

    select 'f1' as population, driver_id as player_id, season, age,
           podiums::numeric / races as metric, 25 as min_obs
    from {{ ref('mart_f1_pilotes_saisons') }}
    where races >= 8 and age is not null

),

nfl_seasons as (

    select
        'nfl_' || lower(position) as population,
        player_id,
        season,
        age,
        fantasy_points_ppr / games as metric,
        40 as min_obs
    from {{ ref('stg_nfl__player_seasons') }}
    where age is not null and games >= 8 and fantasy_points_ppr > 0
      and ((position = 'QB' and pass_attempts >= 100) or (position = 'RB' and carries >= 80))

),

all_seasons as (

    select * from tennis_seasons
    union all select * from baseball_seasons
    union all select * from f1_seasons
    union all select * from nfl_seasons

),

min_seasons as (

    select * from (values
        ('baseball', 8), ('tennis_atp', 8), ('tennis_wta', 8), ('f1', 5), ('nfl_qb', 6), ('nfl_rb', 6)
    ) as v(population, needed)

),

relative as (

    select
        a.population,
        a.age,
        a.min_obs,
        a.metric / nullif(avg(a.metric) over (partition by a.population, a.player_id), 0) as relative_level,
        count(*) over (partition by a.population, a.player_id)                 as player_seasons
    from all_seasons a
    where a.age between 17 and 45

)

select
    r.population,
    r.age,
    count(r.relative_level)                           as observations,
    avg(r.relative_level)::numeric(7, 4)              as avg_relative_level,
    max(r.min_obs)                                    as min_obs
from relative r
join min_seasons m on m.population = r.population and r.player_seasons >= m.needed
group by r.population, r.age
having count(r.relative_level) >= max(r.min_obs)
