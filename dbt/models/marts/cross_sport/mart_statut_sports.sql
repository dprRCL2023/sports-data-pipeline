{#- One row per sport for the home page of the web application: volume, seasons covered and when
    the raw data was last loaded. Computed at build time so that the application role never has to
    read staging or raw tables (it only sees marts, analyses and meta). -#}
select 'tennis' as sport, count(*) as row_count, 'matchs' as volume_label, min(season) as first_season,
       max(season) as last_season, (select max(_loaded_at) from {{ source('raw_tennis_tour', 'tour_matches') }}) as loaded_at
from {{ ref('stg_tennis__tour_matches') }}

union all
select 'nfl', count(*), 'matchs', min(season), max(season), (select max(_loaded_at) from {{ source('raw_nfl', 'games') }})
from {{ ref('stg_nfl__games') }}

union all
select 'baseball', count(*), 'matchs', min(season), max(season), (select max(_loaded_at) from {{ source('raw_baseball', 'gamelogs') }})
from {{ ref('stg_baseball__games') }}

union all
select 'basketball', count(*), 'matchs', min(season), max(season), (select max(_loaded_at) from {{ source('raw_basketball', 'nba_elo_games') }})
from {{ ref('stg_basketball__games') }}

union all
select 'hockey', count(*), 'matchs', min(season), max(season), (select max(_loaded_at) from {{ source('raw_hockey', 'nhl_schedule') }})
from {{ ref('stg_hockey__games') }}

union all
select 'f1', count(*), 'résultats de course', min(season), max(season), (select max(_loaded_at) from {{ source('raw_f1', 'results') }})
from {{ ref('stg_f1__results') }}

union all
select 'cricket', count(*), 'matchs', min(season), max(season), (select max(_loaded_at) from {{ source('raw_cricket', 'matches') }})
from {{ ref('stg_cricket__matches') }}
