"""Baseball: Retrosheet game logs (one zip per season).

Source:  https://www.retrosheet.org/gamelogs/index.html
License: free use, including commercial, provided this notice appears prominently:
         "The information used here was obtained free of charge from and is
         copyrighted by Retrosheet. Interested parties may contact Retrosheet at
         www.retrosheet.org." (https://www.retrosheet.org/notice.txt)
Also loaded: the Lahman Baseball Database (People, Teams, Batting; SABR,
CC BY-SA 3.0) for player ages and career length. The official Lahman download needs a
browser and the Chadwick mirror returns 404, so an unmodified CSV mirror is used.
"""

from __future__ import annotations

import os
import zipfile
from datetime import date
from pathlib import Path

from . import common

SPORT = "baseball"
SCHEMA = "raw_baseball"
URL = "https://www.retrosheet.org/gamelogs/gl{year}.zip"

# First 21 of the 161 fields of the game log (https://www.retrosheet.org/gamelogs/glfields.txt).
COLUMNS = [
    "game_date", "game_number", "day_of_week",
    "visitor_team", "visitor_league", "visitor_game_no",
    "home_team", "home_league", "home_game_no",
    "visitor_score", "home_score", "length_outs", "day_night",
    "completion_info", "forfeit_info", "protest_info", "park_id",
    "attendance", "duration_minutes", "visitor_line_score", "home_line_score",
]  # fmt: skip


FIRST_YEAR = 1871

# Lahman Baseball Database (SABR), CC BY-SA 3.0. SABR only publishes signed browser links, so the
# pipeline reads an unmodified CSV mirror of the official release (override with LAHMAN_URL).
LAHMAN_URL = os.environ.get(
    "LAHMAN_URL", "https://raw.githubusercontent.com/cbwinslow/lahman-database-csv/main/data/"
)
LAHMAN_FILES = [
    ("lahman_people", "People.csv"),
    ("lahman_teams", "Teams.csv"),
    ("lahman_batting", "Batting.csv"),
]


def years() -> list[int]:
    """Seasons to load.

    BASEBALL_YEARS=2023,2024 (explicit list), or BASEBALL_FROM_YEAR=2000 (to the last
    completed season), or by default every season since 1871.
    """
    env = os.environ.get("BASEBALL_YEARS")
    if env:
        return [int(y) for y in env.split(",") if y.strip()]
    first = int(os.environ.get("BASEBALL_FROM_YEAR", FIRST_YEAR))
    return list(range(first, date.today().year))


def _txt_name(year: int) -> str:
    return f"GL{year}.TXT"


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    session = common.make_session()
    for year in years():
        if os.environ.get("RESUME_DOWNLOADS") and (dest / _txt_name(year)).exists():
            continue  # already downloaded by an interrupted run
        zpath = common.download(URL.format(year=year), dest / f"gl{year}.zip", session)
        with zipfile.ZipFile(zpath) as zf:
            # The member name case varies (gl2023.txt); normalise to GL2023.TXT.
            member = next(n for n in zf.namelist() if n.upper() == _txt_name(year))
            (dest / _txt_name(year)).write_bytes(zf.read(member))
        zpath.unlink()
    for _table, name in LAHMAN_FILES:
        common.download(LAHMAN_URL + name, dest / name, session)
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    files = sorted(src.glob("GL*.TXT"))
    if not files:
        raise FileNotFoundError(f"no GL<year>.TXT file in {src}: run the download first")
    total = 0
    for txt in files:
        total += common.load_csv(conn, SCHEMA, "gamelogs", txt, source_file=txt.name, columns=COLUMNS)
    for table, name in LAHMAN_FILES:
        if (src / name).exists():  # optional: slices and synthetic data may not carry Lahman
            total += common.load_csv(conn, SCHEMA, table, src / name, source_file=name)
    return total
