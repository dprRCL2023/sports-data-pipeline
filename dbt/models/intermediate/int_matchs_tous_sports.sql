{#- Common grain "one match" for every sport with two sides: the bridge between six
    differently shaped sources (tennis players, and teams in NFL, MLB, NBA, NHL, cricket).
    entity_key is prefixed by the sport so that entities never collide.
    Scope: tennis = ATP/WTA main tour and ATP Challenger, no qualifying rounds, no walkovers;
    NBA only (no ABA); cricket = matches with two named teams, all formats.
    Formula 1 has no two-sided match and is analysed separately. -#}
select
    'tennis'                                  as sport,
    season,
    match_id                                  as match_key,
    match_date,
    'tennis:' || tour || ':' || winner_id     as entity_a,
    'tennis:' || tour || ':' || loser_id      as entity_b
from {{ ref('stg_tennis__tour_matches') }}
where circuit in ('main', 'challenger') and not is_qualifying_round and not is_walkover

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

union all

select
    'basketball'                              as sport,
    season,
    game_id                                   as match_key,
    game_date                                 as match_date,
    'basketball:' || away_franchise           as entity_a,
    'basketball:' || home_franchise           as entity_b
from {{ ref('stg_basketball__games') }}
where league = 'NBA'

union all

select
    'hockey'                                  as sport,
    season,
    game_id                                   as match_key,
    game_date                                 as match_date,
    'hockey:' || away_team                    as entity_a,
    'hockey:' || home_team                    as entity_b
from {{ ref('stg_hockey__games') }}
where is_played

union all

select
    'cricket'                                 as sport,
    season,
    match_id                                  as match_key,
    start_date                                as match_date,
    'cricket:' || team_1                      as entity_a,
    'cricket:' || team_2                      as entity_b
from {{ ref('stg_cricket__matches') }}
where team_1 is not null and team_2 is not null and season is not null
