"""Formula 1: Jolpica F1 API (successor of Ergast), results since 1950.

Source:  https://api.jolpi.ca/ergast/f1/ (https://github.com/jolpica/jolpica-f1)
Licence: data CC BY-NC-SA 4.0 (TERMS.md of the project), API code Apache-2.0.
         Non-commercial use only, credit required, share-alike.
Limits:  4 requests per second and 500 per hour without a token. The full load needs
         about 330 requests: this module waits F1_PAUSE_S seconds (default 2) between calls,
         waits on HTTP 429 and caches every page on disk, so an interrupted run resumes
         where it stopped without calling the API again.
"""

from __future__ import annotations

import csv
import json
import logging
import os
import time
from datetime import date
from pathlib import Path

import requests

from . import common

log = logging.getLogger("ingestion")

SPORT = "f1"
SCHEMA = "raw_f1"
API = os.environ.get("F1_API_URL", "https://api.jolpi.ca/ergast/f1")
PAGE = 100  # the API silently caps `limit` at 100
FIRST_YEAR = 1950


def pause() -> float:
    return float(os.environ.get("F1_PAUSE_S", "2.0"))


def seasons() -> list[int]:
    first = int(os.environ.get("F1_FROM_YEAR", FIRST_YEAR))
    return list(range(max(first, FIRST_YEAR), date.today().year + 1))


def is_volatile(key: str, today: date | None = None) -> bool:
    """True for pages that still change: the current and previous seasons, the driver / constructor lists.

    Older seasons are final, so their cached pages are reused for ever. Reading a cached page of
    the current season would freeze it at the first load (and `_loaded_at` would still look fresh).
    The previous season stays volatile too: on 1 January a season cached in September would
    otherwise stay incomplete for good.
    """
    today = today or date.today()
    return key in ("drivers", "constructors") or key.endswith((f"_{today.year}", f"_{today.year - 1}"))


def get_json(session: requests.Session, cache: Path, key: str, path: str, offset: int = 0) -> dict:
    """One API page, cached on disk (except volatile pages). Waits and retries on HTTP 429."""
    cached = cache / f"{key}_{offset}.json"
    if cached.exists() and not is_volatile(key):
        return json.loads(cached.read_text())
    url = f"{API}/{path}.json"
    for attempt in range(8):
        resp = session.get(url, params={"limit": PAGE, "offset": offset}, timeout=common.TIMEOUT_S)
        if resp.status_code == 429:
            wait = float(resp.headers.get("Retry-After", 0)) or min(60 * (attempt + 1), 600)
            log.warning("rate limited, waiting %.0f s", wait)
            time.sleep(wait)
            continue
        resp.raise_for_status()
        cache.mkdir(parents=True, exist_ok=True)
        cached.write_text(resp.text)
        time.sleep(pause())
        return resp.json()
    raise RuntimeError(f"Jolpica API still rate limiting after 8 attempts: {path}")


def pages(session: requests.Session, cache: Path, key: str, path: str):
    """Yield every page of a paginated endpoint."""
    offset = 0
    while True:
        doc = get_json(session, cache, key, path, offset)
        yield doc["MRData"]
        total = int(doc["MRData"]["total"])
        offset += PAGE
        if offset >= total:
            return


def _races_rows(mr: dict) -> list[list]:
    rows = []
    for race in mr["RaceTable"]["Races"]:
        circuit = race.get("Circuit", {})
        loc = circuit.get("Location", {})
        rows.append(
            [
                race["season"],
                race["round"],
                race.get("raceName"),
                circuit.get("circuitId"),
                loc.get("locality"),
                loc.get("country"),
                race.get("date"),
            ]
        )
    return rows


def _results_rows(mr: dict) -> list[list]:
    rows = []
    for race in mr["RaceTable"]["Races"]:
        for res in race.get("Results", []):
            rows.append(
                [
                    race["season"],
                    race["round"],
                    race.get("date"),
                    res["Driver"]["driverId"],
                    res["Constructor"]["constructorId"],
                    res.get("grid"),
                    res.get("position"),
                    res.get("positionText"),
                    res.get("points"),
                    res.get("laps"),
                    res.get("status"),
                    (res.get("Time") or {}).get("millis"),
                    (res.get("FastestLap") or {}).get("rank"),
                ]
            )
    return rows


def _drivers_rows(mr: dict) -> list[list]:
    return [
        [d["driverId"], d.get("givenName"), d.get("familyName"), d.get("dateOfBirth"), d.get("nationality")]
        for d in mr["DriverTable"]["Drivers"]
    ]


def _constructors_rows(mr: dict) -> list[list]:
    return [
        [c["constructorId"], c.get("name"), c.get("nationality")]
        for c in mr["ConstructorTable"]["Constructors"]
    ]


def _standings_rows(mr: dict) -> list[list]:
    rows = []
    for lst in mr["StandingsTable"]["StandingsLists"]:
        for st in lst["DriverStandings"]:
            cons = (st.get("Constructors") or [{}])[0]
            rows.append(
                [
                    lst["season"],
                    lst["round"],
                    st.get("position"),
                    st.get("points"),
                    st.get("wins"),
                    st["Driver"]["driverId"],
                    cons.get("constructorId"),
                ]
            )
    return rows


# name -> (header, API path template, per-season?, row extractor)
DATASETS = {
    "races": (
        ["season", "round", "race_name", "circuit_id", "locality", "country", "race_date"],
        "{season}/races",
        True,
        _races_rows,
    ),
    "results": (
        [
            "season",
            "round",
            "race_date",
            "driver_id",
            "constructor_id",
            "grid",
            "position",
            "position_text",
            "points",
            "laps",
            "status",
            "time_millis",
            "fastest_lap_rank",
        ],
        "{season}/results",
        True,
        _results_rows,
    ),
    "driver_standings": (
        ["season", "round", "position", "points", "wins", "driver_id", "constructor_id"],
        "{season}/driverStandings",
        True,
        _standings_rows,
    ),
    "drivers": (
        ["driver_id", "given_name", "family_name", "date_of_birth", "nationality"],
        "drivers",
        False,
        _drivers_rows,
    ),
    "constructors": (["constructor_id", "name", "nationality"], "constructors", False, _constructors_rows),
}


def download(dest: Path | None = None) -> Path:
    dest = dest or common.data_dir() / SPORT
    dest.mkdir(parents=True, exist_ok=True)
    cache = dest / "pages"
    session = common.make_session()
    for name, (header, template, per_season, extract) in DATASETS.items():
        with open(dest / f"{name}.csv", "w", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(header)
            targets = (
                [(f"{name}_{y}", template.format(season=y)) for y in seasons()]
                if per_season
                else [(name, template)]
            )
            for key, path in targets:
                for mr in pages(session, cache, key, path):
                    writer.writerows(extract(mr))
        log.info("f1: %s written", name)
    return dest


def load(conn, src: Path | None = None) -> int:
    src = src or common.data_dir() / SPORT
    total = 0
    for name in DATASETS:
        total += common.load_csv(conn, SCHEMA, name, src / f"{name}.csv", source_file=f"{name}.csv")
    return total
