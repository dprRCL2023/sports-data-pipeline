# Analyses

Generated on 2026-12-23 by `scripts/generate_analyses_doc.py` from the loaded warehouse.
Each conclusion is computed by SQL (`dbt/models/analyses/analysis_conclusions.sql`) on the data
actually loaded: nothing is written by hand, and the figures change when the data changes.

Data covered when this file was generated:

| Sport | Rows | Seasons |
|---|---:|---|
| baseball | 110,745 | 1871 to 2025 |
| basketball | 63,157 | 1947 to 2015 |
| cricket | 23,661 | 2001 to 2026 |
| f1 | 26,379 | 1950 to 2026 |
| hockey | 23,240 | 2010 to 2027 |
| nfl | 7,548 | 1999 to 2026 |
| tennis | 602,042 | 1968 to 2026 |

Note: the baseball range is not continuous. Retrosheet game logs for **1966 to 2022 are
missing** (source unreachable at load time), so "1871 to 2025" means seasons 1871-1965 and
2023-2025 for games. Lahman (yearly statistics) is complete. See the README.

## an_01_avantage_domicile

Model: `dbt/models/analyses/an_01_avantage_domicile.sql`

```text
Analyse 01. Avantage à domicile par sport.
Question : à quel point jouer à domicile augmente-t-il les chances de gagner, et est-ce que cela a changé ?
Méthode : matchs de saison régulière (pas de séries éliminatoires), hors sites neutres, hors nuls.
          home_win_rate = victoires à domicile / matchs décidés. Une ligne par sport et par décennie,
          plus une ligne period = 'toutes' pour la période entière.
Limites : le basket couvre 1946 à 2015, le hockey 2010 à aujourd'hui, le baseball 1871-1965 et 2023-2025 (trou 1966-2022).
Sources : int_matchs_equipes (NFL, baseball, NBA, NHL).
```

**Conclusion (computed):** Avantage à domicile (saison régulière, hors sites neutres et nuls), sur toute la période chargée : basketball 61.9 % (55294 matchs) ; nfl 56.2 % (7100 matchs) ; baseball 55.2 % (109579 matchs) ; hockey 54.2 % (20980 matchs).

## an_02_evolution_scoring

Model: `dbt/models/analyses/an_02_evolution_scoring.sql`

```text
Analyse 02. Évolution du scoring.
Question : les rencontres sont-elles devenues plus ou moins prolifiques au fil des saisons ?
Méthode : score total moyen par match et par saison (saison régulière). scoring_index = moyenne de la
          saison / moyenne de toute la période du sport x 100, ce qui rend les sports comparables
          (100 = niveau moyen du sport). Le cricket T20 (hommes) utilise les points de la première manche.
Limites : saisons de moins de 50 matchs écartées (saison en cours, jeux incomplets).
```

**Conclusion (computed):** Score total moyen par match, première puis dernière décennie observée (au moins 3 saisons, nombre de saisons entre parenthèses) : baseball 14.3 (1870s, 9 saisons) puis 9.0 (2020s, 3 saisons) ; basketball 146.9 (1940s, 3 saisons) puis 198.5 (2010s, 6 saisons) ; cricket_t20 156.1 (2000s, 3 saisons) puis 157.1 (2020s, 7 saisons) ; hockey 5.6 (2010s, 10 saisons) puis 6.2 (2020s, 8 saisons) ; nfl 42.3 (2000s, 10 saisons) puis 45.8 (2020s, 7 saisons). Trou de données : baseball sans saison entre 1965 et 2023.

## an_03_saisonnalite

Model: `dbt/models/analyses/an_03_saisonnalite.sql`

```text
Analyse 03. Saisonnalité du calendrier.
Question : à quels mois se jouent les matchs de chaque sport ?
Méthode : part des matchs de chaque mois (toutes saisons chargées, tous types de matchs) pour les six sports
          à deux camps, plus les Grands Prix de Formule 1. share = matchs du mois / matchs du sport.
Limites : mélange des époques (le calendrier de la NFL ou du hockey a changé), et le tennis et le cricket
          se jouent presque toute l'année sur des circuits différents.
```

