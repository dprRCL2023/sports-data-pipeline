"""Synthetic datasets for the sports added in phase 2 (invented names, random numbers).

Same file formats as the real sources, tiny volumes, a few deliberate defects so that the
dbt cleaning rules and tests have something to prove. Called by `synthetic.generate`.
"""

from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path


def _write(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def tennis_tour(dest: Path, rnd: random.Random) -> None:
    folder = dest / "tennis"
    header = [
        "tourney_id",
        "tourney_name",
        "surface",
        "draw_size",
        "tourney_level",
        "tourney_date",
        "match_num",
        "winner_id",
        "winner_name",
        "winner_age",
        "loser_id",
        "loser_name",
        "loser_age",
        "score",
        "best_of",
        "round",
        "minutes",
        "w_ace",
        "w_svpt",
        "w_1stIn",
        "l_ace",
        "l_svpt",
        "l_1stIn",
        "winner_rank",
        "loser_rank",
    ]
    for tour, prefix, ids in (("atp", "A", range(100001, 100009)), ("wta", "W", range(200001, 200009))):
        players = list(ids)
        for year in (2023, 2024):
            files = [(f"{tour}_matches_{year}.csv", "main")]
            if tour == "atp" and year == 2024:
                files.append((f"{tour}_matches_qual_chall_{year}.csv", "chall"))
            for name, circuit in files:
                rows = []
                for n in range(1, 41):
                    w, lo = rnd.sample(players, 2)
                    level = "C" if circuit == "chall" else "A"
                    rnd_name = "Q1" if circuit == "chall" and n % 5 == 0 else "R32"
                    rows.append(
                        [
                            f"{year}-{prefix}{n % 4}",
                            f"Synthetic Open {n % 4}",
                            ["Hard", "Clay", "Grass"][n % 3],
                            32,
                            level,
                            f"{year}0{1 + n % 9}15",
                            n,
                            w,
                            f"Player {prefix}{w}",
                            round(rnd.uniform(19, 35), 1),
                            lo,
                            f"Player {prefix}{lo}",
                            round(rnd.uniform(19, 35), 1),
                            "6-4 6-4",
                            3,
                            rnd_name,
                            rnd.randint(60, 180),
                            rnd.randint(0, 15),
                            rnd.randint(60, 120),
                            rnd.randint(30, 70),
                            rnd.randint(0, 15),
                            rnd.randint(60, 120),
                            rnd.randint(30, 70),
                            rnd.randint(1, 100),
                            rnd.randint(1, 100),
                        ]
                    )
                if circuit == "main" and year == 2023:
                    rows[0][2] = "clay"  # defect: lower-case surface (normalised by staging)
                    rows[1][12] = -3.0  # defect: impossible age (set to null by staging)
                _write(folder / name, header, rows)
        _write(
            folder / f"{tour}_players.csv",
            ["player_id", "name_first", "name_last", "hand", "dob", "ioc", "height", "wikidata_id"],
            [[p, "Player", f"{prefix}{p}", "R", f"19{90 + p % 9}0615", "ZZZ", 180, ""] for p in players]
            + [[999999, "Old", "Dummy", "U", "18340101", "ZZZ", "", ""]],  # defect: dummy birth date
        )


def nfl_players(dest: Path, rnd: random.Random) -> None:
    folder = dest / "nfl"
    players = []
    for i in range(24):
        pos = "QB" if i % 2 == 0 else "RB"
        players.append(
            (
                f"00-{i:07d}",
                f"Synthetic Player {i}",
                f"{1990 + i % 8}-03-0{1 + i % 8}",
                pos,
                "QB" if pos == "QB" else "RB",
                2012 + i % 5,
                2022,
            )
        )
    _write(
        folder / "players.csv",
        [
            "gsis_id",
            "display_name",
            "birth_date",
            "position",
            "position_group",
            "rookie_season",
            "last_season",
        ],
        [list(p) for p in players],
    )
    header = [
        "player_id",
        "player_display_name",
        "position",
        "position_group",
        "recent_team",
        "season",
        "season_type",
        "games",
        "attempts",
        "passing_yards",
        "passing_tds",
        "carries",
        "rushing_yards",
        "receptions",
        "receiving_yards",
        "fantasy_points_ppr",
    ]
    for season in (2023, 2024):
        rows = [
            [
                p[0],
                p[1],
                p[3],
                p[4],
                "AAA",
                season,
                "REG",
                rnd.randint(8, 17),
                rnd.randint(150, 550) if p[3] == "QB" else 0,
                rnd.randint(1500, 4500) if p[3] == "QB" else 0,
                rnd.randint(8, 35) if p[3] == "QB" else 0,
                rnd.randint(20, 300),
                rnd.randint(100, 1300),
                rnd.randint(5, 60),
                rnd.randint(50, 600),
                round(rnd.uniform(60, 330), 1),
            ]
            for p in players
        ]
        _write(folder / f"stats_player_reg_{season}.csv", header, rows)


def baseball_lahman(dest: Path, rnd: random.Random) -> None:
    folder = dest / "baseball"
    ids = [f"synthp{i:02d}" for i in range(30)]
    _write(
        folder / "People.csv",
        ["playerID", "birthYear", "birthCountry", "nameFirst", "nameLast", "debut", "finalGame"],
        [
            [p, 1985 + i % 10, "USA", "Synthetic", f"Player{i}", "2010-04-01", "2024-09-30"]
            for i, p in enumerate(ids)
        ],
    )
    teams = ["AAA", "BBB", "CCC", "DDD"]
    team_rows = []
    for season in (2023, 2024):
        for i, t in enumerate(teams):
            team_rows.append(
                [
                    season,
                    "AL",
                    t,
                    t,
                    f"Synthetic {t}",
                    70 + 5 * i,
                    92 - 5 * i,
                    700 + 10 * i,
                    650 + 5 * i,
                    "Y" if i == season % 4 else "N",
                    "Y" if i == 3 else "N",
                ]
            )
    _write(
        folder / "Teams.csv",
        ["yearID", "lgID", "teamID", "franchID", "name", "W", "L", "R", "RA", "WSWin", "LgWin"],
        team_rows,
    )
    bat = []
    for i, p in enumerate(ids):
        for season in (2023, 2024):
            ab = rnd.randint(300, 600)
            bat.append(
                [
                    p,
                    season,
                    1,
                    teams[i % 4],
                    "AL",
                    rnd.randint(100, 160),
                    ab,
                    0,
                    rnd.randint(70, int(ab * 0.33)),
                    rnd.randint(10, 40),
                    rnd.randint(0, 5),
                    rnd.randint(0, 40),
                    rnd.randint(20, 80),
                    rnd.randint(0, 8),
                    rnd.randint(0, 8),
                ]
            )
    _write(
        folder / "Batting.csv",
        [
            "playerID",
            "yearID",
            "stint",
            "teamID",
            "lgID",
            "G",
            "AB",
            "R",
            "H",
            "2B",
            "3B",
            "HR",
            "BB",
            "HBP",
            "SF",
        ],
        bat,
    )


def basketball(dest: Path, rnd: random.Random) -> None:
    header = [
        "gameorder",
        "game_id",
        "lg_id",
        "_iscopy",
        "year_id",
        "date_game",
        "seasongame",
        "is_playoffs",
        "team_id",
        "fran_id",
        "pts",
        "elo_i",
        "elo_n",
        "win_equiv",
        "opp_id",
        "opp_fran",
        "opp_pts",
        "opp_elo_i",
        "opp_elo_n",
        "game_location",
        "game_result",
        "forecast",
        "notes",
    ]
    teams = ["LAL", "BOS", "CHI", "NYK"]
    rows = []
    order = 0
    for season in (1990, 1991):
        d = date(season - 1, 11, 1)
        for n in range(30):
            home, away = rnd.sample(teams, 2)
            hp, ap = rnd.randint(80, 130), rnd.randint(80, 130)
            if hp == ap:
                hp += 1
            gd = d + timedelta(days=n * 3)
            gid = f"{gd:%Y%m%d}0{home}"
            order += 1
            playoff = 1 if n >= 27 else 0
            fc = round(rnd.uniform(0.3, 0.8), 6)
            res_h, res_a = ("W", "L") if hp > ap else ("L", "W")
            common = [order, gid, "NBA"]
            date_s = f"{gd.month}/{gd.day}/{gd.year}"
            rows.append(
                [
                    *common,
                    0,
                    season,
                    date_s,
                    n + 1,
                    playoff,
                    home,
                    home,
                    hp,
                    1500,
                    1505,
                    50,
                    away,
                    away,
                    ap,
                    1500,
                    1495,
                    "H",
                    res_h,
                    fc,
                    "",
                ]
            )
            rows.append(
                [
                    *common,
                    1,
                    season,
                    date_s,
                    n + 1,
                    playoff,
                    away,
                    away,
                    ap,
                    1500,
                    1495,
                    50,
                    home,
                    home,
                    hp,
                    1500,
                    1505,
                    "A",
                    res_a,
                    round(1 - fc, 6),
                    "",
                ]
            )
    _write(dest / "basketball" / "nbaallelo.csv", header, rows)


def hockey(dest: Path, rnd: random.Random) -> None:
    header = [
        "game_id",
        "season_full",
        "game_type",
        "game_date",
        "home_team_abbr",
        "away_team_abbr",
        "home_score",
        "away_score",
        "game_state",
        "venue",
        "season",
    ]
    teams = ["AAA", "BBB", "CCC", "DDD", "EEE"]
    rows = []
    for season in (2023, 2024):
        d = date(season - 1, 10, 10)
        for n in range(40):
            home, away = rnd.sample(teams, 2)
            hs, as_ = rnd.randint(0, 6), rnd.randint(0, 6)
            if hs == as_:
                hs += 1
            gd = d + timedelta(days=n * 2)
            rows.append(
                [
                    f"{season}02{n:04d}",
                    f"{season - 1}{season}",
                    "P" if n >= 36 else "R",
                    f"{gd:%Y-%m-%d}",
                    home,
                    away,
                    hs,
                    as_,
                    "OFF",
                    "Synthetic Arena",
                    season,
                ]
            )
    rows.append(
        ["2025020001", "20242025", "R", "2025-10-10", "AAA", "BBB", "", "", "FUT", "Synthetic Arena", 2025]
    )
    _write(dest / "hockey" / "nhl_schedule_master.csv", header, rows)


def f1(dest: Path, rnd: random.Random) -> None:
    folder = dest / "f1"
    drivers = [
        (f"driver_{i}", f"Driver{i}", f"Synthetic{i}", f"199{i % 9}-05-1{i % 9}", "Synthetica")
        for i in range(8)
    ]
    _write(
        folder / "drivers.csv",
        ["driver_id", "given_name", "family_name", "date_of_birth", "nationality"],
        [list(d) for d in drivers],
    )
    cons = [
        ("team_a", "Team A", "Synthetica"),
        ("team_b", "Team B", "Synthetica"),
        ("team_c", "Team C", "Synthetica"),
    ]
    _write(folder / "constructors.csv", ["constructor_id", "name", "nationality"], [list(c) for c in cons])
    races, results, standings = [], [], []
    for season in (2023, 2024):
        points_total = {d[0]: 0 for d in drivers}
        wins = {d[0]: 0 for d in drivers}
        for rd in range(1, 7):
            rdate = f"{season}-0{rd + 2}-1{rd}"
            races.append(
                [season, rd, f"Synthetic Grand Prix {rd}", f"circuit_{rd}", "Town", "Synthetica", rdate]
            )
            order = [d[0] for d in drivers]
            rnd.shuffle(order)
            for pos, did in enumerate(order, start=1):
                pts = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10}.get(pos, 0)
                points_total[did] += pts
                wins[did] += 1 if pos == 1 else 0
                finished = pos <= 6
                grid = pos if rnd.random() < 0.5 else rnd.randint(1, 8)
                results.append(
                    [
                        season,
                        rd,
                        rdate,
                        did,
                        cons[int(did[-1]) % 3][0],
                        grid,
                        pos,
                        str(pos) if finished else "R",
                        pts,
                        55 if finished else 20,
                        "Finished" if finished else "Engine",
                        5400000 + pos * 1000 if finished else "",
                        pos if pos < 4 else "",
                    ]
                )
        ranked = sorted(points_total, key=lambda k: (-points_total[k], k))
        for pos, did in enumerate(ranked, start=1):
            standings.append([season, 6, pos, points_total[did], wins[did], did, cons[int(did[-1]) % 3][0]])
    _write(
        folder / "races.csv",
        ["season", "round", "race_name", "circuit_id", "locality", "country", "race_date"],
        races,
    )
    _write(
        folder / "results.csv",
        [
            "season",
            "round",
            "race_date",
            "driver_id",
            "constructor_id",
            "grid",
            "position",
            "position_text",
            "points",
            "laps",
            "status",
            "time_millis",
            "fastest_lap_rank",
        ],
        results,
    )
    _write(
        folder / "driver_standings.csv",
        ["season", "round", "position", "points", "wins", "driver_id", "constructor_id"],
        standings,
    )


