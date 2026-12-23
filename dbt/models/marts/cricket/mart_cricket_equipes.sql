{#- One row per international team, format group and gender: record over all years in the source. -#}
with sides as (

    select format_group, gender, team_1 as team, season, (winner = team_1) as won, (winner is not null) as decided
    from {{ ref('stg_cricket__matches') }} where team_type = 'international'
    union all
    select format_group, gender, team_2, season, (winner = team_2), (winner is not null)
    from {{ ref('stg_cricket__matches') }} where team_type = 'international'

)

select
    team,
    format_group,
    gender,
    count(*)                                                         as matches,
    count(*) filter (where decided)                                  as decided_matches,
    count(*) filter (where won)                                      as wins,
    ((count(*) filter (where won))::numeric / nullif(count(*) filter (where decided), 0))::numeric(6, 4)
                                                                     as win_rate,
    min(season)                                                      as first_season,
    max(season)                                                      as last_season
from sides
group by team, format_group, gender