**Conclusion (computed):** Mois qui concentre le plus de matchs : baseball juillet (19.0 %) ; basketball mars (17.7 %) ; cricket août (10.5 %) ; f1 juillet (16.1 %) ; hockey mars (16.6 %) ; nfl décembre (25.5 %) ; tennis juillet (11.2 %).

## an_04_equilibre_competitif

Model: `dbt/models/analyses/an_04_equilibre_competitif.sql`

```text
Analyse 04. Équilibre compétitif (parité entre équipes).
Question : certains sports sont-ils plus inégaux que d'autres ?
Méthode : pour chaque sport et saison (saison régulière), écart type des pourcentages de victoires des équipes
          (un nul compte 0,5). On le compare à l'écart type théorique d'un sport où toutes les équipes auraient
          la même force (racine de 0,25 / nombre de matchs par équipe). balance_ratio = réel / théorique :
          1 = parité parfaite, plus c'est grand plus les écarts de niveau sont marqués.
Limites : équipes avec moins de 15 matchs écartées ; au moins 8 équipes par saison ;
          la dernière saison d'un sport est écartée tant qu'elle est en cours (moins de 95 % des matchs par équipe
          de la saison précédente : à 80 %, une saison NFL entrait dès 15 matchs sur 17) ; à niveau égal entre les équipes, le ratio monte avec le nombre de matchs par
          équipe (17 en NFL, 82 en NBA) : la comparaison entre sports de calendriers très différents est fragile ; le basket utilise les
          franchises, pas les noms d'équipe.
```

**Conclusion (computed):** Ratio d'inégalité entre équipes depuis 2000 (1 = parité parfaite, plus haut = plus inégal ; matchs par équipe et dernière saison entre parenthèses) : nfl 1.54 (16 matchs, jusqu'en 2025) ; hockey 1.71 (78 matchs, jusqu'en 2026) ; basketball 2.72 (81 matchs, jusqu'en 2015). Le plus équilibré est nfl. Exclus (moins de 5 saisons) : baseball (3 saisons depuis 2000). À niveau égal entre les équipes, le ratio monte avec le nombre de matchs par équipe : comparer deux sports avec des calendriers très différents est fragile.

## an_05_regularite_champions

Model: `dbt/models/analyses/an_05_regularite_champions.sql`

```text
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
```

**Conclusion (computed):** Recordman de titres par compétition : nba_finals Celtics 17 sur 69 (25 %) ; nfl_super_bowl NE 6 sur 27 (22 %) ; mlb_world_series NYY 27 sur 126 (21 %) ; nhl_stanley_cup CHI 3 sur 17 (18 %) ; wimbledon_men Roger Federer 8 sur 57 (14 %) ; f1_drivers Lewis Hamilton / Michael Schumacher 7 sur 77 (9 %). La plus longue série de titres consécutifs est de 8 (nba_finals).

## an_06_age_pic

Model: `dbt/models/analyses/an_06_age_pic.sql`

```text
Analyse 06. Âge de pic de performance.
Question : à quel âge un joueur est-il à son meilleur niveau, selon le sport ?
Méthode : pour chaque population, on mesure une performance par saison (voir ci-dessous), on la divise par la
          moyenne de carrière du même joueur (relative_level = 1 signifie "au niveau de sa propre moyenne"),
          puis on fait la moyenne par âge. Cela évite le biais "les meilleurs durent plus longtemps" : on compare
          chaque joueur à lui-même. On ne garde que les joueurs ayant assez de saisons et les âges observés au
          moins min_obs fois.
Populations et mesures :
  baseball      OPS (Lahman), au moins 100 présences au bâton, joueurs de 8 saisons ou plus
  tennis_atp    taux de victoire (circuit principal), au moins 20 matchs, 8 saisons ou plus (âge moyen arrondi)
  tennis_wta    idem, circuit principal WTA
  f1            taux de podiums, au moins 8 courses, 5 saisons ou plus
  nfl_qb        points fantasy PPR par match, quarterbacks, au moins 8 matchs et 100 passes, 6 saisons ou plus
  nfl_rb        idem, running backs, au moins 8 matchs et 80 courses, 6 saisons ou plus
          Les saisons à métrique nulle (0 podium en F1, 0 victoire au tennis) sont INCLUSES : les écarter biaiserait
          l'âge de pic (surtout en F1, où les podiums sont rares). Sont écartés : le baseball avec un OPS nul,
          la NFL avec zéro point fantasy, et les joueurs dont toute la carrière retenue est à zéro.
Limites : l'âge du baseball est une année de saison moins l'année de naissance (précision +/- 1 an) ;
          les âges aux extrémités ont peu d'observations et sont écartés par min_obs.
```

