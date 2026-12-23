"""Basketball: historical NBA games with Elo ratings (FiveThirtyEight, 1946 to 2015).

Source:  https://github.com/fivethirtyeight/data/tree/master/nba-elo
Licence: CC BY 4.0 ("Unless otherwise noted, our data sets are available under the
         Creative Commons Attribution 4.0 International License", README of the repository).
Credit:  game information originates from Basketball-Reference.com (stated in the dataset README).
Note:    FiveThirtyEight stopped updating sports data in June 2023; the file stops after the
         2014-15 season. One row per team and game (each game appears twice, `_iscopy` marks
         the second row).
"""

from __future__ import annotations

from pathlib import Path

from . import common

SPORT = "basketball"
SCHEMA = "raw_basketball"
URL = "https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-elo/nbaallelo.csv"
FILE = "nbaallelo.csv"


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    common.download(URL, dest / FILE, common.make_session())
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    return common.load_csv(conn, SCHEMA, "nba_elo_games", src / FILE, source_file=FILE)
