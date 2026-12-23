{#- One row per (year, format group, gender): scoring, toss and batting-first outcomes.
    Only men's and women's matches with a winner count as "decided". First innings exclude super overs. -#}
with first_innings as (

    select
        i.match_id,
        i.team       as batting_first,
        i.runs       as first_innings_runs,
        i.legal_balls
    from {{ ref('stg_cricket__innings') }} i
    where i.innings_no = 1 and not i.is_super_over

)

select
    m.season,
    m.format_group,
    m.gender,
    count(*)                                                              as matches,
    count(*) filter (where m.winner is not null)                          as decided_matches,
    (avg(f.first_innings_runs * 6.0 / nullif(f.legal_balls, 0)))::numeric(6, 3)
                                                                          as avg_first_innings_runs_per_over,
    avg(f.first_innings_runs)::numeric(7, 2)                              as avg_first_innings_runs,
    ((count(*) filter (where m.winner is not null and m.winner = m.toss_winner))::numeric
        / nullif(count(*) filter (where m.winner is not null and m.toss_winner is not null), 0))::numeric(6, 4)
                                                                          as toss_winner_win_rate,
    ((count(*) filter (where m.winner is not null and m.winner = f.batting_first))::numeric
        / nullif(count(*) filter (where m.winner is not null and f.batting_first is not null), 0))::numeric(6, 4)
                                                                          as bat_first_win_rate
from {{ ref('stg_cricket__matches') }} m
left join first_innings f using (match_id)
where m.season is not null
group by m.season, m.format_group, m.gender
