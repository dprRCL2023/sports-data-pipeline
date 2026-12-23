{#- One row per cricket match. match_type: Test, MDM (multi-day), ODI, ODM (one-day), T20, IT20
    (international T20). format_group simplifies this to test / odi / t20 / other. -#}
select
    match_id,
    nullif(start_date, '')::date                           as start_date,
    extract(year from nullif(start_date, '')::date)::int   as season,
    match_type,
    case
        when match_type in ('Test', 'MDM') then 'test'
        when match_type in ('ODI', 'ODM') then 'odi'
        when match_type in ('T20', 'IT20') then 't20'
        else 'other'
    end                                                    as format_group,
    gender,
    team_type,
    team_1,
    team_2,
    venue,
    city,
    event_name,
    toss_winner,
    toss_decision,
    winner,
    result,
    nullif(margin_runs, '')::int                           as margin_runs,
    nullif(margin_wickets, '')::int                        as margin_wickets,
    method,
    player_of_match,
    nullif(balls_per_over, '')::int                        as balls_per_over,
    nullif(overs, '')::int                                 as overs
from {{ source('raw_cricket', 'matches') }}