**Conclusion (computed):** Âge où la performance dépasse le plus la propre moyenne de carrière du joueur : baseball 27 ans (2.7 % au-dessus de sa moyenne) ; f1 24 ans (37.1 % au-dessus de sa moyenne) ; nfl_qb 30 ans (5.4 % au-dessus de sa moyenne) ; nfl_rb 23 ans (10.2 % au-dessus de sa moyenne) ; tennis_atp 25 ans (5.7 % au-dessus de sa moyenne) ; tennis_wta 23 ans (3.6 % au-dessus de sa moyenne).

## an_07_favoris

Model: `dbt/models/analyses/an_07_favoris.sql`

```text
Analyse 07. Le favori gagne-t-il ?
Question : quelle est la prévisibilité des résultats selon le sport ?
Méthode : trois mesures du favori, chacune avec sa propre définition, par décennie et pour toute la période :
  tennis_atp, tennis_wta  le joueur le mieux classé (classement au moment du match) ; circuit principal,
                          matchs sans forfait ni qualifications, les deux classés et différents
  nfl_spread              l'équipe favorite selon la ligne de handicap de la source (nul et ligne 0 écartés)
  nba_elo                 l'équipe que la prévision Elo de FiveThirtyEight donne favorite (prévision différente de 50 %)
favorite_win_rate = victoires du favori / matchs concernés.
Limites : les définitions de favori diffèrent (classement, marché, modèle), donc la comparaison entre sports
          donne un ordre de grandeur, pas une mesure exacte.
```

**Conclusion (computed):** Part des matchs gagnés par le favori (définition propre à chaque sport) : nba_elo 68.1 % ; tennis_wta 67.0 % ; nfl_spread 66.6 % ; tennis_atp 65.9 %.

## an_08_marges_serrees

Model: `dbt/models/analyses/an_08_marges_serrees.sql`

```text
Analyse 08. Matchs serrés.
Question : quelle part des matchs se joue "à un coup près" selon le sport ?
Méthode : saison régulière, tous les matchs avec un score. Un match est "serré" si l'écart est au plus égal au plus
          petit coup de score significatif du sport : NFL 3 points (un field goal), NBA 3 points (un tir à trois
          points), baseball 1 point (un run), hockey 1 point (un but). Sont aussi donnés l'écart relatif moyen
          (écart / total des points) et la part des nuls.
Limites : le seuil dépend du sport, donc la part de matchs serrés mesure "à un coup de score près", pas une
          égalité de situation entre sports. La source hockey ne couvre que 2010 et après, sans nuls
          (aucun nul n'est à lire comme une ancienne règle) : prolongations et tirs au but y gonflent la part des
          écarts d'un but. Les rares nuls du baseball viennent d'anciennes règles (parties arrêtées).
```

**Conclusion (computed):** Part des matchs décidés par un seul coup de score (3 points NFL et NBA, 1 point baseball et hockey) : hockey 43.7 % ; baseball 28.6 % ; nfl 23.4 % ; basketball 17.3 %.

## an_09_tennis_service

Model: `dbt/models/analyses/an_09_tennis_service.sql`

```text
Analyse 09. Le service domine-t-il davantage le tennis ?
Question : le taux d'aces a-t-il changé selon la surface et la décennie ?
Méthode : circuit principal ATP et WTA, matchs avec statistiques de service (points de service renseignés des deux
          côtés). ace_rate = aces / points de service ; first_serve_in_rate = premières balles dedans / points de service.
Limites : les statistiques de service n'existent pas avant 1991 ; certaines surfaces (moquette) disparaissent ;
          l'ensemble des tournois qui ont des statistiques change avec les décennies.
```

**Conclusion (computed):** Taux d'aces sur dur (circuit ATP) : 6.53 % des points de service dans les années 1990, 8.81 % dans les années 2020.

## an_10_f1_pole_et_fiabilite

