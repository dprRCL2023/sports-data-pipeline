{#-
Analyse 05. Régularité des champions.
Question : un titre est-il souvent gagné par les mêmes ? Combien de saisons de suite au maximum ?
Méthode : un champion par saison et par compétition : Super Bowl (NFL), World Series (baseball, Lahman),
          finale NBA (vainqueur du dernier match de séries), Coupe Stanley (idem, hockey, 2010 et après),
          championnat des pilotes (F1), Wimbledon hommes (tennis).
          top_share = part des titres du recordman ; repeat_rate = part des saisons où le champion est celui
          de l'année précédente ; longest_streak = plus longue série de titres consécutifs du même champion.
Limites : les saisons sans titre (baseball 1994) sont absentes ; le dernier match de séries sert de finale
          (vrai pour le basket et le hockey modernes, à vérifier pour les premières saisons de la NBA).
-#}
with nba_finals as (

    select season,
           case when winner_side = 'home' then home_franchise else away_franchise end as champion,
           row_number() over (partition by season order by game_date desc, game_id desc) as rn
    from {{ ref('stg_basketball__games') }}
    where league = 'NBA' and is_playoffs

),

nhl_finals as (

    select season,
           case when winner_side = 'home' then home_team else away_team end as champion,
           row_number() over (partition by season order by game_date desc, game_id desc) as rn
    from {{ ref('stg_hockey__games') }}
    where is_played and is_playoffs

),

champions as (

    select 'nfl_super_bowl' as competition, season,
           case when winner_side = 'home' then home_team else away_team end as champion
    from {{ ref('stg_nfl__games') }}
    where game_type = 'SB' and is_played and winner_side <> 'tie'

    union all
    select 'mlb_world_series', season, franchise_id
    from {{ ref('stg_baseball__lahman_teams') }}
    where is_world_series_winner

    union all
    select 'nba_finals', season, champion from nba_finals where rn = 1

    union all
    select 'nhl_stanley_cup', season, champion from nhl_finals where rn = 1

    union all
    select 'f1_drivers', s.season, d.driver_name
    from {{ ref('stg_f1__driver_standings') }} s
    join {{ ref('stg_f1__drivers') }} d using (driver_id)
    where s.position = 1

    union all
    select 'wimbledon_men', season, winner_name
    from {{ ref('stg_tennis__tour_matches') }}
    where tour = 'atp' and circuit = 'main' and tourney_name = 'Wimbledon' and round = 'F'

),

ordered as (

    select c.*,
           row_number() over (partition by competition order by season)                          as rn,
           lag(champion) over (partition by competition order by season)                         as previous_champion
    from champions c

),

islands as (

    select competition, champion, season,
           rn - row_number() over (partition by competition, champion order by season) as grp
    from ordered

),

streaks as (

    select competition, champion, count(*) as streak
    from islands
    group by competition, champion, grp

),

titles as (

    select competition, champion, count(*) as titles
    from champions
    group by competition, champion

),

per_competition as (

    select
        competition,
        count(*)                                                                      as seasons,
        count(distinct champion)                                                      as distinct_champions,
        (count(*) filter (where champion = previous_champion))::numeric
            / nullif(count(*) - 1, 0)                                                 as repeat_rate,
        min(season)                                                                   as first_season,
        max(season)                                                                   as last_season
    from ordered
    group by competition

)

select
    p.competition,
    p.seasons,
    p.first_season,
    p.last_season,
    p.distinct_champions,
    (select t.champion from titles t where t.competition = p.competition
        order by t.titles desc, t.champion limit 1)                                   as top_champion,
    (select t.titles from titles t where t.competition = p.competition
        order by t.titles desc, t.champion limit 1)                                   as top_titles,
    ((select max(t.titles) from titles t where t.competition = p.competition)::numeric
        / p.seasons)::numeric(6, 4)                                                   as top_share,
    p.repeat_rate::numeric(6, 4)                                                      as repeat_rate,
    (select max(s.streak) from streaks s where s.competition = p.competition)        as longest_streak
from per_competition p
