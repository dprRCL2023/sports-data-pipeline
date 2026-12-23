"""Tests of the web application that need no database: db.run is replaced by a recorder."""

from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import catalog, db, main

REPO = Path(__file__).resolve().parent.parent
EVIL = "x'; drop table marts.mart_nfl_saisons; --"


class Recorder:
    """Stands in for db.run: remembers (query, params) and returns canned rows."""

    def __init__(self):
        self.calls = []
        self.columns = ["season", "games_played"]
        self.rows = [[2024, 272]]

    def __call__(self, query, params=None):
        self.calls.append((query, params))
        return self.columns, self.rows


@pytest.fixture
def rec(monkeypatch):
    recorder = Recorder()
    monkeypatch.setattr(db, "run", recorder)
    main._cache.clear()
    return recorder


@pytest.fixture
def client(rec):
    return TestClient(main.app)


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_pages_are_served(client):
    for path in ("/", "/sport", "/compare", "/analyses", "/how", "/static/app.js", "/static/app.css"):
        assert client.get(path).status_code == 200, path


def test_no_page_loads_anything_from_the_internet():
    for page in (Path(main.__file__).parent / "static").iterdir():
        text = page.read_text()
        for marker in ('src="http', "src='http", 'href="http', "https://cdn", "//unpkg", "googleapis"):
            # attribution links in the footer are built by JS from the API: none may be written in a page
            assert marker not in text, f"{page.name} loads {marker}"


def test_explore_binds_values_as_parameters_never_in_the_sql(client, rec):
    resp = client.get("/api/explore/nfl/equipes", params={"team_code": EVIL, "season": "2023", "limit": 10})
    assert resp.status_code == 200
    query, params = rec.calls[-1]
    assert EVIL[:80] in params  # the value travels as a parameter
    assert 2023 in params and params[-2:] == (10, 0)
    assert "drop table" not in repr(query)


def test_explore_only_accepts_declared_filters(client, rec):
    client.get("/api/explore/nfl/equipes", params={"player_name": "ignored", "unknown": "1"})
    query, params = rec.calls[-1]
    assert "player_name" not in repr(query)
    assert params == (100, 0)  # no filter: only limit and offset


def test_search_filter_escapes_wildcards(client, rec):
    client.get("/api/explore/tennis/joueurs", params={"player_name": "50%_off"})
    _query, params = rec.calls[-1]
    assert params[0] == "%50\\%\\_off%"


@pytest.mark.parametrize(
    ("path", "status"),
    [
        ("/api/explore/nope/saisons", 404),
        ("/api/explore/nfl/nope", 404),
        ("/api/explore/nfl/saisons?season=abc", 422),
        ("/api/explore/nfl/saisons?limit=501", 422),
        ("/api/explore/nfl/saisons?limit=0", 422),
        ("/api/explore/nfl/saisons?offset=2001", 422),
        # a NUL character cannot be stored in PostgreSQL text: 422, not an unhandled ValueError (500)
        ("/api/explore/nfl/equipes?team_code=%00", 422),
        ("/api/explore/tennis/joueurs?player_name=ab%00cd", 422),
        ("/api/quality/mart%00x", 422),
        ("/api/compare?metric=nope", 404),
        ("/api/compare?metric=matches&sports=nfl,evil", 422),
        ("/api/analyses/an_01_avantage_domicile;drop", 404),
        ("/api/analyses/not_an_analysis", 404),
        ("/api/analyses/analysis_conclusions", 404),  # only the twelve listed analyses are readable
    ],
)
def test_bad_requests_are_refused(client, path, status):
    assert client.get(path).status_code == status


def test_the_api_is_read_only(client):
    for method in ("post", "put", "delete", "patch"):
        assert getattr(client, method)("/api/explore/nfl/saisons").status_code in (404, 405)


def test_openapi_and_docs_are_not_exposed(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code in (404, 405)


def test_overview_uses_only_the_status_mart(client, rec):
    rec.columns = ["sport", "row_count", "volume_label", "first_season", "last_season", "loaded_at"]
    rec.rows = [["nfl", 7548, "matchs", 1999, 2026, datetime(2026, 12, 23, tzinfo=timezone.utc)]]  # noqa: UP017
    body = client.get("/api/overview").json()
    assert len(rec.calls) == 1 and "marts.mart_statut_sports" in str(rec.calls[0][0])
    nfl = next(s for s in body["sports"] if s["id"] == "nfl")
    assert nfl["rows"] == 7548 and nfl["loaded_at"].startswith("2026-12-23")
    assert all(s["sources"] for s in body["sports"])  # every sport carries its attribution
    assert next(s for s in body["sports"] if s["id"] == "cricket")["rows"] == 0  # not built yet: still listed


def test_compare_groups_rows_by_sport(client, rec):
    rec.rows = [["nfl", 2000, 98.5], ["nfl", 2001, 99.0], ["hockey", 2010, 97.0]]
    body = client.get("/api/compare?metric=scoring_index&sports=nfl,hockey").json()
    assert body["series"]["nfl"] == [[2000, 98.5], [2001, 99.0]]
    assert rec.calls[-1][1] == (["nfl", "hockey"], 5000)


def test_every_response_row_count_is_capped():
    assert catalog.MAX_ROWS <= 500 and catalog.MAX_OFFSET <= 2000


def test_catalog_is_consistent():
    for sport in catalog.SPORTS:
        assert sport.sources, f"{sport.id} has no attribution"
        for table in sport.tables:
            cols = set(table.columns)
            assert set(table.filters) <= cols, (sport.id, table.id)
            assert set(table.chart_y) <= cols, (sport.id, table.id)
            assert table.chart_x is None or table.chart_x in cols
            for part in table.order.split(","):
                assert part.split()[0] in cols, (sport.id, table.id, part)
            assert table.relation.split(".")[0] in {"marts", "analyses", "meta"}  # never raw or staging


def test_catalog_analyses_exist_as_dbt_models():
    for analysis_id in catalog.ANALYSIS_IDS:
        assert (REPO / "dbt" / "models" / "analyses" / f"{analysis_id}.sql").exists(), analysis_id


def test_catalog_relations_are_built_by_dbt():
    models = {p.stem for p in (REPO / "dbt" / "models").rglob("*.sql")}
    relations = [t.relation for s in catalog.SPORTS for t in s.tables]
    relations += [m[1] for m in catalog.COMPARE_METRICS.values()]
    for relation in relations:
        assert relation.split(".")[1] in models, relation


def test_db_connection_is_configured_read_only():
    options = db._settings()["options"]
    assert "default_transaction_read_only=on" in options and "statement_timeout" in options
    assert db._settings()["user"] == "sports_app"


def test_ident_splits_schema_and_table():
    assert repr(db.ident("marts.mart_nfl_saisons")) == (
        "Composed([Identifier('marts'), SQL('.'), Identifier('mart_nfl_saisons')])"
    )


def test_pool_exhaustion_answers_503_not_500(monkeypatch):
    import psycopg2.pool

    def boom(query, params=None):
        raise psycopg2.pool.PoolError("connection pool exhausted")

    monkeypatch.setattr(db, "run", boom)
    resp = TestClient(main.app).get("/api/health")
    assert resp.status_code == 503
    assert "pool" not in resp.text.lower()  # no internal detail
