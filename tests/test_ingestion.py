"""Unit tests that need no database and no network."""

import json

import pytest

from ingestion import baseball, common, cricket, f1, nfl, run, synthetic, tennis
from ingestion.baseball import COLUMNS, years


def test_sanitize_column():
    assert common.sanitize_column("Pl 1 hand") == "pl_1_hand"
    assert common.sanitize_column("Final TB?") == "final_tb"
    assert common.sanitize_column("1st") == "c_1st"
    assert common.sanitize_column("???") == "col"


def test_user_agent_is_honest():
    assert "sports-data-pipeline" in common.USER_AGENT
    assert "bot" in common.USER_AGENT


def test_baseball_years_default_is_every_season(monkeypatch):
    monkeypatch.delenv("BASEBALL_YEARS", raising=False)
    monkeypatch.delenv("BASEBALL_FROM_YEAR", raising=False)
    ys = years()
    assert ys[0] == 1871
    assert ys == sorted(ys)
    assert len(ys) > 150


def test_baseball_from_year_slice(monkeypatch):
    monkeypatch.delenv("BASEBALL_YEARS", raising=False)
    monkeypatch.setenv("BASEBALL_FROM_YEAR", "2020")
    assert years()[0] == 2020


def test_baseball_years_env(monkeypatch):
    monkeypatch.setenv("BASEBALL_YEARS", "2022, 2023")
    assert years() == [2022, 2023]
    assert len(COLUMNS) == 21


def test_baseball_load_fails_on_empty_folder(tmp_path):
    # An empty download folder must be an error, not "0 rows loaded" (the connection is not used).
    with pytest.raises(FileNotFoundError):
        baseball.load(None, tmp_path)


def test_synthetic_is_deterministic(tmp_path):
    a = synthetic.generate(tmp_path / "a")
    b = synthetic.generate(tmp_path / "b")
    for rel in (
        "tennis/charting-m-matches.csv",
        "nfl/games.csv",
        "baseball/GL2023.TXT",
        "tennis/atp_matches_2023.csv",
        "nfl/players.csv",
        "baseball/Batting.csv",
        "basketball/nbaallelo.csv",
        "hockey/nhl_schedule_master.csv",
        "f1/results.csv",
        "cricket/matches.csv",
        "cricket/innings.csv",
    ):
        assert (a / rel).read_text() == (b / rel).read_text()


def test_synthetic_covers_every_sport(tmp_path):
    out = synthetic.generate(tmp_path)
    assert {p.name for p in out.iterdir()} >= set(run.SPORTS)


def _delivery(total=0, extras=None, wickets=None):
    d = {"batter": "A", "bowler": "B", "runs": {"batter": total, "extras": 0, "total": total}}
    if extras:
        d["extras"] = extras
    if wickets:
        d["wickets"] = wickets
    return d


def test_cricket_parse_match_counts_runs_wickets_and_legal_balls():
    doc = {
        "info": {
            "dates": ["2024-06-01"],
            "gender": "male",
            "match_type": "T20",
            "teams": ["X", "Y"],
            "outcome": {"winner": "X", "by": {"runs": 5}},
            "toss": {"winner": "Y", "decision": "bat"},
            "player_of_match": ["P"],
            "season": "2024",
            "overs": 20,
            "balls_per_over": 6,
        },
        "innings": [
            {
                "team": "Y",
                "overs": [
                    {
                        "over": 0,
                        "deliveries": [
                            _delivery(4),
                            _delivery(1, extras={"wides": 1}),  # not a legal ball
                            _delivery(0, wickets=[{"kind": "bowled"}]),
                            _delivery(0, wickets=[{"kind": "retired hurt"}]),  # not a dismissal
                        ],
                    }
                ],
            },
        ],
    }
    match, innings = cricket.parse_match("m1", doc)
    assert dict(zip(cricket.MATCH_COLUMNS, match, strict=True))["winner"] == "X"
    row = dict(zip(cricket.INNINGS_COLUMNS, innings[0], strict=True))
    assert (row["runs"], row["wickets"], row["legal_balls"]) == (5, 1, 3)


