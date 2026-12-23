{#- One row per player and tour. Birth year only: some birth dates in the source are partial or wrong.
    Birth years before 1880 or after 2015 (dummy dates such as 1834, one typo of 2023) are set to null. -#}
select
    case when _source_file like 'atp\_%' then 'atp' else 'wta' end        as tour,
    player_id,
    trim(coalesce(name_first, '') || ' ' || coalesce(name_last, ''))      as player_name,
    hand,
    case when dob ~ '^[0-9]{8}$' and left(dob, 4)::int between 1880 and 2015
         then left(dob, 4)::int end                                       as birth_year,
    ioc                                                                   as country,
    nullif(height, '')::int                                               as height_cm
from {{ source('raw_tennis_tour', 'tour_players') }}
