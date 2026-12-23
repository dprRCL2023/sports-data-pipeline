"""Tiny SYNTHETIC datasets in the exact file formats of the three sources.

Used by the CI and by the unit tests: no real data is ever committed, and no
network call is needed. All names are invented. The files include a few
deliberate defects (a malformed row, a duplicate) so that the dbt cleaning and
the data-quality tests have something to prove.

    python -m ingestion.synthetic out/        # writes out/<sport>/...
"""

from __future__ import annotations

import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path

from . import synthetic_more

SEED = 20261223
SURFACES = ["Hard", "Clay", "Grass"]


def _tennis(dest: Path, rnd: random.Random) -> None:
    folder = dest / "tennis"
    folder.mkdir(parents=True, exist_ok=True)
    header = [
        "match_id", "Player 1", "Player 2", "Pl 1 hand", "Pl 2 hand", "Date", "Tournament",
        "Round", "Time", "Court", "Surface", "Umpire", "Best of", "Final TB?", "Charted by",
    ]  # fmt: skip
    stats_header = [
        "match_id", "player", "set", "serve_pts", "aces", "dfs", "first_in", "first_won",
        "second_in", "second_won", "bk_pts", "bp_saved", "return_pts", "return_pts_won",
        "winners", "winners_fh", "winners_bh", "unforced", "unforced_fh", "unforced_bh",
    ]  # fmt: skip
    for gender, code, players in (
        ("m", "M", ["Alex Test", "Boris Demo", "Carlos Sample", "Dmitri Fake", "Emil Mock"]),
        ("w", "W", ["Alma Test", "Bianca Demo", "Chloe Sample", "Dana Fake", "Elsa Mock"]),
    ):
        matches, stats = [], []
        start = date(2022, 1, 15)
        for i in range(30):
            d = start + timedelta(days=i * 31)
            p1, p2 = rnd.sample(players, 2)
            surface = SURFACES[i % 3]
            mid = f"{d:%Y%m%d}-{code}-Synthetic_Open-F-{p1.replace(' ', '_')}-{p2.replace(' ', '_')}"
            matches.append(
                [mid, p1, p2, "R", "L", f"{d:%Y%m%d}", "Synthetic Open", "F", "", "", surface, "", "3", "1", "tester"]
            )
            for who in (p1, p2):
                serve = rnd.randint(60, 120)
                first_in = int(serve * 0.6)
                stats.append(
                    [mid, who, "Total", serve, rnd.randint(0, 12), rnd.randint(0, 5), first_in,
                     int(first_in * 0.7), serve - first_in, int((serve - first_in) * 0.5), 5, 3,
                     rnd.randint(60, 120), rnd.randint(20, 60), 20, 12, 8, 25, 12, 13]
                )  # fmt: skip
        # Defect 1: a duplicated, truncated row (as seen in the real source).
        matches.append([matches[0][0], "R", "R", "RR", "3", "1", "", "", "", "", "", "", "", "", ""])
        # Defect 2: a row with shifted columns (date is not a date).
        matches.append(["99999999-X-Broken-Row", "Zed Broken", "R", "not-a-date", "Broken", "3", "1", "", "", "", "", "", "", "", ""])
        with open(folder / f"charting-{gender}-matches.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(matches)
        with open(folder / f"charting-{gender}-stats-Overview.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(stats_header)
            w.writerows(stats)


def _nfl(dest: Path, rnd: random.Random) -> None:
    folder = dest / "nfl"
    folder.mkdir(parents=True, exist_ok=True)
    teams = [("AAA", "Alpha Town Atoms", "AFC", "AFC East"), ("BBB", "Beta City Bytes", "AFC", "AFC East"),
             ("CCC", "Gamma Bay Gears", "NFC", "NFC West"), ("DDD", "Delta Falls Drones", "NFC", "NFC West"),
             ("EEE", "Epsilon Ridge Echoes", "AFC", "AFC West"), ("FFF", "Zeta Harbor Zephyrs", "NFC", "NFC East")]  # fmt: skip
    with open(folder / "teams_colors_logos.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["team_abbr", "team_name", "team_id", "team_nick", "team_conf", "team_division"])
        for i, (abbr, name, conf, div) in enumerate(teams):
            w.writerow([abbr, name, f"{i:04d}", name.split()[-1], conf, div])
    header = [
        "game_id", "season", "game_type", "week", "gameday", "weekday", "gametime", "away_team",
        "away_score", "home_team", "home_score", "location", "result", "total", "overtime", "stadium",
        "spread_line",
    ]  # fmt: skip
    rows = []
    for season in (2023, 2024):
        week = 0
        day = date(season, 9, 10)
        for rnd_i in range(3):
            order = [t[0] for t in teams]
            rnd.shuffle(order)
            for k in range(0, 6, 2):
                week_no = rnd_i + 1
                away, home = order[k], order[k + 1]
                a, h = rnd.randint(3, 40), rnd.randint(3, 40)
                ot = 1 if a == h else 0
                gd = day + timedelta(days=7 * rnd_i)
                rows.append([f"{season}_{week_no:02d}_{away}_{home}", season, "REG", week_no, f"{gd:%Y-%m-%d}",
                             gd.strftime("%A"), "13:00", away, a, home, h, "Home", h - a, a + h, ot, "Synthetic Stadium", rnd.choice([-3.5, 3.0, 7.0])])  # fmt: skip
            week += 1
        rows.append([f"{season}_21_{teams[0][0]}_{teams[1][0]}", season, "SB", 21, f"{season + 1}-02-10", "Sunday",
                     "18:30", teams[0][0], 24, teams[1][0], 27, "Neutral", 3, 51, 0, "Synthetic Dome", 2.5])  # fmt: skip
        # Future game without a score (as in the real schedule).
        rows.append([f"{season}_22_{teams[2][0]}_{teams[3][0]}", season, "REG", 22, f"{season + 1}-03-01", "Sunday",
                     "13:00", teams[2][0], "", teams[3][0], "", "Home", "", "", "", "Synthetic Stadium", ""])  # fmt: skip
    with open(folder / "games.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def _baseball(dest: Path, rnd: random.Random) -> None:
    folder = dest / "baseball"
    folder.mkdir(parents=True, exist_ok=True)
    teams = [("AAA", "AL"), ("BBB", "AL"), ("CCC", "NL"), ("DDD", "NL")]
    for season in (2023, 2024):
        rows = []
        d = date(season, 4, 1)
        for n in range(40):
            v, h = rnd.sample(teams, 2)
            vs, hs = rnd.randint(0, 9), rnd.randint(0, 9)
            if vs == hs:
                hs += 1
            gd = d + timedelta(days=n)
            rows.append([f"{gd:%Y%m%d}", "0", gd.strftime("%a"), v[0], v[1], n + 1, h[0], h[1], n + 1, vs, hs,
                         54, rnd.choice("DN"), "", "", "", "SYN01", rnd.randint(8000, 40000),
                         rnd.randint(120, 200), "000000000", "00000000x", "extra", "fields"])  # fmt: skip
        with open(folder / f"GL{season}.TXT", "w", newline="") as fh:
            csv.writer(fh, quoting=csv.QUOTE_ALL).writerows(rows)


def generate(dest: Path) -> Path:
    rnd = random.Random(SEED)
    _tennis(dest, rnd)
    _nfl(dest, rnd)
    _baseball(dest, rnd)
    synthetic_more.generate_all(dest, rnd)
    return dest


if __name__ == "__main__":
    out = generate(Path(sys.argv[1] if len(sys.argv) > 1 else "data/synthetic"))
    print(f"synthetic data written to {out}")