def cricket(dest: Path, rnd: random.Random) -> None:
    from .cricket import INNINGS_COLUMNS, MATCH_COLUMNS, parse_match

    folder = dest / "cricket"
    teams = ["Alpha XI", "Beta XI", "Gamma XI"]
    matches, innings = [], []
    for i in range(36):
        t1, t2 = rnd.sample(teams, 2)
        fmt, overs = [("T20", 20), ("ODI", 50), ("Test", None)][i % 3]
        winner = rnd.choice([t1, t2])
        doc = {
            "info": {
                "balls_per_over": 6,
                "dates": [f"{2022 + i % 3}-0{1 + i % 9}-10"],
                "gender": "male",
                "match_type": fmt,
                "outcome": {"winner": winner, "by": {"runs": rnd.randint(1, 80)}},
                "overs": overs,
                "season": str(2022 + i % 3),
                "team_type": "international",
                "teams": [t1, t2],
                "toss": {"decision": "bat", "winner": rnd.choice([t1, t2])},
                "venue": "Synthetic Ground",
                "event": {"name": "Synthetic Series"},
            },
            "innings": [
                {
                    "team": t,
                    "overs": [
                        {
                            "over": o,
                            "deliveries": [
                                {
                                    "runs": {"batter": 1, "extras": 0, "total": 1},
                                    **({"wickets": [{"kind": "bowled"}]} if o % 7 == 0 and b == 0 else {}),
                                }
                                for b in range(6)
                            ],
                        }
                        for o in range(overs or 20)
                    ],
                }
                for t in (t1, t2)
            ],
        }
        m, inn = parse_match(f"synth{i:03d}", json.loads(json.dumps(doc)))
        matches.append(m)
        innings.extend(inn)
    _write(folder / "matches.csv", MATCH_COLUMNS, matches)
    _write(folder / "innings.csv", INNINGS_COLUMNS, innings)


def generate_all(dest: Path, rnd: random.Random) -> None:
    tennis_tour(dest, rnd)
    nfl_players(dest, rnd)
    baseball_lahman(dest, rnd)
    basketball(dest, rnd)
    hockey(dest, rnd)
    f1(dest, rnd)
    cricket(dest, rnd)