def test_cricket_extract_reads_a_zip(tmp_path):
    import zipfile

    zpath = tmp_path / "all_json.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr(
            "1.json", json.dumps({"info": {"dates": ["2020-01-01"], "teams": ["A", "B"]}, "innings": []})
        )
        zf.writestr("README.txt", "ignored")
        zf.writestr("2.json", "{not json")  # unreadable file: skipped, not fatal
    assert cricket.extract(zpath, tmp_path) == (1, 0)


def test_f1_extractors_flatten_the_api_shape():
    results = {
        "RaceTable": {
            "Races": [
                {
                    "season": "2024",
                    "round": "1",
                    "date": "2024-03-02",
                    "Results": [
                        {
                            "Driver": {"driverId": "d1"},
                            "Constructor": {"constructorId": "c1"},
                            "grid": "1",
                            "position": "1",
                            "positionText": "1",
                            "points": "25",
                            "laps": "57",
                            "status": "Finished",
                            "Time": {"millis": "5000"},
                            "FastestLap": {"rank": "1"},
                        }
                    ],
                }
            ]
        }
    }
    rows = f1._results_rows(results)
    assert rows == [
        ["2024", "1", "2024-03-02", "d1", "c1", "1", "1", "1", "25", "57", "Finished", "5000", "1"]
    ]
    standings = {
        "StandingsTable": {
            "StandingsLists": [
                {
                    "season": "2024",
                    "round": "24",
                    "DriverStandings": [
                        {
                            "position": "1",
                            "points": "400",
                            "wins": "9",
                            "Driver": {"driverId": "d1"},
                            "Constructors": [{"constructorId": "c1"}],
                        }
                    ],
                }
            ]
        }
    }
    assert f1._standings_rows(standings) == [["2024", "24", "1", "400", "9", "d1", "c1"]]


def test_f1_get_json_uses_the_cache_without_calling_the_api(tmp_path):
    (tmp_path / "k_0.json").write_text('{"MRData": {"total": "0"}}')

    class NoNetwork:
        def get(self, *a, **k):
            raise AssertionError("the API must not be called when the page is cached")

    assert f1.get_json(NoNetwork(), tmp_path, "k", "path")["MRData"]["total"] == "0"


def test_f1_pause_respects_the_environment(monkeypatch):
    monkeypatch.setenv("F1_PAUSE_S", "0.5")
    assert f1.pause() == 0.5


def test_tennis_tour_files_cover_atp_wta_and_challenger(monkeypatch):
    monkeypatch.setenv("TENNIS_FROM_YEAR", "2020")
    names = [n for _t, n, _s in tennis.tour_files()]
    assert "atp_matches_2020.csv" in names and "wta_matches_2020.csv" in names
    assert "atp_matches_qual_chall_2020.csv" in names
    assert "atp_players.csv" in names and "wta_players.csv" in names
    monkeypatch.setenv("TENNIS_FROM_YEAR", "1970")
    assert not any("qual_chall_1970" in n for _t, n, _s in tennis.tour_files())  # Challenger starts in 1978


def test_nfl_stats_years_start_in_1999(monkeypatch):
    monkeypatch.delenv("NFL_STATS_FROM_YEAR", raising=False)
    assert nfl.stats_years()[0] == 1999
    monkeypatch.setenv("NFL_STATS_FROM_YEAR", "2015")
    assert nfl.stats_years()[0] == 2015


def test_every_sport_module_has_download_and_load():
    for name, module in run.SPORTS.items():
        assert module.SPORT == name
        assert module.SCHEMA == f"raw_{name}"
        assert callable(module.download) and callable(module.load)


def test_f1_cache_is_not_read_for_the_current_season_and_the_lists():
    from datetime import date

    today = date(2026, 12, 23)
    assert f1.is_volatile("results_2026", today)
    assert f1.is_volatile("drivers", today) and f1.is_volatile("constructors", today)
    assert not f1.is_volatile("results_2024", today)
    # the previous season stays volatile: on 1 January a September cache would stay incomplete
    assert f1.is_volatile("results_2025", today)
    assert f1.is_volatile("results_2025", date(2026, 1, 1))
