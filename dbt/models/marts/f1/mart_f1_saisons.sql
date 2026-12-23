{#- One row per Formula 1 season: size of the championship, reliability, pole conversion, champion. -#}
with races as (

    select season, count(*) as nb_races from {{ ref('stg_f1__races') }} group by season

),

results as (

    select
        season,
        count(distinct driver_id)                                   as nb_drivers,
        count(distinct constructor_id)                              as nb_constructors,
        (count(*) filter (where finished))::numeric / count(*)      as finish_rate
    from {{ ref('stg_f1__results') }}
    group by season

),

pole_wins as (

    -- Races where the pole sitter (grid 1) exists, and how many of them he won.
    select
        season,
        count(*)                                                    as races_with_pole,
        count(*) filter (where position = 1)                        as wins_from_pole
    from {{ ref('stg_f1__results') }}
    where grid = 1
    group by season

),

champions as (

    select s.season, d.driver_name as champion, s.points as champion_points, s.wins as champion_wins
    from {{ ref('stg_f1__driver_standings') }} s
    join {{ ref('stg_f1__drivers') }} d using (driver_id)
    where s.position = 1

)

select
    ra.season,
    ra.nb_races,
    re.nb_drivers,
    re.nb_constructors,
    re.finish_rate::numeric(6, 4)                                   as finish_rate,
    (pw.wins_from_pole::numeric / nullif(pw.races_with_pole, 0))::numeric(6, 4) as pole_win_rate,
    c.champion,
    c.champion_points,
    c.champion_wins
from races ra
join results re using (season)
left join pole_wins pw using (season)
left join champions c using (season)
