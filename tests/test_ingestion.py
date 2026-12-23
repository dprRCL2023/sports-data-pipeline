"""Unit tests that need no database and no network."""

import pytest

from ingestion import baseball, common, synthetic
from ingestion.baseball import COLUMNS, years


def test_sanitize_column():
    assert common.sanitize_column("Pl 1 hand") == "pl_1_hand"
    assert common.sanitize_column("Final TB?") == "final_tb"
    assert common.sanitize_column("1st") == "c_1st"
    assert common.sanitize_column("???") == "col"


def test_user_agent_is_honest():
    assert "sports-data-pipeline" in common.USER_AGENT
    assert "bot" in common.USER_AGENT


def test_baseball_years_default_is_three_seasons(monkeypatch):
    monkeypatch.delenv("BASEBALL_YEARS", raising=False)
    ys = years()
    assert len(ys) == 3
    assert ys == sorted(ys)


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
    for rel in ("tennis/charting-m-matches.csv", "nfl/games.csv", "baseball/GL2023.TXT"):
        assert (a / rel).read_text() == (b / rel).read_text()
