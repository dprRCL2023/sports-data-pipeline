"""Read-only access to the warehouse.

Three layers of protection, so that the application cannot change data even if a bug
let a bad query through:
  1. the database role used here (APP_DB_USER) only has SELECT on marts, analyses and meta;
  2. the connection is opened with default_transaction_read_only=on;
  3. every statement has a time limit (statement_timeout).
"""

from __future__ import annotations

import os
import threading
from decimal import Decimal

import psycopg2
from psycopg2 import pool, sql

_lock = threading.Lock()
_pool: pool.ThreadedConnectionPool | None = None

STATEMENT_TIMEOUT_MS = int(os.environ.get("APP_STATEMENT_TIMEOUT_MS", "8000"))


def _settings() -> dict:
    return {
        "host": os.environ.get("WAREHOUSE_HOST", "127.0.0.1"),
        "port": int(os.environ.get("WAREHOUSE_PORT", "5432")),
        "dbname": os.environ.get("WAREHOUSE_DB", "warehouse"),
        "user": os.environ.get("APP_DB_USER", "sports_app"),
        "password": os.environ.get("APP_DB_PASSWORD", ""),
        "options": f"-c default_transaction_read_only=on -c statement_timeout={STATEMENT_TIMEOUT_MS}",
        "connect_timeout": 5,
    }


def _get_pool() -> pool.ThreadedConnectionPool:
    global _pool  # noqa: PLW0603
    with _lock:
        if _pool is None:
            _pool = pool.ThreadedConnectionPool(1, 5, **_settings())
        return _pool


def _clean(value):
    return float(value) if isinstance(value, Decimal) else value


def run(query: sql.Composable | str, params: tuple | dict | None = None) -> tuple[list[str], list[list]]:
    """Run one SELECT. Returns (column names, rows). Never commits anything."""
    p = _get_pool()
    conn = p.getconn()
    try:
        conn.set_session(readonly=True, autocommit=True)
        with conn.cursor() as cur:
            cur.execute(query, params)
            columns = [d.name for d in cur.description] if cur.description else []
            rows = [[_clean(v) for v in row] for row in cur.fetchall()] if cur.description else []
        return columns, rows
    except psycopg2.Error:
        conn.rollback()
        raise
    finally:
        p.putconn(conn)


def ident(relation: str) -> sql.Composable:
    """'schema.table' (from the catalog only) as a safely quoted identifier."""
    return sql.SQL(".").join(sql.Identifier(part) for part in relation.split("."))
