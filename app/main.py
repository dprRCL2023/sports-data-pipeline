"""Read-only web application: explore the warehouse, compare sports, see how it is built.

    uvicorn app.main:app --host 127.0.0.1 --port 8000

Design choices (see the "Application web" section of the README): FastAPI serves a small JSON
API plus plain HTML/JS pages (no JavaScript framework, no CDN, no build step). The API only
runs queries that are listed in `app/catalog.py`; values from the URL are always bound as
query parameters. There is no login in v1: the application is meant to run on one machine, bound to 127.0.0.1.
"""

from __future__ import annotations

import time
from pathlib import Path

import psycopg2
import psycopg2.pool
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from psycopg2 import sql

from . import catalog, db

STATIC = Path(__file__).parent / "static"
PAGES = {
    "": "index.html",
    "sport": "sport.html",
    "compare": "compare.html",
    "analyses": "analyses.html",
    "how": "how.html",
}

app = FastAPI(
    title="sports-data-pipeline",
    description="Read-only view of the sports warehouse (aggregates only).",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

_cache: dict[str, tuple[float, object]] = {}
CACHE_SECONDS = 60


def cached(key: str, producer):
    """Tiny in-memory cache: the home page counts rows of large tables."""
    now = time.monotonic()
    hit = _cache.get(key)
    if hit and now - hit[0] < CACHE_SECONDS:
        return hit[1]
    value = producer()
    _cache[key] = (now, value)
    return value


def _sport(sport_id: str) -> catalog.Sport:
    sport = catalog.SPORTS_BY_ID.get(sport_id)
    if sport is None:
        raise HTTPException(404, "unknown sport")
    return sport


def _has_nul(value) -> bool:
    """True if a bound parameter (or an item of a list parameter) contains a NUL character."""
    if isinstance(value, str):
        return "\x00" in value
    if isinstance(value, (list, tuple)):
        return any(_has_nul(v) for v in value)
    return False


def _query(query, params=None):
    # PostgreSQL text cannot hold NUL: psycopg2 raises ValueError, which would be a 500.
    if _has_nul(params):
        raise HTTPException(422, "a NUL character is not allowed in a filter")
    try:
        return db.run(query, params)
    except psycopg2.errors.UndefinedTable as exc:
        raise HTTPException(503, "this table is not built yet: run the pipeline (dbt build)") from exc
    except psycopg2.errors.QueryCanceled as exc:
        raise HTTPException(503, "query took too long") from exc
    except psycopg2.pool.PoolError as exc:  # more simultaneous requests than connections
        raise HTTPException(503, "too many simultaneous requests, retry shortly") from exc
    except psycopg2.OperationalError as exc:
        raise HTTPException(503, "warehouse unreachable") from exc
    except psycopg2.Error as exc:  # any other database error: generic answer, no internal detail
        raise HTTPException(503, "the warehouse could not answer this request") from exc


@app.get("/api/health")
def health():
    _query("select 1")
    return {"status": "ok"}


@app.get("/api/overview")
def overview():
    def build():
        # One small mart, computed at build time: the application role cannot read raw or staging tables.
        _, rows = _query(
            "select sport, row_count, volume_label, first_season, last_season, loaded_at "
            "from marts.mart_statut_sports"
        )
        status = {r[0]: r for r in rows}
        out = []
        for s in catalog.SPORTS:
            row = status.get(s.id)
            if row is None:  # sport not built yet: still listed, with empty figures
                row = (s.id, 0, "", None, None, None)
            out.append(
                {
                    "id": s.id,
                    "label": s.label,
                    "rows": row[1],
                    "volume_label": row[2],
                    "first_season": row[3],
                    "last_season": row[4],
                    "loaded_at": row[5].isoformat() if row[5] else None,
                    "sources": [src.__dict__ for src in s.sources],
                    "note": s.note,
                    "tables": [{"id": t.id, "label": t.label} for t in s.tables],
                }
            )
        return out

    return {"sports": cached("overview", build)}


def _filter_clause(table: catalog.Table, args: dict[str, str | None]):
    """Build the WHERE clause from the declared filters. Values are bound parameters."""
    clauses, params = [], []
    for column, kind in table.filters.items():
        value = args.get(column)
        if value is None or value == "":
            continue
        if kind == "int":
            try:
                params.append(int(value))
            except ValueError as exc:
                raise HTTPException(422, f"{column} must be an integer") from exc
            clauses.append(sql.SQL("{} = %s").format(sql.Identifier(column)))
        elif kind == "text":
            clauses.append(sql.SQL("{} = %s").format(sql.Identifier(column)))
            params.append(value[:80])
        else:  # search
            clauses.append(sql.SQL("{} ilike %s").format(sql.Identifier(column)))
            like = value[:80].replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            params.append(f"%{like}%")
    where = sql.SQL(" where ") + sql.SQL(" and ").join(clauses) if clauses else sql.SQL("")
    return where, params


def _order(table: catalog.Table) -> sql.Composable:
    parts = []
    for item in table.order.split(","):
        bits = item.split()
        direction = sql.SQL(" desc") if len(bits) > 1 and bits[1] == "desc" else sql.SQL("")
        parts.append(sql.Identifier(bits[0]) + direction)
    return sql.SQL(" order by ") + sql.SQL(", ").join(parts)


@app.get("/api/explore/{sport_id}/{table_id}")
def explore(
    sport_id: str,
    table_id: str,
    limit: int = Query(100, ge=1, le=catalog.MAX_ROWS),
    offset: int = Query(0, ge=0, le=catalog.MAX_OFFSET),
    season: str | None = None,
    tour: str | None = None,
    circuit: str | None = None,
    format_group: str | None = None,
    gender: str | None = None,
    team_code: str | None = None,
    team: str | None = None,
    franchise: str | None = None,
    player_name: str | None = None,
    driver_name: str | None = None,
):
    sport = _sport(sport_id)
    table = next((t for t in sport.tables if t.id == table_id), None)
    if table is None:
        raise HTTPException(404, "unknown table")
    args = {
        "season": season,
        "tour": tour,
        "circuit": circuit,
        "format_group": format_group,
        "gender": gender,
        "team_code": team_code,
        "team": team,
        "franchise": franchise,
        "player_name": player_name,
        "driver_name": driver_name,
    }
    where, params = _filter_clause(table, args)
    query = (
        sql.SQL("select {cols} from {rel}").format(
            cols=sql.SQL(", ").join(sql.Identifier(c) for c in table.columns), rel=db.ident(table.relation)
        )
        + where
        + _order(table)
        + sql.SQL(" limit %s offset %s")
    )
    columns, rows = _query(query, (*params, limit, offset))
    return {
        "sport": sport.id,
        "table": table.id,
        "label": table.label,
        "columns": columns,
        "rows": rows,
        "limit": limit,
        "offset": offset,
        "filters": table.filters,
        "chart": {"x": table.chart_x, "y": list(table.chart_y)} if table.chart_x else None,
        "sources": [src.__dict__ for src in sport.sources],
    }


@app.get("/api/compare")
def compare(metric: str, sports: str = ""):
    spec = catalog.COMPARE_METRICS.get(metric)
    if spec is None:
        raise HTTPException(404, "unknown metric")
    label, relation, sport_col, x_col, y_col, _extra, unit = spec
    wanted = [s for s in sports.split(",") if s]
    if not wanted:
        wanted = [s.id for s in catalog.SPORTS]
    known = {s.id for s in catalog.SPORTS} | {"cricket_t20"}
    unknown = [s for s in wanted if s not in known]
    if unknown:
        raise HTTPException(422, f"unknown sport: {unknown[0]}")
    query = sql.SQL(
        "select {sp}, {x}, {y} from {rel} where {sp} = any(%s) order by {sp}, {x} limit %s"
    ).format(
        sp=sql.Identifier(sport_col), x=sql.Identifier(x_col), y=sql.Identifier(y_col), rel=db.ident(relation)
    )
    _, rows = _query(query, (wanted, 5000))
    series: dict[str, list] = {}
    for sport, x, y in rows:
        series.setdefault(sport, []).append([x, y])
    return {"metric": metric, "label": label, "unit": unit, "series": series}


@app.get("/api/compare/metrics")
def compare_metrics():
    return {
        "metrics": [{"id": k, "label": v[0]} for k, v in catalog.COMPARE_METRICS.items()],
        "sports": [{"id": s.id, "label": s.label} for s in catalog.SPORTS],
    }


@app.get("/api/analyses")
def analyses():
    _, rows = _query(
        "select analysis_id, title, conclusion from analyses.analysis_conclusions order by analysis_id"
    )
    by_id = {r[0]: {"id": r[0], "title": r[1], "conclusion": r[2]} for r in rows}
    out = []
    for analysis_id, title in catalog.ANALYSES:
        item = by_id.get(analysis_id, {"id": analysis_id, "title": title, "conclusion": None})
        out.append(item)
    return {"analyses": out}


@app.get("/api/analyses/{analysis_id}")
def analysis(analysis_id: str, limit: int = Query(300, ge=1, le=catalog.MAX_ROWS)):
    if analysis_id not in catalog.ANALYSIS_IDS:
        raise HTTPException(404, "unknown analysis")
    columns, rows = _query(
        sql.SQL("select * from {rel} limit %s").format(rel=db.ident(f"analyses.{analysis_id}")), (limit,)
    )
    return {"id": analysis_id, "columns": columns, "rows": rows}


@app.get("/api/quality")
def quality():
    _, summary = _query("select status, count(*) from meta.dbt_test_results group by status order by status")
    _, models = _query(
        """
        select model, count(*) as tests,
               count(*) filter (where status = 'pass') as passed,
               count(*) filter (where status = 'warn') as warned,
               count(*) filter (where status in ('fail', 'error')) as failed
        from meta.dbt_test_results
        group by model order by model
        """
    )
    _, runs = _query("select max(run_at) from meta.dbt_test_results")
    return {
        "totals": {r[0]: r[1] for r in summary},
        "models": [
            dict(zip(["model", "tests", "passed", "warned", "failed"], r, strict=True)) for r in models
        ],
        "last_run": runs[0][0].isoformat() if runs and runs[0][0] else None,
    }


@app.get("/api/quality/{model}")
def quality_model(model: str):
    columns, rows = _query(
        "select test_name, status, failures, execution_seconds from meta.dbt_test_results "
        "where model = %s order by test_name limit 200",
        (model[:120],),
    )
    return {"model": model, "columns": columns, "rows": rows}


@app.get("/api/lineage")
def lineage():
    _, nodes = _query("select node, layer, description from meta.dbt_nodes order by layer, node")
    _, edges = _query("select parent, child from meta.dbt_lineage order by parent, child")
    return {
        "nodes": [{"node": n, "layer": layer, "description": d} for n, layer, d in nodes],
        "edges": [{"parent": p, "child": c} for p, c in edges],
    }


@app.get("/api/sources")
def sources():
    seen = {}
    for s in catalog.SPORTS:
        for src in s.sources:
            seen[src.name] = src.__dict__
    return {"sources": list(seen.values())}


@app.exception_handler(HTTPException)
async def http_error(_request, exc: HTTPException):
    return JSONResponse({"error": exc.detail}, status_code=exc.status_code)


def _page(name: str):
    def handler():
        return FileResponse(STATIC / name)

    return handler


for route, filename in PAGES.items():
    app.add_api_route("/" + route, _page(filename), methods=["GET"], include_in_schema=False)

app.mount("/static", StaticFiles(directory=STATIC), name="static")
