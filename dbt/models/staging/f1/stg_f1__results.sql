{#- One row per car classified in a race (early seasons: a driver can share two cars, see is_shared_drive). position is null when the driver is not classified (position_text R, D, W...).
    finished = classified at the flag or flagged as lapped: "Finished", "+1 Lap" (until 2022) or
    "Lapped" (since 2023, the source changed its wording). -#}
select
    season || '_' || lpad("round", 2, '0')                       as race_id,
    season::int                                                  as season,
    "round"::int                                                 as round_no,
    race_date::date                                              as race_date,
    driver_id,
    constructor_id,
    nullif(grid, '')::int                                        as grid,
    nullif(position, '')::int                                    as position,
    position_text,
    points::numeric                                              as points,
    nullif(laps, '')::int                                        as laps,
    status,
    (status in ('Finished', 'Lapped') or status ~ '^\+[0-9]+ Laps?$') as finished,
    nullif(fastest_lap_rank, '')::int                            as fastest_lap_rank,
    (count(*) over (partition by season, "round", driver_id) > 1) as is_shared_drive
from {{ source('raw_f1', 'results') }}
