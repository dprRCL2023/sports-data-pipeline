{#-
Analyse 08. Matchs serrés.
Question : quelle part des matchs se joue "à un coup près" selon le sport ?
Méthode : saison régulière, tous les matchs avec un score. Un match est "serré" si l'écart est au plus égal au plus
          petit coup de score significatif du sport : NFL 3 points (un field goal), NBA 3 points (un tir à trois
          points), baseball 1 point (un run), hockey 1 point (un but). Sont aussi donnés l'écart relatif moyen
          (écart / total des points) et la part des nuls.
Limites : le seuil dépend du sport, donc la part de matchs serrés mesure "à un coup de score près", pas une
          égalité de situation entre sports. La source hockey ne couvre que 2010 et après, sans nuls
          (aucun nul n'est à lire comme une ancienne règle) : prolongations et tirs au but y gonflent la part des
          écarts d'un but. Les rares nuls du baseball viennent d'anciennes règles (parties arrêtées).
-#}
with games as (

    select
        sport,
        (season / 10) * 10                                                       as decade,
        abs(home_score - away_score)                                             as margin,
        abs(home_score - away_score)::numeric / nullif(home_score + away_score, 0) as relative_margin,
        case sport when 'nfl' then 3 when 'basketball' then 3 else 1 end         as close_threshold
    from {{ ref('int_matchs_equipes') }}
    where phase = 'regular'

)

select
    sport,
    coalesce(decade::text || 's', 'toutes')                                      as period,
    count(*)                                                                     as games,
    max(close_threshold)                                                         as close_threshold,
    ((count(*) filter (where margin <= close_threshold and margin > 0))::numeric / count(*))::numeric(6, 4)
                                                                                 as close_game_share,
    avg(relative_margin)::numeric(6, 4)                                          as avg_relative_margin,
    ((count(*) filter (where margin = 0))::numeric / count(*))::numeric(6, 4)    as tie_share
from games
group by grouping sets ((sport, decade), (sport))
having count(*) >= 100
