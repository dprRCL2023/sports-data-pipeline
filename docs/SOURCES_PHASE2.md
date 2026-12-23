# Phase 2 sources: size, licence, attribution

Measured on 2026-12-23. Sizes are real: download sizes come from the servers (`Content-Length` or the
GitHub release API), row counts and database sizes come from the PostgreSQL warehouse that was loaded
for this work. Licences were read in the source repositories or on the source websites the same day
(links in the last column). This is not legal advice: the project is a **non-commercial showcase** and
never redistributes raw data (it only downloads on the machine of whoever runs it, and the web
application only shows aggregates).

Machine used for the measures: 3.8 GB RAM, 2 GB swap, about 6 GB of free disk. Cap for the loaded data:
3 GB. Final footprint of everything loaded: see the last section.

## Loaded

| Sport | Source and files | Download size (full set) | Loaded here | Warehouse size | Licence | Attribution to show |
|---|---|---:|---|---:|---|---|
| Tennis, tour | Sackmann `atp_matches_YYYY` 1968-2026, `wta_matches_YYYY` 1968-2026, `atp_matches_qual_chall_YYYY` 1978-2026, `atp_players`, `wta_players` (read from an unmodified archive: the original repositories `tennis_atp` and `tennis_wta` return 404 on GitHub since about September 2026) | ATP main 36.9 MB (59 files), WTA main 29.6 MB (59), ATP Challenger and qualifying 45.6 MB (49), players 4.9 MB: **117 MB** | all of it: 602,042 matches and 137,483 players | 178 MB (with the charting tables) | CC BY-NC-SA 4.0 | "Data: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0" ([archive licence](https://github.com/Aneeshers/tennis-sackmann-archive/blob/main/LICENSE)) |
| Tennis, charting | Match Charting Project: 2 match files, 2 statistics overview files | 12.3 MB | all of it: 12,439 matches, 89,294 statistic rows | included above | CC BY-NC-SA 4.0 | same as above |
| American football | nflverse `schedules/games.csv`, `teams`, `players/players.csv`, `stats_player_reg_<year>.csv` 1999-2026 | games 2.2 MB, players 7.7 MB, season stats 22.3 MB (28 files): **32 MB** | all of it: 7,548 games, 26,513 players, 51,432 player-seasons | 38 MB | CC BY 4.0 | "nflverse (https://nflverse.com), CC BY 4.0" ([licence](https://github.com/nflverse/nflverse-data/blob/master/LICENSE.md)) |
| Baseball, game logs | Retrosheet `gl<year>.zip` | see the note below | **1871-1965 and 2023-2025: 110,745 games** (98 seasons) | 44 MB (with Lahman) | free use with notice | Retrosheet notice, [notice.txt](https://www.retrosheet.org/notice.txt) |
| Baseball, players | Lahman Baseball Database (People, Teams, Batting), unmodified CSV mirror | 11.9 MB of the 42.2 MB release | all of it: 24,270 people, 3,614 team-seasons, 128,598 batting lines (1871-2025) | included above | CC BY-SA 3.0 | "Lahman Baseball Database, copyright 1996-2025 SABR (donated by Sean Lahman), CC BY-SA 3.0" (readme2025.txt) |
| Basketball | FiveThirtyEight `nba-elo/nbaallelo.csv` (NBA and ABA, 1946-47 to 2014-15) | 18.2 MB | all of it: 126,314 rows = 63,157 games | 25 MB | CC BY 4.0 for the compilation | "FiveThirtyEight, CC BY 4.0; game information from Basketball-Reference.com" |
| Ice hockey | SportsDataverse `nhl_schedules/nhl_schedule_master.csv` (2010-11 to 2026-27, schedule and final scores only) | 7.4 MB | all of it: 23,240 games (22,496 played) | 9.4 MB | CC BY 4.0 for the compilation; **upstream NHL terms apply** | "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0" |
| Formula 1 | Jolpica F1 API: races, results, driver standings, drivers, constructors, 1950-2026 | about 450 API calls (the API allows 500 per hour and 4 per second; pages cached on disk) | all of it: 1,172 races, 26,379 results, 3,131 standings, 886 drivers, 214 constructors | 3.9 MB | CC BY-NC-SA 4.0 | "F1 data: Jolpica F1, CC BY-NC-SA 4.0" ([TERMS.md](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md)) |
| Cricket | Cricsheet `all_json.zip`, reduced while reading to one row per match and per innings | 151.4 MB (23,661 matches) | all of it: 23,661 matches, 52,328 innings | 22 MB | Open Data Commons Attribution 1.0 | "Cricsheet (https://cricsheet.org), ODC-By 1.0; ball-by-ball detail reduced to totals" ([licensing](https://cricsheet.org/licensing/)) |

Total loaded: **338 MB** in PostgreSQL (all `raw_*` tables), plus marts and analyses of about 9 MB.

### Retrosheet: what is missing and why

Retrosheet answered normally for the first 95 seasons, then `www.retrosheet.org` stopped answering from this
server (connection timeouts on every URL, with or without TLS, from 15:39 UTC on 2026-12-23; the other
sources kept working). The download was not retried aggressively and no workaround was attempted.
Seasons 1966-2022 are therefore **not loaded here**; seasons 1871-1965 and 2023-2025 are. Measured size of the loaded
files: 105.5 MB for 98 seasons (1.3 MB for 1960, 2.7 MB for 2025). The 57 missing seasons are estimated at about
115 MB. To load everything on a PC: leave `BASEBALL_FROM_YEAR` unset (default 1871) and run the DAG
`sports_baseball`, or `RESUME_DOWNLOADS=1 python -m ingestion.run all baseball`.

## Not loaded: too big for this server (all of it works on a PC)

| Set | Size | Why not here | How to load it |
|---|---:|---|---|
| Sackmann Futures (ATP) and ITF (WTA) match files | 96.8 MB + 114.6 MB | about 190 bytes per match in the files already loaded, so roughly 1.1 million more matches; not needed for the analyses | add the file patterns to `tennis.tour_files()` |
| Sackmann weekly rankings (ATP and WTA, 1973-2026) | 78.3 MB + 53.3 MB | about 5.6 million rows (count published by Open Tennis Data for the same files) | same |
| nflverse play by play, 28 seasons | 2.49 GB of CSV (492 MB compressed) | exceeds the 3 GB cap on its own | new module on the pattern of `nfl.py`, one file per season |
| nflverse weekly player statistics | 217 MB | not needed (the season totals are loaded) | `stats_player_week_<year>.csv` |
| Cricsheet ball-by-ball detail | several million deliveries | only totals are kept, by design | read the JSON in `cricket.parse_match` and keep the deliveries |
| Jolpica laps, pit stops, qualifying | thousands of extra API calls | rate limit: 500 calls per hour | new endpoints in `f1.DATASETS` |

## Looked at and not loaded: licence not clear or terms not compatible

| Candidate | Finding on 2026-12-23 | Decision |
|---|---|---|
| Sackmann `tennis_atp`, `tennis_wta`, `tennis_slam_pointbypoint` | repositories removed from GitHub (404) | read through the archive above, which keeps the author's licence |
| Lahman via `chadwickbureau/baseballdatabank` | 404; the official download is a browser-only link | unmodified CSV mirror used instead (licence text read in the mirror and in `readme2025.txt`) |
| FiveThirtyEight `nhl_elo.csv`, `mlb_elo.csv`, `nfl_elo.csv` | the data files live on `projects.fivethirtyeight.com`, which now returns an ABC News web page instead of CSV | not usable |
| NBA statistics API (`nba_api`) | unofficial endpoints, terms of use not open | not used |
| hoopR / sportsdataverse basketball data | `hoopR-data` archived since 2023 and has no licence file | not used |
| NHL play-by-play (`source_nhl_pbp`) | the repository states that the provider's own terms apply | not loaded (the schedule and scores are loaded, flagged) |
| Kaggle "NHL Games Database" (CC BY 4.0) | needs a Kaggle login, scraped upstream | not used |
| Rugby union: `transientlunatic/Rugby-Data`, `zwelitunyiswa/rugby_data`, `rugbyarchive` | no licence file ("No archive-wide reuse licence" on the last one) | not used |
| `opensport/rugby.db`, `opensport/hockey.db` | public domain, but a few fixtures only (rugby: World Cup 2015) | too small to be worth a module |
| Cycling (Tour de France): `alastairrushworth/tdf`, TidyTuesday `tdf_winners`, Kaggle copies | no licence on the package; derived copies | not used; ProCyclingStats must not be scraped |
| Chess (Lichess open database, CC0) | clear licence, but a month of games is several GB | candidate for phase 3, see "To decide" in the pull request |

## About the hockey source

The compilation is under CC BY 4.0, but it is built from the public NHL API and the same repository says,
for its play-by-play releases, that "the provider's own terms apply" and that the licence covers only the
SportsDataverse compilation work. The pipeline loads only the schedule and final scores (facts), keeps the
module separate (`ingestion/hockey.py`, DAG `sports_hockey`, tag `hockey`) and shows the caveat in the
application. It can be removed by deleting that module and its models. **Decision for the owner.**

## Footprint of the full phase-2 load on this server

Measured with `df` and `free`: see the pull request description (before and after).