Model: `dbt/models/analyses/an_10_f1_pole_et_fiabilite.sql`

```text
Analyse 10. Formule 1 : la pole et la fiabilité.
Question : la pole position mène-t-elle toujours à la victoire, et les voitures vont-elles plus souvent au bout ?
Méthode : par décennie, sur les Grands Prix du championnat du monde. pole_win_rate = courses gagnées par le pilote
          parti de la case 1 de la grille (grid = 1, la pole position ; la case 2 de la première ligne n'est pas comptée) / courses où une pole est enregistrée. finish_rate = part des
          engagements classés à l'arrivée ou à un tour ou plus (statut Finished, "+n Lap(s)" jusqu'en 2022 ou "Lapped" depuis 2023).
Limites : la grille 1 n'est pas toujours la pole (pénalités de grille) ; les statuts de la source ont
          changé de précision avec le temps.
```

**Conclusion (computed):** Formule 1 : part des engagements classés à l'arrivée 50 % dans les années 1950 contre 85 % dans les années 2020 ; le pilote en pole gagne 43 % des courses sur toute la période.

## an_11_cricket_toss_et_batting_first

Model: `dbt/models/analyses/an_11_cricket_toss_et_batting_first.sql`

```text
Analyse 11. Cricket : le toss et l'ordre de passage.
Question : gagner le toss aide-t-il, et vaut-il mieux frapper en premier ?
Méthode : matchs avec un vainqueur (ni nul, ni sans résultat), par format (test, odi, t20) et par genre.
          toss_winner_win_rate = matchs gagnés par l'équipe qui a gagné le toss / matchs décidés ;
          bat_first_win_rate = matchs gagnés par l'équipe qui a joué la première manche / matchs décidés.
Limites : les matchs à méthode D/L, à égalité et aux super overs sont gardés tels quels ; le "toss" disparaît de
          certaines ligues. En test, la première manche n'est pas forcément la seule à compter.
```

**Conclusion (computed):** Cricket : le vainqueur du toss gagne le match dans odi female 49.9 % ; odi male 49.6 % ; t20 female 50.7 % ; t20 male 50.8 % ; test male 52.4 %. L'équipe qui frappe en premier gagne odi female 46.5 % ; odi male 47.5 % ; t20 female 49.5 % ; t20 male 47.4 % ; test male 50.6 %.

## an_12_longevite_carrieres

Model: `dbt/models/analyses/an_12_longevite_carrieres.sql`

```text
Analyse 12. Longévité des carrières.
Question : combien de saisons dure une carrière selon le sport ?
Méthode : durée = dernière saison - première saison + 1, pour les joueurs dont la carrière est considérée terminée
          (dernière saison au moins 3 ans avant la dernière saison chargée du sport). Populations :
  baseball    joueurs Lahman avec au moins 1 présence au bâton (début et dernier match)
  tennis_atp, tennis_wta  joueurs ayant disputé au moins 20 matchs sur le circuit principal ou les Challengers (WTA : circuit principal seul, la source n'a pas de Challenger)
  f1          pilotes avec au moins 1 course
  nfl         joueurs avec au moins 1 saison dans les statistiques, dont la première saison est postérieure à 1999 (2000 et après)
Limites : la NFL n'a des statistiques qu'à partir de 1999, donc les carrières commencées avant sont tronquées
          (le calcul ne garde que celles qui ont débuté en 2000 ou après) ; les joueurs encore actifs sont exclus.
          Les seuils d'entrée diffèrent d'un sport à l'autre (1 course en F1, 1 présence au bâton au baseball,
          20 matchs au tennis, 1 saison NFL) : la durée médiane mesure en partie le seuil, la comparaison entre
          sports est donc fragile.
```

**Conclusion (computed):** Durée médiane de carrière (carrières terminées) : tennis_atp 11.0 saisons (2742 joueurs) ; tennis_wta 10.0 saisons (1513 joueurs) ; baseball 4.0 saisons (20084 joueurs) ; nfl 4.0 saisons (7178 joueurs) ; f1 2.0 saisons (790 joueurs). Les seuils d'entrée diffèrent d'un sport à l'autre (tennis : 20 matchs, circuit principal et Challengers pour l'ATP) : comparaison fragile.
