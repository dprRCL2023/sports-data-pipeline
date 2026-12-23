"""Create a database if it does not exist (used by load_synthetic.sh).

    python scripts/create_database.py <name>

Connects to the maintenance database `postgres` with the WAREHOUSE_* settings.
"""

from __future__ import annotations

import os
import re
import sys

import psycopg2
from psycopg2 import sql


def main(name: str) -> int:
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        print(f"invalid database name: {name!r}", file=sys.stderr)
        return 2
    conn = psycopg2.connect(
        host=os.environ.get("WAREHOUSE_HOST", "127.0.0.1"),
        port=int(os.environ.get("WAREHOUSE_PORT", "5432")),
        dbname="postgres",
        user=os.environ.get("WAREHOUSE_USER", "sports"),
        password=os.environ.get("WAREHOUSE_PASSWORD", ""),
    )
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("select 1 from pg_database where datname = %s", (name,))
        if cur.fetchone():
            print(f"database {name} already exists")
        else:
            cur.execute(sql.SQL("create database {}").format(sql.Identifier(name)))
            print(f"database {name} created")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
