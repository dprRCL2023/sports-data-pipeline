{#- Consistency: the cross-sport mart must account for exactly the matches of each
    sport-level source model. Returns the sports that disagree. -#}
with cross_mart as (
    select sport, sum(nb_matchs) as nb from {{ ref('mart_saisons_tous_sports') }} group by 1
),
expected as (
    select 'tennis' as sport, count(*) as nb
    from {{ ref('stg_tennis__tour_matches') }}
    where circuit in ('main', 'challenger') and not is_qualifying_round and not is_walkover
    union all
    select 'nfl', count(*) from {{ ref('stg_nfl__games') }} where is_played
    union all
    select 'baseball', count(*) from {{ ref('stg_baseball__games') }}
    union all
    select 'basketball', count(*) from {{ ref('stg_basketball__games') }} where league = 'NBA'
    union all
    select 'hockey', count(*) from {{ ref('stg_hockey__games') }} where is_played
    union all
    select 'cricket', count(*)
    from {{ ref('stg_cricket__matches') }}
    where team_1 is not null and team_2 is not null and season is not null
)
select e.sport, e.nb as expected_matches, c.nb as in_cross_mart
from expected e
left join cross_mart c using (sport)
where c.nb is distinct from e.nb
