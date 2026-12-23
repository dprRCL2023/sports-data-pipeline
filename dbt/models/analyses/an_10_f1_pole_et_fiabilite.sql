{#-
Analyse 10. Formule 1 : la pole et la fiabilité.
Question : la pole position mène-t-elle toujours à la victoire, et les voitures vont-elles plus souvent au bout ?
Méthode : par décennie, sur les Grands Prix du championnat du monde. pole_win_rate = courses gagnées par le pilote
          parti de la case 1 de la grille (grid = 1, la pole position ; la case 2 de la première ligne n'est pas comptée) / courses où une pole est enregistrée. finish_rate = part des
          engagements classés à l'arrivée ou à un tour ou plus (statut Finished, "+n Lap(s)" jusqu'en 2022 ou "Lapped" depuis 2023).
Limites : la grille 1 n'est pas toujours la pole (pénalités de grille) ; les statuts de la source ont
          changé de précision avec le temps.
-#}
with poles as (

    select (season / 10) * 10 as decade,
           count(*)                                      as races_with_pole,
           count(*) filter (where position = 1)         as wins_from_pole
    from {{ ref('stg_f1__results') }}
    where grid = 1
    group by 1

),

fleet as (

    select (season / 10) * 10 as decade,
           count(distinct race_id)                       as races,
           count(*)                                      as entries,
           count(*) filter (where finished)              as finished_entries
    from {{ ref('stg_f1__results') }}
    group by 1

)

select
    f.decade,
    f.races,
    f.entries,
    (f.entries::numeric / f.races)::numeric(6, 2)                         as avg_cars_per_race,
    (f.finished_entries::numeric / f.entries)::numeric(6, 4)              as finish_rate,
    p.races_with_pole,
    (p.wins_from_pole::numeric / nullif(p.races_with_pole, 0))::numeric(6, 4) as pole_win_rate
from fleet f
left join poles p using (decade)
