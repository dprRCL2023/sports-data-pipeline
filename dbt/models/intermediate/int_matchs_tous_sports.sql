{#- Common grain "one match" for every sport: the bridge between three
    differently shaped sources (tennis players, NFL teams, MLB teams).
    entity_key is prefixed by the sport so that entities never collide. -#}
select
    'tennis'                                  as sport,
    season,
    match_id                                  as match_key,
    match_date,
    'tennis:' || player_1                     as entity_a,
    'tennis:' || player_2                     as entity_b
from {{ ref('stg_tennis__matches') }}

union all

select
    'nfl'                                     as sport,
    season,
    game_id                                   as match_key,
    game_date                                 as match_date,
    'nfl:' || away_team                       as entity_a,
    'nfl:' || home_team                       as entity_b
from {{ ref('stg_nfl__games') }}
where is_played

union all

select
    'baseball'                                as sport,
    season,
    game_id                                   as match_key,
    game_date                                 as match_date,
    'baseball:' || visitor_team               as entity_a,
    'baseball:' || home_team                  as entity_b
from {{ ref('stg_baseball__games') }}
