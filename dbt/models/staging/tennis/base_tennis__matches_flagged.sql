{{ config(materialized='ephemeral') }}

{#- Every raw match row, with a validity flag.
    The source has a few malformed rows (shifted columns, truncated duplicates):
    they are NOT silently dropped, `stg_tennis__matches_rejected` keeps them. -#}
with src as (

    select
        *,
        case
            when _source_file like 'charting-m-%' then 'M'
            when _source_file like 'charting-w-%' then 'W'
        end as gender_code
    from {{ source('raw_tennis', 'charting_matches') }}

)

select
    *,
    (
        match_id is not null
        and "date" ~ '^(19|20)[0-9]{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])$'
        and player_1 is not null
        and player_2 is not null
        and player_2 not in ('R', 'L', 'A')
        and (surface is null or surface in ('Hard', 'Clay', 'Grass', 'Carpet'))
    ) as is_valid
from src
