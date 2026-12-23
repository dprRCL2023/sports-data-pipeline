{#- One row per tour-level match (winner and loser side by side, with serve statistics when charted).
    circuit: main (ATP/WTA main tour), challenger (ATP Challenger, level C),
    tour_qualifying (qualifying of ATP tour events, found in the same files).
    season = first 4 characters of the tournament id (the Australian Open of January 1974
    starts in December 1973 in the source dates).
    Cleaning rules, each one found by a data test on the real data:
      * surface: 'clay' (31 rows) is normalised to 'Clay'; blank stays null
      * match_id: tourney_id + match_num is NOT unique in the source (reused numbers in old WTA
        files), so winner and loser ids complete the key
      * ages outside 12 to 60 years are source errors (negative values, 0.0): set to null and counted
        by the singular test assert_tennis_tour_suspect_ages_are_rare -#}
with src as (

    select
        *,
        case when _source_file like 'atp\_%' then 'atp' else 'wta' end                   as tour_code,
        (_source_file like '%qual\_chall%')                                               as from_qual_chall_file
    from {{ source('raw_tennis_tour', 'tour_matches') }}

)

select
    _source_file || '|' || tourney_id || '|' || match_num || '|' || winner_id || '|' || loser_id as match_id,
    tour_code                                                                          as tour,
    case
        when not from_qual_chall_file then 'main'
        when tourney_level = 'C' then 'challenger'
        else 'tour_qualifying'
    end                                                                                as circuit,
    left(tourney_id, 4)::int                                                           as season,
    tourney_id,
    tourney_name,
    nullif(initcap(surface), '')                                                       as surface,
    tourney_level,
    to_date(tourney_date, 'YYYYMMDD')                                                  as match_date,
    round,
    (round like 'Q%')                                                                  as is_qualifying_round,
    nullif(best_of, '')::int                                                           as best_of,
    winner_id,
    winner_name,
    case when nullif(winner_age, '')::numeric between 12 and 60
         then nullif(winner_age, '')::numeric end                                      as winner_age,
    nullif(winner_age, '')::numeric                                                    as winner_age_raw,
    nullif(winner_rank, '')::int                                                       as winner_rank,
    loser_id,
    loser_name,
    case when nullif(loser_age, '')::numeric between 12 and 60
         then nullif(loser_age, '')::numeric end                                       as loser_age,
    nullif(loser_age, '')::numeric                                                     as loser_age_raw,
    nullif(loser_rank, '')::int                                                        as loser_rank,
    score,
    (score like '%W/O%')                                                               as is_walkover,
    nullif(minutes, '')::int                                                           as minutes,
    nullif(w_ace, '')::int                                                             as w_ace,
    nullif(w_svpt, '')::int                                                            as w_svpt,
    nullif(w_1stin, '')::int                                                           as w_first_in,
    nullif(l_ace, '')::int                                                             as l_ace,
    nullif(l_svpt, '')::int                                                            as l_svpt,
    nullif(l_1stin, '')::int                                                           as l_first_in
from src
