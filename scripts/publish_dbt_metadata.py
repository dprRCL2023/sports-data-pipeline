"""Copy dbt's test results and lineage into the warehouse (schema `meta`).

The web application shows "how it is built" from these tables, so it never needs the dbt
artifacts or the dbt container. Run it after `dbt build` (the Airflow DAGs do):

    python scripts/publish_dbt_metadata.py [dbt/target]

Tables (rebuilt or upserted on every run):
    meta.dbt_nodes         one row per model and source: layer, description
    meta.dbt_lineage       parent -> child edges between nodes
    meta.dbt_test_results  one row per data test: model, status, failures, duration, run time
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

LAYERS = ("staging", "intermediate", "marts", "analyses")


def _layer(node: dict) -> str:
    if node["resource_type"] == "source":
        return "source"
    path = node.get("original_file_path", "")
    for layer in LAYERS:
        if f"models/{layer}/" in path:
            return layer
    return "other"


def _name(unique_id: str) -> str:
    """model.sports_pipeline.stg_x -> stg_x ; source.sports_pipeline.raw_x.table -> raw_x.table."""
    parts = unique_id.split(".")
    return ".".join(parts[2:]) if parts[0] == "source" else parts[-1]


def extract(manifest: dict, run_results: dict) -> tuple[list[tuple], list[tuple], list[tuple]]:
    """Pure function: (nodes, edges, test results) as lists of tuples."""
    nodes_by_id = {**manifest.get("nodes", {}), **manifest.get("sources", {})}
    nodes, edges = [], []
    for unique_id, node in nodes_by_id.items():
        if node["resource_type"] not in ("model", "source"):
            continue
        nodes.append((_name(unique_id), _layer(node), (node.get("description") or "").strip()[:400]))
        for parent in node.get("depends_on", {}).get("nodes", []):
            if parent.split(".")[0] in ("model", "source"):
                edges.append((_name(parent), _name(unique_id)))
    run_at = run_results.get("metadata", {}).get("generated_at")
    tests: list[tuple] = []
    # `dbt docs generate` rewrites run_results.json with a fake `success` for every test:
    # only the results of a build or a test run are real.
    if run_results.get("args", {}).get("which") not in ("build", "test"):
        return nodes, edges, tests
    for res in run_results.get("results", []):
        node = nodes_by_id.get(res["unique_id"])
        if node is None or node["resource_type"] != "test":
            continue
        attached = node.get("attached_node")
        model = _name(attached) if attached else "(singular tests)"
        tests.append(
            (
                res["unique_id"],
                model,
                node["name"],
                res["status"],
                int(res.get("failures") or 0),
                round(float(res.get("execution_time") or 0), 3),
                run_at,
            )
        )
    return nodes, edges, tests


def publish(conn, nodes, edges, tests) -> None:
    with conn, conn.cursor() as cur:
        cur.execute("create schema if not exists meta")
        cur.execute(
            "create table if not exists meta.dbt_nodes (node text primary key, layer text not null, "
            "description text)"
        )
        cur.execute("create table if not exists meta.dbt_lineage (parent text not null, child text not null)")
        cur.execute(
            "create table if not exists meta.dbt_test_results (unique_id text primary key, "
            "model text not null, "
            "test_name text not null, status text not null, failures int, execution_seconds numeric, "
            "run_at timestamptz)"
        )
        cur.execute("delete from meta.dbt_nodes")
        cur.executemany("insert into meta.dbt_nodes values (%s, %s, %s) on conflict do nothing", nodes)
        cur.execute("delete from meta.dbt_lineage")
        cur.executemany("insert into meta.dbt_lineage values (%s, %s)", sorted(set(edges)))
        if tests:
            cur.execute(
                "delete from meta.dbt_test_results where unique_id = any(%s)", ([t[0] for t in tests],)
            )
            cur.executemany("insert into meta.dbt_test_results values (%s, %s, %s, %s, %s, %s, %s)", tests)
        cur.execute(
            "do $$ begin if exists (select 1 from pg_roles where rolname = 'sports_app') then "
            "grant usage on schema meta to sports_app; "
            "grant select on all tables in schema meta to sports_app; "
            "end if; end $$"
        )


def main(argv: list[str]) -> int:
    from ingestion import common  # imported late: needs psycopg2 and the WAREHOUSE_* variables

    target = Path(argv[1]) if len(argv) > 1 else REPO / "dbt" / "target"
    manifest = json.loads((target / "manifest.json").read_text())
    run_results = json.loads((target / "run_results.json").read_text())
    nodes, edges, tests = extract(manifest, run_results)
    conn = common.connect()
    try:
        publish(conn, nodes, edges, tests)
    finally:
        conn.close()
    stamp = datetime.now(timezone.utc).strftime("%H:%M:%S")  # noqa: UP017
    print(f"{stamp} published {len(nodes)} nodes, {len(edges)} edges, {len(tests)} test results")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
