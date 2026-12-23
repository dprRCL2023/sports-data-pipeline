{#- One row per NBA season (regular season and playoffs). ABA games are excluded. -#}
select
    season,
    count(*)                                                      as games_played,
    count(*) filter (where is_playoffs)                           as playoff_games,
    avg(total_points)::numeric(7, 2)                              as avg_total_points,
    ((count(*) filter (where winner_side = 'home' and not is_neutral))::numeric
        / nullif(count(*) filter (where not is_neutral), 0))::numeric(6, 4)
                                                                  as home_win_rate,
    count(distinct home_franchise)                                as nb_franchises
from {{ ref('stg_basketball__games') }}
where league = 'NBA'
group by season
