{#- One row per (match, player): totals over all sets.
    The source sometimes contains the same "Total" line twice (a match charted
    twice): keep one line per (match, player). -#}
with totals as (

    select
        *,
        row_number() over (
            partition by match_id, trim(player)
            order by nullif(serve_pts, '')::int desc nulls last, _loaded_at
        ) as rn
    from {{ source('raw_tennis', 'charting_stats_overview') }}
    where "set" = 'Total'

)

select
    match_id,
    trim(player)                    as player,
    nullif(serve_pts, '')::int      as serve_points,
    nullif(aces, '')::int           as aces,
    nullif(dfs, '')::int            as double_faults,
    nullif(first_in, '')::int       as first_serves_in,
    nullif(first_won, '')::int      as first_serve_points_won,
    nullif(second_in, '')::int      as second_serves_in,
    nullif(second_won, '')::int     as second_serve_points_won,
    nullif(return_pts, '')::int     as return_points,
    nullif(return_pts_won, '')::int as return_points_won,
    nullif(winners, '')::int        as winners,
    nullif(unforced, '')::int       as unforced_errors
from totals
where rn = 1
