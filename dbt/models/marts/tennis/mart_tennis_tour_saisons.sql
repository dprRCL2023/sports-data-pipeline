{#- One row per (tour, circuit, season): volume, surfaces, serve and favourites.
    Walkovers and qualifying rounds are excluded. ace_rate and first_serve_in_rate only use
    matches that have serve statistics (the source has them for most matches since 1991). -#}
with m as (

    select *
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit in ('main', 'challenger') and not is_qualifying_round and not is_walkover

)

select
    tour,
    circuit,
    season,
    count(*)                                                                as matches,
    avg(minutes)::numeric(6, 1)                                             as avg_minutes,
    (sum(w_ace + l_ace) filter (where w_svpt > 0 and l_svpt > 0))::numeric
        / nullif(sum(w_svpt + l_svpt) filter (where w_svpt > 0 and l_svpt > 0), 0)
                                                                            as ace_rate,
    (sum(w_first_in + l_first_in) filter (where w_svpt > 0 and l_svpt > 0))::numeric
        / nullif(sum(w_svpt + l_svpt) filter (where w_svpt > 0 and l_svpt > 0), 0)
                                                                            as first_serve_in_rate,
    (count(*) filter (where surface = 'Hard'))::numeric / count(*)          as share_hard,
    (count(*) filter (where surface = 'Clay'))::numeric / count(*)          as share_clay,
    (count(*) filter (where surface = 'Grass'))::numeric / count(*)         as share_grass,
    (count(*) filter (where surface = 'Carpet'))::numeric / count(*)        as share_carpet,
    avg(winner_age)::numeric(5, 2)                                          as avg_winner_age,
    (count(*) filter (where winner_rank < loser_rank))::numeric
        / nullif(count(*) filter (where winner_rank is not null and loser_rank is not null
                                    and winner_rank <> loser_rank), 0)      as better_ranked_win_rate
from m
group by tour, circuit, season
