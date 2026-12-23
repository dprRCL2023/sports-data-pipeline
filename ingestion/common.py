"""Shared helpers for the ingestion layer.

Responsibilities:
  * connect to the warehouse (settings come from environment variables only)
  * download files politely (retries, honest User-Agent, pause between calls)
  * load a CSV file into a raw table, idempotently

Raw tables keep every source column as TEXT. Typing and cleaning happen in dbt.
Each row carries `_source_file` and `_loaded_at`, which makes loads idempotent
(delete the rows of that file, then insert them again, in one transaction)
and allows dbt freshness tests.
"""

from __future__ import annotations

import csv
import logging
import os
import re
import tempfile
import time
from pathlib import Path

import psycopg2
import requests
from psycopg2 import sql
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger("ingestion")

USER_AGENT = (
    "sports-data-pipeline/0.1 (open-source data engineering showcase; "
    "non-commercial; honest bot, low rate)"
)
PAUSE_BETWEEN_DOWNLOADS_S = float(os.environ.get("INGESTION_PAUSE_S", "1.0"))
TIMEOUT_S = 120


def connect():
    """Open a connection to the warehouse using WAREHOUSE_* environment variables."""
    return psycopg2.connect(
        host=os.environ.get("WAREHOUSE_HOST", "127.0.0.1"),
        port=int(os.environ.get("WAREHOUSE_PORT", "5432")),
        dbname=os.environ.get("WAREHOUSE_DB", "warehouse"),
        user=os.environ.get("WAREHOUSE_USER", "sports"),
        password=os.environ.get("WAREHOUSE_PASSWORD", ""),
    )


def make_session() -> requests.Session:
    """HTTP session with an honest User-Agent and automatic retries (backoff)."""
    retry = Retry(
        total=5,
        backoff_factor=2.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET", "HEAD"),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.mount("http://", HTTPAdapter(max_retries=retry))
    return session


def download(url: str, dest: Path, session: requests.Session | None = None) -> Path:
    """Download `url` to `dest` (atomic: temp file then rename), then pause."""
    session = session or make_session()
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    log.info("download %s", url)
    with session.get(url, stream=True, timeout=TIMEOUT_S) as resp:
        resp.raise_for_status()
        with open(tmp, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=1 << 20):
                fh.write(chunk)
    tmp.replace(dest)
    time.sleep(PAUSE_BETWEEN_DOWNLOADS_S)  # be polite with the source
    return dest


def sanitize_column(name: str) -> str:
    """'Pl 1 hand' -> 'pl_1_hand', 'Final TB?' -> 'final_tb'."""
    clean = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip().lower()).strip("_")
    if not clean:
        clean = "col"
    if clean[0].isdigit():
        clean = "c_" + clean
    return clean


def _open_text(path: Path):
    """Open as UTF-8 (with BOM tolerance); fall back to latin-1 for old files."""
    try:
        with open(path, encoding="utf-8-sig") as fh:
            fh.read()
        return open(path, encoding="utf-8-sig", newline="")
    except UnicodeDecodeError:
        return open(path, encoding="latin-1", newline="")


def load_csv(
    conn,
    schema: str,
    table: str,
    path: Path,
    source_file: str | None = None,
    columns: list[str] | None = None,
) -> int:
    """Load one CSV file into `schema.table`, idempotently. Returns the row count.

    * `columns=None`: the first row is the header (names are sanitized).
    * `columns=[...]`: the file has no header; only the first len(columns)
      fields are kept (used for the wide Retrosheet game logs).
    Re-running the load for the same `source_file` replaces its rows.
    """
    path = Path(path)
    source_file = source_file or path.name
    with _open_text(path) as fh, tempfile.NamedTemporaryFile(
        "w", newline="", suffix=".csv", delete=False
    ) as out:
        reader = csv.reader(fh)
        if columns is None:
            cols = [sanitize_column(c) for c in next(reader)]
        else:
            cols = list(columns)
        width = len(cols)
        writer = csv.writer(out)
        n_rows = 0
        for row in reader:
            if not row:
                continue
            row = (row + [""] * width)[:width]
            writer.writerow([None if v == "" else v for v in row])
            n_rows += 1
        tmp_name = out.name
    # Duplicated sanitized names would break the table: keep them distinct.
    seen: dict[str, int] = {}
    unique_cols = []
    for c in cols:
        seen[c] = seen.get(c, 0) + 1
        unique_cols.append(c if seen[c] == 1 else f"{c}_{seen[c]}")
    cols = unique_cols

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql.SQL("create schema if not exists {}").format(sql.Identifier(schema)))
                cur.execute(
                    sql.SQL(
                        "create table if not exists {}.{} "
                        "(_source_file text not null, _loaded_at timestamptz not null default now())"
                    ).format(sql.Identifier(schema), sql.Identifier(table))
                )
                # Schema drift: new source columns are added, never dropped.
                for c in cols:
                    cur.execute(
                        sql.SQL("alter table {}.{} add column if not exists {} text").format(
                            sql.Identifier(schema), sql.Identifier(table), sql.Identifier(c)
                        )
                    )
                cur.execute(
                    sql.SQL("delete from {}.{} where _source_file = %s").format(
                        sql.Identifier(schema), sql.Identifier(table)
                    ),
                    (source_file,),
                )
                col_list = sql.SQL(", ").join(sql.Identifier(c) for c in ["_source_file", *cols])
                copy_sql = sql.SQL("copy {}.{} ({}) from stdin with (format csv)").format(
                    sql.Identifier(schema), sql.Identifier(table), col_list
                )
                # Prepend the source file name to every row through a second pass.
                with open(tmp_name, newline="") as src, tempfile.NamedTemporaryFile(
                    "w", newline="", suffix=".csv", delete=False
                ) as tagged:
                    tag_writer = csv.writer(tagged)
                    for row in csv.reader(src):
                        tag_writer.writerow([source_file, *row])
                    tagged_name = tagged.name
                try:
                    with open(tagged_name) as fh2:
                        cur.copy_expert(copy_sql.as_string(conn), fh2)
                finally:
                    os.unlink(tagged_name)
    finally:
        os.unlink(tmp_name)
    log.info("loaded %s rows into %s.%s from %s", n_rows, schema, table, source_file)
    return n_rows


def data_dir() -> Path:
    """Where downloaded files are stored (never committed; see .gitignore)."""
    return Path(os.environ.get("DATA_DIR", "data"))
