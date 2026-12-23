"""American football: nflverse (schedules, teams, players, season statistics).

Source:  https://github.com/nflverse/nflverse-data/releases
License: CC BY 4.0 (LICENSE.md of the nflverse-data repository). Attribution required.

Files: schedules/games.csv (every game since 1999), teams/teams_colors_logos.csv,
players/players.csv (birth dates, positions) and stats_player/stats_player_reg_<year>.csv
(regular-season totals per player and season, 1999 on).
"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

import requests

from . import common

SPORT = "nfl"
SCHEMA = "raw_nfl"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"
FIRST_YEAR = 1999

# (table, file name, release tag)
FILES = [
    ("games", "games.csv", "schedules"),
    ("teams", "teams_colors_logos.csv", "teams"),
    ("players", "players.csv", "players"),
]


def stats_years() -> list[int]:
    first = int(os.environ.get("NFL_STATS_FROM_YEAR", FIRST_YEAR))
    return list(range(max(first, FIRST_YEAR), date.today().year + 1))


def stats_files() -> list[tuple[str, str, str]]:
    return [("player_season_stats", f"stats_player_reg_{y}.csv", "stats_player") for y in stats_years()]


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    session = common.make_session()
    for _table, name, tag in FILES:
        common.download(f"{BASE_URL}{tag}/{name}", dest / name, session)
    for _table, name, tag in stats_files():
        try:
            common.download(f"{BASE_URL}{tag}/{name}", dest / name, session)
        except requests.HTTPError as exc:
            is_404 = exc.response is not None and exc.response.status_code == 404
            if is_404 and str(date.today().year) in name:  # current season not published yet
                continue
            raise
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = 0
    for table, name, _tag in FILES:
        path = src / name
        # players.csv is optional (older synthetic folders do not have it)
        if table == "players" and not path.exists():
            continue
        total += common.load_csv(conn, SCHEMA, table, path, source_file=name)
    for table, name, _tag in stats_files():
        path = src / name
        if path.exists():
            total += common.load_csv(conn, SCHEMA, table, path, source_file=name)
    return total
