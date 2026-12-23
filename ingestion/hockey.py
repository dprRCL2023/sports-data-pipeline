"""Ice hockey: NHL schedule and scores, 2010-11 on (SportsDataverse compilation).

Source:  https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nhl_schedules
Licence: CC BY 4.0 for the compilation (LICENSE of the repository). Suggested credit:
         "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0."
CAUTION: the upstream source is the public NHL API. The same repository states, for its
         play-by-play releases, that "the provider's own terms apply" and that the CC BY
         licence covers only the SportsDataverse compilation work. This module is therefore
         flagged for a decision (see docs/SOURCES_PHASE2.md): it is non-commercial and loads
         only the schedule and final scores, never play-by-play.
"""

from __future__ import annotations

from pathlib import Path

from . import common

SPORT = "hockey"
SCHEMA = "raw_hockey"
URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nhl_schedules/nhl_schedule_master.csv"
FILE = "nhl_schedule_master.csv"


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    common.download(URL, dest / FILE, common.make_session())
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    return common.load_csv(conn, SCHEMA, "nhl_schedule", src / FILE, source_file=FILE)
