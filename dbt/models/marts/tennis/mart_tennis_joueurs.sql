{#- One row per player and tour: charted matches and serve profile. -#}
with appearances as (

    select match_id, gender, match_date, season, player_1 as player from {{ ref('stg_tennis__matches') }}
    union all
    select match_id, gender, match_date, season, player_2 as player from {{ ref('stg_tennis__matches') }}

),

serve as (

    select
        a.gender,
        s.player,
        sum(s.serve_points)           as serve_points,
        sum(s.aces)                   as aces,
        sum(s.double_faults)          as double_faults,
        sum(s.first_serves_in)        as first_serves_in,
        sum(s.first_serve_points_won) as first_serve_points_won
    from {{ ref('stg_tennis__match_player_stats') }} s
    join appearances a
      on a.match_id = s.match_id
     and a.player = s.player
    group by 1, 2

),

per_player as (

    select
        gender,
        player,
        count(*)                       as nb_matches,
        count(distinct season)         as nb_seasons,
        min(match_date)                as first_match_date,
        max(match_date)                as last_match_date
    from appearances
    group by 1, 2

)

select
    p.gender,
    p.player,
    p.nb_matches,
    p.nb_seasons,
    p.first_match_date,
    p.last_match_date,
    s.serve_points,
    s.aces,
    s.double_faults,
    case when s.serve_points > 0 then (s.aces::numeric / s.serve_points)::numeric(6, 4) end
        as ace_rate,
    case when s.serve_points > 0 then (s.first_serves_in::numeric / s.serve_points)::numeric(6, 4) end
        as first_serve_in_rate,
    case when s.first_serves_in > 0 then (s.first_serve_points_won::numeric / s.first_serves_in)::numeric(6, 4) end
        as first_serve_win_rate
from per_player p
left join serve s
  on s.gender = p.gender
 and s.player = p.player
