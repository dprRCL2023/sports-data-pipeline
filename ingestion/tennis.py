"""Tennis: two sources, both by Jeff Sackmann (Tennis Abstract), both CC BY-NC-SA 4.0.

1. Match Charting Project (crowdsourced, shot by shot; a sample of the circuit)
   https://github.com/JeffSackmann/tennis_MatchChartingProject
2. Tour results (ATP main tour 1968+, WTA main tour 1968+, ATP Challenger and
   qualifying 1978+), match by match with serve statistics, plus player tables.
   The original `tennis_atp` and `tennis_wta` repositories no longer exist on GitHub
   (404 when checked on 2026-12-23). The pipeline reads an unmodified archive of them
   that keeps the author's licence and attribution:
   https://github.com/Aneeshers/tennis-sackmann-archive
   (replaceable with the TENNIS_ARCHIVE_URL environment variable).

Licence of both: CC BY-NC-SA 4.0 (attribution, non-commercial, share-alike).
Not loaded (size, see docs/SOURCES_PHASE2.md): Futures/ITF files (211 MB) and
weekly rankings (131 MB).
"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

import requests

from . import common

SPORT = "tennis"
SCHEMA = "raw_tennis"
BASE_URL = "https://raw.githubusercontent.com/JeffSackmann/tennis_MatchChartingProject/master/"
ARCHIVE_URL = os.environ.get(
    "TENNIS_ARCHIVE_URL", "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/"
)

# (table, file name). The file name is also the URL suffix.
FILES = [
    ("charting_matches", "charting-m-matches.csv"),
    ("charting_matches", "charting-w-matches.csv"),
    ("charting_stats_overview", "charting-m-stats-Overview.csv"),
    ("charting_stats_overview", "charting-w-stats-Overview.csv"),
]

FIRST_YEAR = 1968
CHALLENGER_FIRST_YEAR = 1978


def from_year() -> int:
    """First season of the tour files: TENNIS_FROM_YEAR (default 1968, the whole history)."""
    return int(os.environ.get("TENNIS_FROM_YEAR", FIRST_YEAR))


def tour_files() -> list[tuple[str, str, str]]:
    """(table, local name, path in the archive) of the tour files to load."""
    out = [
        ("tour_players", "atp_players.csv", "atp/atp_players.csv"),
        ("tour_players", "wta_players.csv", "wta/wta_players.csv"),
    ]
    for year in range(max(from_year(), FIRST_YEAR), date.today().year + 1):
        out.append(("tour_matches", f"atp_matches_{year}.csv", f"atp/atp_matches_{year}.csv"))
        out.append(("tour_matches", f"wta_matches_{year}.csv", f"wta/wta_matches_{year}.csv"))
        if year >= CHALLENGER_FIRST_YEAR:
            out.append(
                (
                    "tour_matches",
                    f"atp_matches_qual_chall_{year}.csv",
                    f"atp/atp_matches_qual_chall_{year}.csv",
                )
            )
    return out


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    session = common.make_session()
    for _table, name in FILES:
        common.download(BASE_URL + name, dest / name, session)
    for _table, name, suffix in tour_files():
        try:
            common.download(ARCHIVE_URL + suffix, dest / name, session)
        except requests.HTTPError as exc:
            # The current season may not have a file yet; any other missing file is an error.
            is_404 = exc.response is not None and exc.response.status_code == 404
            if is_404 and str(date.today().year) in name:
                continue
            raise
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = 0
    for table, name in FILES:
        total += common.load_csv(conn, SCHEMA, table, src / name, source_file=name)
    for table, name, _suffix in tour_files():
        path = src / name
        if path.exists():  # optional: slices and synthetic data carry only some files
            total += common.load_csv(conn, SCHEMA, table, path, source_file=name)
    return total
