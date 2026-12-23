"""American football: nflverse (schedules and teams, GitHub releases).

Source:  https://github.com/nflverse/nflverse-data/releases
License: CC BY 4.0 (LICENSE.md of the nflverse-data repository). Attribution required.
"""

from __future__ import annotations

from pathlib import Path

from . import common

SPORT = "nfl"
SCHEMA = "raw_nfl"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"

# (table, file name, release tag)
FILES = [
    ("games", "games.csv", "schedules"),
    ("teams", "teams_colors_logos.csv", "teams"),
]


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    session = common.make_session()
    for _table, name, tag in FILES:
        common.download(f"{BASE_URL}{tag}/{name}", dest / name, session)
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = 0
    for table, name, _tag in FILES:
        total += common.load_csv(conn, SCHEMA, table, src / name, source_file=name)
    return total
