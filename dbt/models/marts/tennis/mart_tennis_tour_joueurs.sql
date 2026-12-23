{#- One row per tour and player: record over main tour and challenger matches (no qualifying rounds,
    no walkovers), seasons played and best ranking seen in a match. -#}
with sides as (

    select tour, winner_id as player_id, season, true as won, winner_rank as rank
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit in ('main', 'challenger') and not is_qualifying_round and not is_walkover
    union all
    select tour, loser_id, season, false, loser_rank
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit in ('main', 'challenger') and not is_qualifying_round and not is_walkover

)

select
    s.tour,
    s.player_id,
    p.player_name,
    p.country,
    p.birth_year,
    count(*)                                                       as matches,
    count(*) filter (where s.won)                                  as wins,
    ((count(*) filter (where s.won))::numeric / count(*))::numeric(6, 4) as win_rate,
    min(s.season)                                                  as first_season,
    max(s.season)                                                  as last_season,
    count(distinct s.season)                                       as seasons_played,
    min(s.rank)                                                    as best_rank_seen
from sides s
left join {{ ref('stg_tennis__tour_players') }} p
    on p.tour = s.tour and p.player_id = s.player_id
group by s.tour, s.player_id, p.player_name, p.country, p.birth_year
