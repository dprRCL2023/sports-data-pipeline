{#- One row per player and season (stints added up) for hitters with at least 100 at-bats.
    age = season minus birth year (the Lahman data has no birth day in every case, so the
    age is exact to within one year). OPS = on-base plus slugging. -#}
with season_totals as (

    select
        player_id,
        season,
        sum(games)                                     as games,
        sum(at_bats)                                   as at_bats,
        sum(hits)                                      as hits,
        sum(doubles)                                   as doubles,
        sum(triples)                                   as triples,
        sum(home_runs)                                 as home_runs,
        sum(walks)                                     as walks,
        sum(hit_by_pitch)                              as hit_by_pitch,
        sum(sac_flies)                                 as sac_flies
    from {{ ref('stg_baseball__lahman_batting') }}
    group by player_id, season

)

select
    t.player_id,
    p.player_name,
    t.season,
    t.season - p.birth_year                            as age,
    t.games,
    t.at_bats,
    t.hits,
    t.home_runs,
    ((t.hits + t.walks + t.hit_by_pitch)::numeric
        / nullif(t.at_bats + t.walks + t.hit_by_pitch + t.sac_flies, 0))::numeric(6, 4)  as obp,
    ((t.hits + t.doubles + 2 * t.triples + 3 * t.home_runs)::numeric
        / nullif(t.at_bats, 0))::numeric(6, 4)         as slg,
    (((t.hits + t.walks + t.hit_by_pitch)::numeric
        / nullif(t.at_bats + t.walks + t.hit_by_pitch + t.sac_flies, 0))
     + ((t.hits + t.doubles + 2 * t.triples + 3 * t.home_runs)::numeric / nullif(t.at_bats, 0)))::numeric(6, 4)
                                                       as ops
from season_totals t
join {{ ref('stg_baseball__lahman_people') }} p using (player_id)
where t.at_bats >= 100 and p.birth_year is not null
