"""Print the row count of every raw table (one `schema.table count` per line).

Used by CI to prove that loading the same files twice does not add raw rows. Counting
raw rows matters: dbt deduplicates tennis matches, which would hide a doubled load.
"""

from __future__ import annotations

import sys

from psycopg2 import sql

from ingestion import common


def main() -> int:
    conn = common.connect()
    with conn.cursor() as cur:
        cur.execute(
            "select table_schema, table_name from information_schema.tables "
            "where table_schema like 'raw\\_%' order by 1, 2"
        )
        tables = cur.fetchall()
        if not tables:
            print("no raw table found", file=sys.stderr)
            return 1
        for schema, table in tables:
            name = sql.SQL(".").join([sql.Identifier(schema), sql.Identifier(table)])
            cur.execute(sql.SQL("select count(*) from {}").format(name))
            print(f"{schema}.{table} {cur.fetchone()[0]}")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
