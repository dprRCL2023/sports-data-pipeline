{#-
Analyse 11. Cricket : le toss et l'ordre de passage.
Question : gagner le toss aide-t-il, et vaut-il mieux frapper en premier ?
Méthode : matchs avec un vainqueur (ni nul, ni sans résultat), par format (test, odi, t20) et par genre.
          toss_winner_win_rate = matchs gagnés par l'équipe qui a gagné le toss / matchs décidés ;
          bat_first_win_rate = matchs gagnés par l'équipe qui a joué la première manche / matchs décidés.
Limites : les matchs à méthode D/L, à égalité et aux super overs sont gardés tels quels ; le "toss" disparaît de
          certaines ligues. En test, la première manche n'est pas forcément la seule à compter.
-#}
with first_innings as (

    select match_id, team as batting_first
    from {{ ref('stg_cricket__innings') }}
    where innings_no = 1 and not is_super_over

)

select
    m.format_group,
    m.gender,
    count(*)                                                                  as decided_matches,
    ((count(*) filter (where m.winner = m.toss_winner))::numeric
        / nullif(count(*) filter (where m.toss_winner is not null), 0))::numeric(6, 4)
                                                                              as toss_winner_win_rate,
    ((count(*) filter (where m.winner = f.batting_first))::numeric
        / nullif(count(*) filter (where f.batting_first is not null), 0))::numeric(6, 4)
                                                                              as bat_first_win_rate
from {{ ref('stg_cricket__matches') }} m
left join first_innings f using (match_id)
where m.winner is not null and m.format_group <> 'other'
group by m.format_group, m.gender
having count(*) >= 100
