{#- One row per season: scoring, attendance and pace of play. -#}
select
    season,
    count(*)                                              as games_played,
    avg(total_runs)::numeric(6, 3)                        as avg_runs_per_game,
    ((count(*) filter (where winner_side = 'home'))::numeric / count(*))::numeric(6, 4)
                                                          as home_win_rate,
    avg(attendance)::numeric(10, 0)                       as avg_attendance,
    avg(duration_minutes)::numeric(6, 1)                  as avg_duration_minutes,
    (count(*) filter (where day_night = 'N'))::numeric / count(*) as night_game_share
from {{ ref('stg_baseball__games') }}
group by season
