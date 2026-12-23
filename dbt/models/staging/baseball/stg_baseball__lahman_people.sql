select
    playerid                                     as player_id,
    trim(coalesce(namefirst, '') || ' ' || coalesce(namelast, '')) as player_name,
    nullif(birthyear, '')::int                   as birth_year,
    birthcountry                                 as birth_country,
    nullif(debut, '')::date                      as debut_date,
    nullif(finalgame, '')::date                  as final_game_date
from {{ source('raw_baseball_lahman', 'lahman_people') }}
