{{ config(materialized='ephemeral') }}

{#- Every raw match row, with a validity flag, a duplicate rank and a reject reason.
    The source has a few malformed rows (shifted columns, truncated duplicates):
    they are NOT silently dropped, `stg_tennis__matches_rejected` keeps them, and so are
    the valid rows that repeat an already seen match_id.
    The flag is wrapped in coalesce: a NULL (for instance an empty date) must count as
    invalid, never as "neither valid nor rejected". -#}
with src as (

    select
        *,
        case
            when _source_file like 'charting-m-%' then 'M'
            when _source_file like 'charting-w-%' then 'W'
        end as gender_code
    from {{ source('raw_tennis', 'charting_matches') }}

),

flagged as (

    select
        *,
        coalesce(
            match_id is not null
            and "date" ~ '^(19|20)[0-9]{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])$'
            and player_1 is not null
            and player_2 is not null
            and player_2 not in ('R', 'L', 'A')
            and (surface is null or surface in ('Hard', 'Clay', 'Grass', 'Carpet')),
            false
        ) as is_valid
    from src

),

ranked as (

    select
        *,
        -- Valid rows only. The hash of the whole row makes the choice between two copies
        -- stable even when both come from the same file and the same load.
        case when is_valid then
            row_number() over (
                partition by match_id, is_valid
                order by _loaded_at, _source_file, md5(flagged::text)
            )
        end as dup_rank
    from flagged

)

select
    *,
    case
        when not is_valid then 'malformed'
        when dup_rank > 1 then 'duplicate'
    end as reject_reason
from ranked
