select
    team_abbr     as team_code,
    team_name,
    team_nick,
    team_conf     as conference,
    team_division as division
from {{ source('raw_nfl', 'teams') }}
