{#-
Analyse 07. Le favori gagne-t-il ?
Question : quelle est la prévisibilité des résultats selon le sport ?
Méthode : trois mesures du favori, chacune avec sa propre définition, par décennie et pour toute la période :
  tennis_atp, tennis_wta  le joueur le mieux classé (classement au moment du match) ; circuit principal,
                          matchs sans forfait ni qualifications, les deux classés et différents
  nfl_spread              l'équipe favorite selon la ligne de handicap de la source (nul et ligne 0 écartés)
  nba_elo                 l'équipe que la prévision Elo de FiveThirtyEight donne favorite (prévision différente de 50 %)
favorite_win_rate = victoires du favori / matchs concernés.
Limites : les définitions de favori diffèrent (classement, marché, modèle), donc la comparaison entre sports
          donne un ordre de grandeur, pas une mesure exacte.
-#}
with tennis as (

    select
        'tennis_' || tour                                  as sport,
        (season / 10) * 10                                 as decade,
        (winner_rank < loser_rank)                         as favorite_won
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit = 'main' and not is_qualifying_round and not is_walkover
      and winner_rank is not null and loser_rank is not null and winner_rank <> loser_rank

),

nfl as (

    select
        'nfl_spread'                                       as sport,
        (season / 10) * 10                                 as decade,
        ((spread_line > 0 and winner_side = 'home') or (spread_line < 0 and winner_side = 'away')) as favorite_won
    from {{ ref('stg_nfl__games') }}
    where is_played and spread_line is not null and spread_line <> 0 and winner_side <> 'tie'

),

nba as (

    select
        'nba_elo'                                          as sport,
        (season / 10) * 10                                 as decade,
        ((home_win_forecast > 0.5 and winner_side = 'home') or (home_win_forecast < 0.5 and winner_side = 'away')) as favorite_won
    from {{ ref('stg_basketball__games') }}
    where league = 'NBA' and home_win_forecast is not null and home_win_forecast <> 0.5

),

unioned as (

    select * from tennis
    union all select * from nfl
    union all select * from nba

)

select
    sport,
    coalesce(decade::text || 's', 'toutes')                as period,
    count(*)                                               as matches,
    ((count(*) filter (where favorite_won))::numeric / count(*))::numeric(6, 4) as favorite_win_rate
from unioned
group by grouping sets ((sport, decade), (sport))
having count(*) >= 200
