{#- One row per innings. runs and wickets are counted from the deliveries at load time. -#}
select
    match_id,
    innings_no::int                       as innings_no,
    team,
    runs::int                             as runs,
    wickets::int                          as wickets,
    legal_balls::int                      as legal_balls,
    (is_super_over = 'True')              as is_super_over,
    nullif(target_runs, '')::int          as target_runs
from {{ source('raw_cricket', 'innings') }}
