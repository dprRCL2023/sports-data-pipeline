"""What the web application is allowed to show.

Nothing here is generated from user input: every table, column and filter that can reach
SQL is listed in this file. The API only accepts a sport id, a table id and typed filter
values, which become query PARAMETERS (never part of the SQL text).

Only aggregates and views are exposed (marts, analyses, metadata): no raw source file and
no row-level download, in line with the licences of the sources (see NOTICE.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Cap on rows per response for exploration and analyses. Other endpoints have their own bounds:
# /api/compare returns at most 5000 points, /api/quality/{model} at most 200 tests, and
# /api/lineage returns the whole graph, whose size is fixed.
MAX_ROWS = 500
MAX_OFFSET = 2000


@dataclass(frozen=True)
class Source:
    """One data source, with the attribution that must appear on every page."""

    name: str
    url: str
    licence: str
    attribution: str


@dataclass(frozen=True)
class Table:
    id: str
    label: str
    relation: str  # schema.table, from this file only
    columns: tuple[str, ...]
    order: str  # default ORDER BY (column names from `columns`)
    filters: dict[str, str] = field(default_factory=dict)  # column -> "int" | "text" | "search"
    chart_x: str | None = None
    chart_y: tuple[str, ...] = ()


@dataclass(frozen=True)
class Sport:
    id: str
    label: str
    sources: tuple[Source, ...]
    tables: tuple[Table, ...]
    note: str = ""


RETROSHEET = Source(
    "Retrosheet game logs",
    "https://www.retrosheet.org",
    "Free use with notice",
    "The information used here was obtained free of charge from and is copyrighted by Retrosheet. "
    "Interested parties may contact Retrosheet at www.retrosheet.org.",
)
LAHMAN = Source(
    "Lahman Baseball Database (SABR)",
    "https://sabr.org/lahman-database/",
    "CC BY-SA 3.0",
    "Lahman Baseball Database, copyright 1996-2025 SABR (donated by Sean Lahman), CC BY-SA 3.0. "
    "Changes: aggregated by this pipeline.",
)
SACKMANN = Source(
    "Tennis Abstract (Jeff Sackmann)",
    "https://www.tennisabstract.com",
    "CC BY-NC-SA 4.0",
    "Tennis data: Jeff Sackmann / Tennis Abstract (tour results and Match Charting Project), "
    "CC BY-NC-SA 4.0. Non-commercial; derived tables are shared under the same licence. "
    "Changes: cleaned and aggregated by this pipeline.",
)
NFLVERSE = Source(
    "nflverse",
    "https://nflverse.com",
    "CC BY 4.0",
    "American football data: nflverse (https://nflverse.com), CC BY 4.0. Changes: cleaned and aggregated.",
)
FIVETHIRTYEIGHT = Source(
    "FiveThirtyEight NBA Elo",
    "https://github.com/fivethirtyeight/data/tree/master/nba-elo",
    "CC BY 4.0",
    "NBA data: FiveThirtyEight (CC BY 4.0), game information from Basketball-Reference.com. "
    "Changes: aggregated by this pipeline.",
)
SPORTSDATAVERSE = Source(
    "SportsDataverse NHL schedule",
    "https://github.com/sportsdataverse/sportsdataverse-data",
    "CC BY 4.0 (compilation)",
    "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0. Upstream source: NHL public API, whose own "
    "terms apply. Changes: aggregated by this pipeline.",
)
JOLPICA = Source(
    "Jolpica F1 (Ergast successor)",
    "https://github.com/jolpica/jolpica-f1",
    "CC BY-NC-SA 4.0",
    "F1 data: Jolpica F1 (https://github.com/jolpica/jolpica-f1), CC BY-NC-SA 4.0. Non-commercial; "
    "share-alike. Changes: aggregated by this pipeline.",
)
CRICSHEET = Source(
    "Cricsheet",
    "https://cricsheet.org",
    "ODC-By 1.0",
    "Cricket data: Cricsheet (https://cricsheet.org), Open Data Commons Attribution License 1.0. "
    "Changes: ball-by-ball data reduced to match and innings totals, then aggregated.",
)


def _t(*cols: str) -> tuple[str, ...]:
    return tuple(cols)


SPORTS: tuple[Sport, ...] = (
    Sport(
        id="tennis",
        label="Tennis",
        sources=(SACKMANN,),
        tables=(
            Table(
                id="saisons",
                label="Saisons (ATP, WTA, Challenger)",
                relation="marts.mart_tennis_tour_saisons",
                columns=_t(
                    "tour",
                    "circuit",
                    "season",
                    "matches",
                    "avg_minutes",
                    "ace_rate",
                    "first_serve_in_rate",
                    "share_hard",
                    "share_clay",
                    "share_grass",
                    "share_carpet",
                    "avg_winner_age",
                    "better_ranked_win_rate",
                ),
                order="season",
                filters={"tour": "text", "circuit": "text", "season": "int"},
                chart_x="season",
                chart_y=_t("matches", "ace_rate", "share_clay", "avg_winner_age", "better_ranked_win_rate"),
            ),
            Table(
                id="joueurs",
                label="Joueurs et joueuses",
                relation="marts.mart_tennis_tour_joueurs",
                columns=_t(
                    "tour",
                    "player_name",
                    "country",
                    "birth_year",
                    "matches",
                    "wins",
                    "win_rate",
                    "first_season",
                    "last_season",
                    "best_rank_seen",
                ),
                order="matches desc",
                filters={"tour": "text", "player_name": "search"},
            ),
        ),
    ),
    Sport(
        id="nfl",
        label="Football américain (NFL)",
        sources=(NFLVERSE,),
        tables=(
            Table(
                id="saisons",
                label="Saisons",
                relation="marts.mart_nfl_saisons",
                columns=_t(
                    "season",
                    "games_scheduled",
                    "games_played",
                    "avg_total_points",
                    "home_win_rate",
                    "overtime_games",
                    "nb_teams",
                ),
                order="season",
                filters={"season": "int"},
                chart_x="season",
                chart_y=_t("avg_total_points", "home_win_rate", "overtime_games"),
            ),
            Table(
                id="equipes",
                label="Résultats par équipe",
                relation="marts.mart_nfl_resultats_equipes",
                columns=_t("season", "team_code", "games_played", "wins", "losses", "win_pct"),
                order="season desc, win_pct desc",
                filters={"season": "int", "team_code": "text"},
            ),
        ),
    ),
    Sport(
        id="baseball",
        label="Baseball (MLB)",
        sources=(RETROSHEET, LAHMAN),
        note=(
            "Trou de données : les matchs Retrosheet de 1966 à 2022 manquent (source injoignable "
            "au chargement). Les saisons de 1871 à 2025 ne sont donc pas toutes présentes ; "
            "Lahman (statistiques annuelles) est complet."
        ),
        tables=(
            Table(
                id="saisons",
                label="Saisons",
                relation="marts.mart_baseball_saisons",
                columns=_t(
                    "season",
                    "games_played",
                    "avg_runs_per_game",
                    "home_win_rate",
                    "avg_attendance",
                    "avg_duration_minutes",
                    "night_game_share",
                ),
                order="season",
                filters={"season": "int"},
                chart_x="season",
                chart_y=_t("avg_runs_per_game", "home_win_rate", "avg_duration_minutes", "night_game_share"),
            ),
            Table(
                id="equipes",
                label="Résultats par équipe",
                relation="marts.mart_baseball_equipes_saisons",
                columns=_t("season", "team", "games_played", "wins", "losses", "win_pct"),
                order="season desc, win_pct desc",
                filters={"season": "int", "team": "text"},
            ),
            Table(
                id="joueurs",
                label="Frappeurs (100 présences au bâton ou plus)",
                relation="marts.mart_baseball_joueurs_saisons",
                columns=_t(
                    "player_name",
                    "season",
                    "age",
                    "games",
                    "at_bats",
                    "hits",
                    "home_runs",
                    "obp",
                    "slg",
                    "ops",
                ),
                order="ops desc",
                filters={"season": "int", "player_name": "search"},
            ),
        ),
    ),
    Sport(
        id="basketball",
        label="Basket (NBA, 1946 à 2015)",
        sources=(FIVETHIRTYEIGHT,),
        tables=(
            Table(
                id="saisons",
                label="Saisons",
                relation="marts.mart_basketball_saisons",
                columns=_t(
                    "season",
                    "games_played",
                    "playoff_games",
                    "avg_total_points",
                    "home_win_rate",
                    "nb_franchises",
                ),
                order="season",
                filters={"season": "int"},
                chart_x="season",
                chart_y=_t("avg_total_points", "home_win_rate", "nb_franchises"),
            ),
            Table(
                id="equipes",
                label="Résultats par franchise",
                relation="marts.mart_basketball_equipes_saisons",
                columns=_t(
                    "season",
                    "franchise",
                    "games_played",
                    "wins",
                    "win_pct",
                    "avg_points_for",
                    "avg_points_against",
                ),
                order="season desc, win_pct desc",
                filters={"season": "int", "franchise": "text"},
            ),
        ),
    ),
    Sport(
        id="hockey",
        label="Hockey sur glace (NHL, 2010 et après)",
        sources=(SPORTSDATAVERSE,),
        note="Source amont NHL : conditions propres, à valider (voir docs/SOURCES_PHASE2.md).",
        tables=(
            Table(
                id="saisons",
                label="Saisons",
                relation="marts.mart_hockey_saisons",
                columns=_t(
                    "season", "games_played", "playoff_games", "avg_total_goals", "home_win_rate", "nb_teams"
                ),
                order="season",
                filters={"season": "int"},
                chart_x="season",
                chart_y=_t("avg_total_goals", "home_win_rate"),
            ),
            Table(
                id="equipes",
                label="Résultats par équipe",
                relation="marts.mart_hockey_equipes_saisons",
                columns=_t(
                    "season", "team", "games_played", "wins", "win_pct", "avg_goals_for", "avg_goals_against"
                ),
                order="season desc, win_pct desc",
                filters={"season": "int", "team": "text"},
            ),
        ),
    ),
    Sport(
        id="f1",
        label="Formule 1",
        sources=(JOLPICA,),
        tables=(
            Table(
                id="saisons",
                label="Saisons",
                relation="marts.mart_f1_saisons",
                columns=_t(
                    "season",
                    "nb_races",
                    "nb_drivers",
                    "nb_constructors",
                    "finish_rate",
                    "pole_win_rate",
                    "champion",
                    "champion_points",
                    "champion_wins",
                ),
                order="season",
                filters={"season": "int"},
                chart_x="season",
                chart_y=_t("nb_races", "finish_rate", "pole_win_rate", "nb_drivers"),
            ),
            Table(
                id="pilotes",
                label="Pilotes par saison",
                relation="marts.mart_f1_pilotes_saisons",
                columns=_t(
                    "season",
                    "driver_name",
                    "nationality",
                    "main_constructor",
                    "races",
                    "wins",
                    "podiums",
                    "poles",
                    "points",
                    "final_position",
                    "age",
                ),
                order="season desc, points desc",
                filters={"season": "int", "driver_name": "search"},
            ),
        ),
    ),
    Sport(
        id="cricket",
        label="Cricket",
        sources=(CRICSHEET,),
        tables=(
            Table(
                id="saisons",
                label="Années par format",
                relation="marts.mart_cricket_saisons",
                columns=_t(
                    "season",
                    "format_group",
                    "gender",
                    "matches",
                    "decided_matches",
                    "avg_first_innings_runs",
                    "avg_first_innings_runs_per_over",
                    "toss_winner_win_rate",
                    "bat_first_win_rate",
                ),
                order="season",
                filters={"season": "int", "format_group": "text", "gender": "text"},
                chart_x="season",
                chart_y=_t(
                    "matches",
                    "avg_first_innings_runs",
                    "avg_first_innings_runs_per_over",
                    "bat_first_win_rate",
                ),
            ),
            Table(
                id="equipes",
                label="Équipes nationales",
                relation="marts.mart_cricket_equipes",
                columns=_t(
                    "team",
                    "format_group",
                    "gender",
                    "matches",
                    "wins",
                    "win_rate",
                    "first_season",
                    "last_season",
                ),
                order="matches desc",
                filters={"format_group": "text", "gender": "text", "team": "search"},
            ),
        ),
    ),
)

SPORTS_BY_ID = {s.id: s for s in SPORTS}

# Cross-sport comparison: metric id -> (label, relation, sport column, x column, y column, unused, unit)
COMPARE_METRICS = {
    "scoring_index": (
        "Évolution du scoring (100 = moyenne du sport)",
        "analyses.an_02_evolution_scoring",
        "sport",
        "season",
        "scoring_index",
        "",
        "indice",
    ),
    "balance_ratio": (
        "Équilibre compétitif (1 = parité parfaite, plus haut = plus inégal)",
        "analyses.an_04_equilibre_competitif",
        "sport",
        "season",
        "balance_ratio",
        "",
        "ratio",
    ),
    "matches_per_entity": (
        "Matchs par équipe ou joueur et par saison",
        "marts.mart_saisons_tous_sports",
        "sport",
        "season",
        "matchs_par_entite",
        "",
        "matchs",
    ),
    "matches": (
        "Nombre de matchs par saison",
        "marts.mart_saisons_tous_sports",
        "sport",
        "season",
        "nb_matchs",
        "",
        "matchs",
    ),
}
# Home advantage is a table by decade, not by season: handled by its own endpoint in main.py.

ANALYSES = (
    ("an_01_avantage_domicile", "Avantage à domicile"),
    ("an_02_evolution_scoring", "Évolution du scoring"),
    ("an_03_saisonnalite", "Saisonnalité du calendrier"),
    ("an_04_equilibre_competitif", "Équilibre compétitif"),
    ("an_05_regularite_champions", "Régularité des champions"),
    ("an_06_age_pic", "Âge de pic de performance"),
    ("an_07_favoris", "Le favori gagne-t-il ?"),
    ("an_08_marges_serrees", "Matchs serrés"),
    ("an_09_tennis_service", "Tennis : la domination du service"),
    ("an_10_f1_pole_et_fiabilite", "Formule 1 : pole et fiabilité"),
    ("an_11_cricket_toss_et_batting_first", "Cricket : toss et ordre de passage"),
    ("an_12_longevite_carrieres", "Longévité des carrières"),
)
ANALYSIS_IDS = tuple(a[0] for a in ANALYSES)
