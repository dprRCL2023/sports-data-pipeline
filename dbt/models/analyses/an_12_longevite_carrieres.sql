{#-
Analyse 12. Longévité des carrières.
Question : combien de saisons dure une carrière selon le sport ?
Méthode : durée = dernière saison - première saison + 1, pour les joueurs dont la carrière est considérée terminée
          (dernière saison au moins 3 ans avant la dernière saison chargée du sport). Populations :
  baseball    joueurs Lahman avec au moins 1 présence au bâton (début et dernier match)
  tennis_atp, tennis_wta  joueurs du circuit principal avec au moins 20 matchs
  f1          pilotes avec au moins 1 course
  nfl         joueurs avec au moins 1 saison dans les statistiques (1999 et après), premiers matchs depuis 1999
Limites : la NFL n'a des statistiques qu'à partir de 1999, donc les carrières commencées avant sont tronquées
          (le calcul ne garde que celles qui ont débuté en 1999 ou après) ; les joueurs encore actifs sont exclus.
-#}
with spans as (

    select 'baseball' as sport, player_id,
           min(season) as first_season, max(season) as last_season
    from {{ ref('stg_baseball__lahman_batting') }}
    where at_bats > 0
    group by player_id

    union all
    select 'tennis_' || tour, player_id, min(first_season), max(last_season)
    from {{ ref('mart_tennis_tour_joueurs') }}
    where matches >= 20
    group by tour, player_id

    union all
    select 'f1', driver_id, min(season), max(season)
    from {{ ref('mart_f1_pilotes_saisons') }}
    group by driver_id

    union all
    select 'nfl', player_id, min(season), max(season)
    from {{ ref('stg_nfl__player_seasons') }}
    group by player_id
    having min(season) > 1999

),

horizon as (

    select sport, max(last_season) - 3 as retired_before
    from spans
    group by sport

)

select
    s.sport,
    count(*)                                                      as players,
    (percentile_cont(0.5) within group (order by s.last_season - s.first_season + 1))::numeric(5, 1) as median_seasons,
    avg(s.last_season - s.first_season + 1)::numeric(5, 1)        as mean_seasons,
    (percentile_cont(0.9) within group (order by s.last_season - s.first_season + 1))::numeric(5, 1) as p90_seasons
from spans s
join horizon h using (sport)
where s.last_season <= h.retired_before
group by s.sport
