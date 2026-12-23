"""Checks the application against a REAL, built warehouse. Skipped unless APP_INTEGRATION=1.

    APP_INTEGRATION=1 WAREHOUSE_HOST=127.0.0.1 WAREHOUSE_PORT=5433 APP_DB_USER=sports_app \
        APP_DB_PASSWORD=... pytest tests/test_app_integration.py

Every table, column and metric of app/catalog.py must exist and be readable by the read-only role,
and the role must be unable to write or to read raw and staging tables.
"""

import os

import psycopg2
import pytest
from fastapi.testclient import TestClient

from app import catalog, db, main

pytestmark = pytest.mark.skipif(os.environ.get("APP_INTEGRATION") != "1", reason="needs a built warehouse")
# CI runs on the small synthetic warehouse (APP_DATA=synthetic): some analyses have too few rows
# there, so the "not empty" and "enough data" checks only apply to the real warehouse. Status
# codes, columns, permissions and the read-only role are checked in both cases.
SYNTHETIC = os.environ.get("APP_DATA") == "synthetic"


@pytest.fixture(scope="module")
def client():
    main._cache.clear()
    return TestClient(main.app)


@pytest.mark.parametrize("sport", [s.id for s in catalog.SPORTS])
def test_every_catalog_table_is_readable(client, sport):
    for table in catalog.SPORTS_BY_ID[sport].tables:
        resp = client.get(f"/api/explore/{sport}/{table.id}?limit=3")
        assert resp.status_code == 200, (sport, table.id, resp.text)
        body = resp.json()
        assert body["columns"] == list(table.columns)
        assert body["rows"], f"{sport}/{table.id} is empty"
        assert len(body["rows"]) <= 3


@pytest.mark.parametrize("analysis_id", catalog.ANALYSIS_IDS)
def test_every_analysis_is_readable(client, analysis_id):
    resp = client.get(f"/api/analyses/{analysis_id}?limit=5")
    assert resp.status_code == 200, resp.text
    assert "columns" in resp.json()
    if not SYNTHETIC:
        assert resp.json()["rows"]


def test_conclusions_are_real_sentences(client):
    items = client.get("/api/analyses").json()["analyses"]
    assert len(items) == 12
    for item in items:
        assert item["conclusion"], item["id"]
        assert "None" not in item["conclusion"] and "nan" not in item["conclusion"].lower()
        if not SYNTHETIC:
            assert "insuffisantes" not in item["conclusion"], item["id"]


@pytest.mark.parametrize("metric", list(catalog.COMPARE_METRICS))
def test_every_compare_metric_returns_series(client, metric):
    resp = client.get(f"/api/compare?metric={metric}")
    assert resp.status_code == 200, resp.text
    if not SYNTHETIC:
        assert resp.json()["series"]


def test_overview_quality_and_lineage(client):
    assert len(client.get("/api/overview").json()["sports"]) == len(catalog.SPORTS)
    quality = client.get("/api/quality").json()
    assert quality["totals"].get("pass", 0) > 100 and not quality["totals"].get("fail")
    lineage = client.get("/api/lineage").json()
    assert lineage["nodes"] and lineage["edges"]


def test_the_application_role_cannot_write_or_read_raw_data():
    # The connection itself must work (a refused connection would also "fail" a write): read first.
    assert db.run("select 1")[1] == [[1]]
    # Each refusal must be a permission / read-only error, not a connection or syntax problem.
    refusals = (psycopg2.errors.InsufficientPrivilege, psycopg2.errors.ReadOnlySqlTransaction)
    with pytest.raises(refusals):
        db.run("create table marts.should_not_exist (i int)")
    with pytest.raises(psycopg2.errors.InsufficientPrivilege):
        db.run("select count(*) from raw_nfl.games")
    with pytest.raises(psycopg2.errors.InsufficientPrivilege):
        db.run("select count(*) from raw_baseball.lahman_teams")
    with pytest.raises(psycopg2.errors.InsufficientPrivilege):
        db.run("select count(*) from staging.stg_nfl__games")
