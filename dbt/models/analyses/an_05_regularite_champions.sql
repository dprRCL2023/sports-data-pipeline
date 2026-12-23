{#-
Analyse 05. Régularité des champions.
Question : un titre est-il souvent gagné par les mêmes ? Combien de saisons de suite au maximum ?
Méthode : un champion par saison et par compétition : Super Bowl (NFL), World Series (baseball, Lahman : ligues
          majeures AL, NL et American Association ; les ligues noires de Lahman sont exclues, elles ont leur
          propre « World Series » et comptaient 11 saisons à deux champions), finale NBA (vainqueur du dernier
          match de séries), Coupe Stanley (idem, hockey, 2010 et après), championnat des pilotes (F1),
          Wimbledon hommes (tennis).
          top_champions = tous les détenteurs du record de titres (les ex æquo sont listés) ;
          top_share = part des titres du recordman ; repeat_rate = part des saisons où le champion est celui
          de l'année précédente ; longest_streak = plus longue série de titres consécutifs du même champion.
          distinct_seasons = saisons distinctes (doit être égal à seasons : un seul champion par saison, testé).
Limites : les saisons sans titre (baseball 1994) sont absentes ; le dernier match de séries sert de finale
          (vérifié : le vainqueur a gagné au moins 4 matchs de la série entre les deux finalistes, sinon la
          saison est écartée comme non terminée) ; une saison F1 n'est comptée que si le dernier tour du
          calendrier est couru.
-#}
with nba_games as (

    select season, game_date, game_id, home_franchise as home, away_franchise as away,
           case when winner_side = 'home' then home_franchise else away_franchise end as champion,
           row_number() over (partition by season order by game_date desc, game_id desc) as rn
    from {{ ref('stg_basketball__games') }}
    where league = 'NBA' and is_playoffs

),

nba_finals as (

    select l.season, l.champion
    from nba_games l
    where l.rn = 1
      and (select count(*) from nba_games x
           where x.season = l.season and x.champion = l.champion
             and ((x.home = l.home and x.away = l.away) or (x.home = l.away and x.away = l.home))) >= 4

),

nhl_games as (

    select season, game_date, game_id, home_team as home, away_team as away,
           case when winner_side = 'home' then home_team else away_team end as champion,
           row_number() over (partition by season order by game_date desc, game_id desc) as rn
    from {{ ref('stg_hockey__games') }}
    where is_played and is_playoffs

),

nhl_finals as (

    select l.season, l.champion
    from nhl_games l
    where l.rn = 1
      and (select count(*) from nhl_games x
           where x.season = l.season and x.champion = l.champion
             and ((x.home = l.home and x.away = l.away) or (x.home = l.away and x.away = l.home))) >= 4

),

f1_calendar as (

    select season, max(round_no) as last_round, max(race_date) as last_race_date
    from {{ ref('stg_f1__races') }}
    group by season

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
      and league in ('AL', 'NL', 'AA')

    union all
    select 'nba_finals', season, champion from nba_finals

    union all
    select 'nhl_stanley_cup', season, champion from nhl_finals

    union all
    select 'f1_drivers', s.season, d.driver_name
    from {{ ref('stg_f1__driver_standings') }} s
    join {{ ref('stg_f1__drivers') }} d using (driver_id)
    join f1_calendar c on c.season = s.season
    where s.position = 1
      and s.last_round = c.last_round
      and c.last_race_date <= current_date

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
        count(distinct season)                                                        as distinct_seasons,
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
    p.distinct_seasons,
    p.first_season,
    p.last_season,
    p.distinct_champions,
    (select string_agg(t.champion, ' / ' order by t.champion) from titles t
        where t.competition = p.competition
          and t.titles = (select max(t2.titles) from titles t2 where t2.competition = p.competition)
    )                                                                                 as top_champions,
    (select max(t.titles) from titles t where t.competition = p.competition)          as top_titles,
    ((select max(t.titles) from titles t where t.competition = p.competition)::numeric
        / p.seasons)::numeric(6, 4)                                                   as top_share,
    p.repeat_rate::numeric(6, 4)                                                      as repeat_rate,
    (select max(s.streak) from streaks s where s.competition = p.competition)        as longest_streak
from per_competition p
