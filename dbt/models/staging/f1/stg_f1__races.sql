{#- One row per Grand Prix. race_id = season_round (zero padded) so that it sorts correctly. -#}
select
    season || '_' || lpad("round", 2, '0')     as race_id,
    season::int                                as season,
    "round"::int                               as round_no,
    race_name,
    circuit_id,
    locality,
    country,
    race_date::date                            as race_date
from {{ source('raw_f1', 'races') }}
