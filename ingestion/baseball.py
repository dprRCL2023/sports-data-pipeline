"""Baseball: Retrosheet game logs (one zip per season).

Source:  https://www.retrosheet.org/gamelogs/index.html
License: free use, including commercial, provided this notice appears prominently:
         "The information used here was obtained free of charge from and is
         copyrighted by Retrosheet. Interested parties may contact Retrosheet at
         www.retrosheet.org." (https://www.retrosheet.org/notice.txt)
Lahman was considered first but its GitHub mirror (chadwickbureau/baseballdatabank)
returns 404 and the official download needs a browser, so Retrosheet replaces it.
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


def years() -> list[int]:
    """Seasons to load: BASEBALL_YEARS=2023,2024 or the 3 last completed seasons."""
    env = os.environ.get("BASEBALL_YEARS")
    if env:
        return [int(y) for y in env.split(",") if y.strip()]
    last = date.today().year - 1
    return [last - 2, last - 1, last]


def _txt_name(year: int) -> str:
    return f"GL{year}.TXT"


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    session = common.make_session()
    for year in years():
        zpath = common.download(URL.format(year=year), dest / f"gl{year}.zip", session)
        with zipfile.ZipFile(zpath) as zf:
            # The member name case varies (gl2023.txt); normalise to GL2023.TXT.
            member = next(n for n in zf.namelist() if n.upper() == _txt_name(year))
            (dest / _txt_name(year)).write_bytes(zf.read(member))
        zpath.unlink()
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    files = sorted(src.glob("GL*.TXT"))
    if not files:
        raise FileNotFoundError(f"no GL<year>.TXT file in {src}: run the download first")
    total = 0
    for txt in files:
        total += common.load_csv(conn, SCHEMA, "gamelogs", txt, source_file=txt.name, columns=COLUMNS)
    return total
