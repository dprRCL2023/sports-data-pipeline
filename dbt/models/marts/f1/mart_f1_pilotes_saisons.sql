{#- One row per driver and season: results, final championship position and age on 30 June. -#}
with per_race as (

    select
        r.season,
        r.driver_id,
        r.constructor_id,
        r.race_id,
        r.position,
        r.grid,
        r.points,
        r.finished
    from {{ ref('stg_f1__results') }} r

),

agg as (

    select
        season,
        driver_id,
        count(distinct race_id)                    as races,
        count(*) filter (where position = 1)       as wins,
        count(*) filter (where position <= 3)      as podiums,
        count(*) filter (where grid = 1)           as poles,
        sum(points)                                as points,
        (count(*) filter (where finished))::numeric / count(*) as finish_rate,
        mode() within group (order by constructor_id) as main_constructor
    from per_race
    group by season, driver_id

)

select
    a.season,
    a.driver_id,
    d.driver_name,
    d.nationality,
    a.main_constructor,
    a.races,
    a.wins,
    a.podiums,
    a.poles,
    a.points,
    a.finish_rate::numeric(6, 4)                   as finish_rate,
    s.position                                     as final_position,
    case
        when d.date_of_birth is null then null
        else extract(year from age(make_date(a.season, 6, 30), d.date_of_birth))::int
    end                                            as age
from agg a
join {{ ref('stg_f1__drivers') }} d on d.driver_id = a.driver_id
left join {{ ref('stg_f1__driver_standings') }} s
    on s.season = a.season and s.driver_id = a.driver_id
