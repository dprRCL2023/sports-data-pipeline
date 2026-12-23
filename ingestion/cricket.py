"""Cricket: Cricsheet ball-by-ball data, reduced to one row per match and per innings.

Source:  https://cricsheet.org/downloads/ (`all_json.zip`, about 150 MB, 23 000+ matches)
Licence: Open Data Commons Attribution License v1.0 for the JSON, YAML and CSV data
         (https://cricsheet.org/licensing/). Attribution required, changes indicated.
Change:  the ball-by-ball detail (several million deliveries) is NOT loaded. While the zip
         is read, each delivery is only counted: the pipeline keeps the match header
         (teams, date, venue, toss, result) and per-innings totals (runs, wickets, legal
         balls). That keeps the warehouse small and is stated in NOTICE.md.
"""

from __future__ import annotations

import csv
import json
import logging
import zipfile
from pathlib import Path

from . import common

log = logging.getLogger("ingestion")

SPORT = "cricket"
SCHEMA = "raw_cricket"
URL = "https://cricsheet.org/downloads/all_json.zip"
ZIP_NAME = "all_json.zip"

MATCH_COLUMNS = [
    "match_id",
    "start_date",
    "season",
    "match_type",
    "gender",
    "team_type",
    "team_1",
    "team_2",
    "venue",
    "city",
    "event_name",
    "toss_winner",
    "toss_decision",
    "winner",
    "result",
    "margin_runs",
    "margin_wickets",
    "method",
    "player_of_match",
    "balls_per_over",
    "overs",
]
NOT_DISMISSALS = {"retired hurt", "retired not out"}
INNINGS_COLUMNS = [
    "match_id",
    "innings_no",
    "team",
    "runs",
    "wickets",
    "legal_balls",
    "is_super_over",
    "target_runs",
]


def parse_match(match_id: str, data: dict) -> tuple[list, list[list]]:
    """Reduce one Cricsheet JSON document to (match row, innings rows)."""
    info = data.get("info", {})
    teams = (info.get("teams") or []) + [None, None]
    outcome = info.get("outcome") or {}
    by = outcome.get("by") or {}
    toss = info.get("toss") or {}
    dates = info.get("dates") or [None]
    result = outcome.get("result") or ("win" if outcome.get("winner") else None)
    potm = (info.get("player_of_match") or [None])[0]
    match_row = [
        match_id,
        dates[0],
        info.get("season"),
        info.get("match_type"),
        info.get("gender"),
        info.get("team_type"),
        teams[0],
        teams[1],
        info.get("venue"),
        info.get("city"),
        (info.get("event") or {}).get("name"),
        toss.get("winner"),
        toss.get("decision"),
        outcome.get("winner"),
        result,
        by.get("runs"),
        by.get("wickets"),
        outcome.get("method"),
        potm,
        info.get("balls_per_over"),
        info.get("overs"),
    ]
    innings_rows = []
    for n, inn in enumerate(data.get("innings") or [], start=1):
        runs = wickets = legal = 0
        for over in inn.get("overs") or []:
            for ball in over.get("deliveries") or []:
                runs += (ball.get("runs") or {}).get("total", 0)
                # "retired hurt" and "retired not out" end an innings of a batter, not a dismissal
                # (a data test found 11 "wickets" in 35 innings before this rule)
                wickets += sum(1 for w in ball.get("wickets") or [] if w.get("kind") not in NOT_DISMISSALS)
                extras = ball.get("extras") or {}
                if "wides" not in extras and "noballs" not in extras:
                    legal += 1
        innings_rows.append(
            [
                match_id,
                n,
                inn.get("team"),
                runs,
                wickets,
                legal,
                bool(inn.get("super_over")),
                (inn.get("target") or {}).get("runs"),
            ]
        )
    return match_row, innings_rows


def extract(zip_path: Path, dest: Path) -> tuple[int, int]:
    """Stream the zip once; write matches.csv and innings.csv. Returns (matches, innings)."""
    n_matches = n_innings = 0
    with (
        zipfile.ZipFile(zip_path) as zf,
        open(dest / "matches.csv", "w", newline="") as mf,
        open(dest / "innings.csv", "w", newline="") as inf,
    ):
        mw, iw = csv.writer(mf), csv.writer(inf)
        mw.writerow(MATCH_COLUMNS)
        iw.writerow(INNINGS_COLUMNS)
        for name in sorted(zf.namelist()):
            if not name.endswith(".json"):
                continue
            try:
                data = json.loads(zf.read(name))
            except json.JSONDecodeError:
                log.warning("skipping unreadable file %s", name)
                continue
            match_row, innings_rows = parse_match(Path(name).stem, data)
            mw.writerow(match_row)
            iw.writerows(innings_rows)
            n_matches += 1
            n_innings += len(innings_rows)
    return n_matches, n_innings


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    zpath = common.download(URL, dest / ZIP_NAME, common.make_session())
    n_matches, n_innings = extract(zpath, dest)
    zpath.unlink()  # the 150 MB zip is not needed once reduced
    log.info("cricket: %s matches, %s innings extracted", n_matches, n_innings)
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = common.load_csv(conn, SCHEMA, "matches", src / "matches.csv", source_file="matches.csv")
    total += common.load_csv(conn, SCHEMA, "innings", src / "innings.csv", source_file="innings.csv")
    return total
