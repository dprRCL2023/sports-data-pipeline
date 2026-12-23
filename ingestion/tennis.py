"""Tennis: Match Charting Project by Jeff Sackmann (Tennis Abstract).

Source:  https://github.com/JeffSackmann/tennis_MatchChartingProject
License: CC BY-NC-SA 4.0 (attribution, non-commercial, share-alike).
Note:    the historical `tennis_atp` repository of the same author no longer
         exists on GitHub (404 when checked on 2026-12-23), so the pipeline uses
         the Match Charting Project, which is still public and licensed.
"""

from __future__ import annotations

from pathlib import Path

from . import common

SPORT = "tennis"
SCHEMA = "raw_tennis"
BASE_URL = "https://raw.githubusercontent.com/JeffSackmann/tennis_MatchChartingProject/master/"

# (table, file name). The file name is also the URL suffix.
FILES = [
    ("charting_matches", "charting-m-matches.csv"),
    ("charting_matches", "charting-w-matches.csv"),
    ("charting_stats_overview", "charting-m-stats-Overview.csv"),
    ("charting_stats_overview", "charting-w-stats-Overview.csv"),
]


def download(dest: Path | None = None) -> Path:
    dest = (dest or common.data_dir() / SPORT)
    session = common.make_session()
    for _table, name in FILES:
        common.download(BASE_URL + name, dest / name, session)
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = 0
    for table, name in FILES:
        total += common.load_csv(conn, SCHEMA, table, src / name, source_file=name)
    return total
