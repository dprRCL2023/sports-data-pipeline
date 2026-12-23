{#- Consistency: the cross-sport mart must account for exactly the matches of each
    sport-level source model. Returns the sports that disagree. -#}
with cross_mart as (
    select sport, sum(nb_matchs) as nb from {{ ref('mart_saisons_tous_sports') }} group by 1
),
expected as (
    select 'tennis'   as sport, count(*) as nb from {{ ref('stg_tennis__matches') }}
    union all
    select 'nfl', count(*) from {{ ref('stg_nfl__games') }} where is_played
    union all
    select 'baseball', count(*) from {{ ref('stg_baseball__games') }}
)
select e.sport, e.nb as expected_matches, c.nb as in_cross_mart
from expected e
left join cross_mart c using (sport)
where c.nb is distinct from e.nb
