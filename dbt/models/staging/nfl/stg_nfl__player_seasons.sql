{#- One row per player and regular season, with the age on 1 September of that season.
    Metrics are kept to a small, cross-position set; everything else stays in the raw table. -#}
with stats as (

    select
        player_id,
        player_display_name                                as player_name,
        position,
        position_group,
        recent_team                                        as team,
        season::int                                        as season,
        games::int                                         as games,
        nullif(attempts, '')::int                          as pass_attempts,
        nullif(passing_yards, '')::numeric                 as passing_yards,
        nullif(passing_tds, '')::int                       as passing_tds,
        nullif(carries, '')::int                           as carries,
        nullif(rushing_yards, '')::numeric                 as rushing_yards,
        nullif(receptions, '')::int                        as receptions,
        nullif(receiving_yards, '')::numeric               as receiving_yards,
        nullif(fantasy_points_ppr, '')::numeric            as fantasy_points_ppr
    from {{ source('raw_nfl', 'player_season_stats') }}
    where season_type = 'REG'

)

select
    s.player_id,
    s.player_name,
    s.position,
    s.position_group,
    s.team,
    s.season,
    s.games,
    s.pass_attempts,
    s.passing_yards,
    s.passing_tds,
    s.carries,
    s.rushing_yards,
    s.receptions,
    s.receiving_yards,
    s.fantasy_points_ppr,
    p.birth_date,
    case
        when p.birth_date is null then null
        else extract(year from age(make_date(s.season, 9, 1), p.birth_date))::int
    end                                                    as age
from stats s
left join {{ ref('stg_nfl__players') }} p on p.player_id = s.player_id
