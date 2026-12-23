{#-
Une phrase de conclusion par analyse, CALCULÉE à partir des tables an_* : aucun chiffre n'est écrit à la main.
Si les données changent (nouvelle saison, autre tranche chargée), les phrases changent avec elles.
Quand une analyse n'a pas assez de données, la phrase le dit au lieu d'inventer une valeur.
Les noms de sports restent en anglais technique (nfl, baseball, basketball, hockey, f1, cricket, tennis_atp...).
-#}
with
months as (select array['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'] as names),

c01 as (
    select 'Avantage à domicile (saison régulière, hors sites neutres et nuls), sur toute la période chargée : '
        || string_agg(sport || ' ' || round(home_win_rate * 100, 1) || ' % (' || games || ' matchs)', ' ; ' order by home_win_rate desc) || '.' as t
    from {{ ref('an_01_avantage_domicile') }}
    where period = 'toutes'
),

c02_dec as (
    select sport, (season / 10) * 10 as decade, avg(avg_total_score) as a, count(*) as n
    from {{ ref('an_02_evolution_scoring') }}
    group by 1, 2
    having count(*) >= 3
),
c02_gap as (
    select sport, lag(season) over (partition by sport order by season) as before_gap, season as after_gap
    from {{ ref('an_02_evolution_scoring') }}
),
c02 as (
    select 'Score total moyen par match, première puis dernière décennie observée (au moins 3 saisons, nombre de saisons entre parenthèses) : '
        || string_agg(f.sport || ' ' || round(f.a, 1) || ' (' || f.decade || 's, ' || f.n || ' saisons) puis ' || round(l.a, 1) || ' (' || l.decade || 's, ' || l.n || ' saisons)', ' ; ' order by f.sport)
        || coalesce((select '. Trou de données : ' || string_agg(sport || ' sans saison entre ' || before_gap || ' et ' || after_gap, ' ; ' order by sport)
                     from c02_gap where after_gap - before_gap > 5), '')
        || '.' as t
    from (select distinct on (sport) * from c02_dec order by sport, decade) f
    join (select distinct on (sport) * from c02_dec order by sport, decade desc) l using (sport)
    where f.decade < l.decade
),

c03_top as (
    select distinct on (sport) sport, month_no, share
    from {{ ref('an_03_saisonnalite') }}
    order by sport, share desc
),
c03 as (
    select 'Mois qui concentre le plus de matchs : '
        || string_agg(t.sport || ' ' || m.names[t.month_no] || ' (' || round(t.share * 100, 1) || ' %)', ' ; ' order by t.sport) || '.' as t
    from c03_top t, months m
),

c04_avg as (
    select sport, avg(balance_ratio) as r, count(*) as n, avg(avg_games_per_team) as g, max(season) as last_season
    from {{ ref('an_04_equilibre_competitif') }}
    where season >= 2000
    group by sport
    having count(*) >= 5
),
c04_out as (
    select string_agg(sport || ' (' || n || ' saisons depuis 2000)', ', ' order by sport) as t
    from (select sport, count(*) as n from {{ ref('an_04_equilibre_competitif') }} where season >= 2000 group by sport) x
    where sport not in (select sport from c04_avg)
),
c04 as (
    select 'Ratio d''inégalité entre équipes depuis 2000 (1 = parité parfaite, plus haut = plus inégal ; matchs par équipe et dernière saison entre parenthèses) : '
        || string_agg(sport || ' ' || round(r, 2) || ' (' || round(g) || ' matchs, jusqu''en ' || last_season || ')', ' ; ' order by r)
        || '. Le plus équilibré est ' || (array_agg(sport order by r))[1] || '.'
        || coalesce(' Exclus (moins de 5 saisons) : ' || (select t from c04_out) || '.', '')
        || ' À niveau égal entre les équipes, le ratio monte avec le nombre de matchs par équipe : comparer deux sports avec des calendriers très différents est fragile.' as t
    from c04_avg
),

c05 as (
    select 'Recordman de titres par compétition : '
        || (select string_agg(competition || ' ' || top_champions || ' ' || top_titles || ' sur ' || seasons || ' (' || round(top_share * 100) || ' %)', ' ; ' order by top_share desc, competition)
            from {{ ref('an_05_regularite_champions') }})
        || '. La plus longue série de titres consécutifs est de '
        || (select longest_streak || ' (' || string_agg(competition, ', ' order by competition) || ')'
            from {{ ref('an_05_regularite_champions') }}
            where longest_streak = (select max(longest_streak) from {{ ref('an_05_regularite_champions') }})
            group by longest_streak)
        || '.' as t
),

c06_peak as (
    select distinct on (population) population, age, avg_relative_level
    from {{ ref('an_06_age_pic') }}
    order by population, avg_relative_level desc
),
c06 as (
    select 'Âge où la performance dépasse le plus la propre moyenne de carrière du joueur : '
        || string_agg(population || ' ' || age || ' ans (' || round((avg_relative_level - 1) * 100, 1) || ' % au-dessus de sa moyenne)', ' ; ' order by population) || '.' as t
    from c06_peak
),

c07 as (
    select 'Part des matchs gagnés par le favori (définition propre à chaque sport) : '
        || string_agg(sport || ' ' || round(favorite_win_rate * 100, 1) || ' %', ' ; ' order by favorite_win_rate desc) || '.' as t
    from {{ ref('an_07_favoris') }}
    where period = 'toutes'
),

c08 as (
    select 'Part des matchs décidés par un seul coup de score (3 points NFL et NBA, 1 point baseball et hockey) : '
        || string_agg(sport || ' ' || round(close_game_share * 100, 1) || ' %', ' ; ' order by close_game_share desc) || '.' as t
    from {{ ref('an_08_marges_serrees') }}
    where period = 'toutes'
),

c09_ends as (
    select decade, ace_rate, row_number() over (order by decade) as rn_first, row_number() over (order by decade desc) as rn_last
    from (
        select decade, sum(ace_rate * matches) / sum(matches) as ace_rate
        from {{ ref('an_09_tennis_service') }}
        where tour = 'atp' and surface = 'Hard'
        group by decade
    ) x
),
c09 as (
    select 'Taux d''aces sur dur (circuit ATP) : ' || round(f.ace_rate * 100, 2) || ' % des points de service dans les années ' || f.decade
        || ', ' || round(l.ace_rate * 100, 2) || ' % dans les années ' || l.decade || '.' as t
    from c09_ends f, c09_ends l
    where f.rn_first = 1 and l.rn_last = 1 and f.decade < l.decade
),

c10 as (
    select 'Formule 1 : part des engagements classés à l''arrivée ' || round(f.finish_rate * 100) || ' % dans les années ' || f.decade
        || ' contre ' || round(l.finish_rate * 100) || ' % dans les années ' || l.decade
        || ' ; le pilote en pole gagne ' || round((select sum(pole_win_rate * races_with_pole) / sum(races_with_pole) from {{ ref('an_10_f1_pole_et_fiabilite') }}) * 100) || ' % des courses sur toute la période.' as t
    from (select * from {{ ref('an_10_f1_pole_et_fiabilite') }} order by decade limit 1) f,
         (select * from {{ ref('an_10_f1_pole_et_fiabilite') }} order by decade desc limit 1) l
    where f.decade < l.decade
),

c11 as (
    select 'Cricket : le vainqueur du toss gagne le match dans '
        || string_agg(format_group || ' ' || gender || ' ' || round(toss_winner_win_rate * 100, 1) || ' %', ' ; ' order by format_group, gender)
        || '. L''équipe qui frappe en premier gagne '
        || string_agg(format_group || ' ' || gender || ' ' || round(bat_first_win_rate * 100, 1) || ' %', ' ; ' order by format_group, gender) || '.' as t
    from {{ ref('an_11_cricket_toss_et_batting_first') }}
),

c12 as (
    select 'Durée médiane de carrière (carrières terminées) : '
        || string_agg(sport || ' ' || median_seasons || ' saisons (' || players || ' joueurs)', ' ; ' order by median_seasons desc)
        || '. Les seuils d''entrée diffèrent d''un sport à l''autre (tennis : 20 matchs, circuit principal et Challengers pour l''ATP) : comparaison fragile.' as t
    from {{ ref('an_12_longevite_carrieres') }}
)

select 'an_01_avantage_domicile' as analysis_id, 'Avantage à domicile' as title, coalesce((select t from c01), 'Données insuffisantes pour conclure.') as conclusion
union all select 'an_02_evolution_scoring', 'Évolution du scoring', coalesce((select t from c02), 'Données insuffisantes pour conclure.')
union all select 'an_03_saisonnalite', 'Saisonnalité du calendrier', coalesce((select t from c03), 'Données insuffisantes pour conclure.')
union all select 'an_04_equilibre_competitif', 'Équilibre compétitif', coalesce((select t from c04), 'Données insuffisantes pour conclure.')
union all select 'an_05_regularite_champions', 'Régularité des champions', coalesce((select t from c05), 'Données insuffisantes pour conclure.')
union all select 'an_06_age_pic', 'Âge de pic de performance', coalesce((select t from c06), 'Données insuffisantes pour conclure.')
union all select 'an_07_favoris', 'Le favori gagne-t-il ?', coalesce((select t from c07), 'Données insuffisantes pour conclure.')
union all select 'an_08_marges_serrees', 'Matchs serrés', coalesce((select t from c08), 'Données insuffisantes pour conclure.')
union all select 'an_09_tennis_service', 'Tennis : la domination du service', coalesce((select t from c09), 'Données insuffisantes pour conclure.')
union all select 'an_10_f1_pole_et_fiabilite', 'Formule 1 : pole et fiabilité', coalesce((select t from c10), 'Données insuffisantes pour conclure.')
union all select 'an_11_cricket_toss_et_batting_first', 'Cricket : toss et ordre de passage', coalesce((select t from c11), 'Données insuffisantes pour conclure.')
union all select 'an_12_longevite_carrieres', 'Longévité des carrières', coalesce((select t from c12), 'Données insuffisantes pour conclure.')
