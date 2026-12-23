{#-
Analyse 02. Évolution du scoring.
Question : les rencontres sont-elles devenues plus ou moins prolifiques au fil des saisons ?
Méthode : score total moyen par match et par saison (saison régulière). scoring_index = moyenne de la
          saison / moyenne de toute la période du sport x 100, ce qui rend les sports comparables
          (100 = niveau moyen du sport). Le cricket T20 (hommes) utilise les points de la première manche.
Limites : saisons de moins de 50 matchs écartées (saison en cours, jeux incomplets).
-#}
with team_sports as (

    select
        sport,
        season,
        count(*)                                  as games,
        avg(home_score + away_score)              as avg_total_score
    from {{ ref('int_matchs_equipes') }}
    where phase = 'regular'
    group by sport, season
    having count(*) >= 50

),

cricket as (

    select
        'cricket_t20'                             as sport,
        season,
        matches                                   as games,
        avg_first_innings_runs                    as avg_total_score
    from {{ ref('mart_cricket_saisons') }}
    where format_group = 't20' and gender = 'male' and matches >= 20 and avg_first_innings_runs is not null

),

unioned as (

    select * from team_sports
    union all
    select * from cricket

)

select
    sport,
    season,
    games,
    avg_total_score::numeric(8, 3)                                         as avg_total_score,
    (100 * avg_total_score / avg(avg_total_score) over (partition by sport))::numeric(7, 2) as scoring_index
from unioned
