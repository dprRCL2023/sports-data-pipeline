{#- Final drivers' standings per season (the API returns the last round of each season). -#}
select
    season::int                  as season,
    "round"::int                 as last_round,
    nullif(position, '')::int    as position,
    points::numeric              as points,
    wins::int                    as wins,
    driver_id,
    constructor_id
from {{ source('raw_f1', 'driver_standings') }}
