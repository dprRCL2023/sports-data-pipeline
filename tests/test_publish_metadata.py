"""The dbt metadata extraction is a pure function: tested on a tiny hand-made manifest."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import publish_dbt_metadata as pub  # noqa: E402

MANIFEST = {
    "sources": {
        "source.p.raw_x.t": {"resource_type": "source", "description": "raw", "original_file_path": "x.yml"},
    },
    "nodes": {
        "model.p.stg_x": {
            "resource_type": "model",
            "description": "staging",
            "original_file_path": "models/staging/x/stg_x.sql",
            "depends_on": {"nodes": ["source.p.raw_x.t"]},
        },
        "model.p.mart_x": {
            "resource_type": "model",
            "description": "",
            "original_file_path": "models/marts/x/mart_x.sql",
            "depends_on": {"nodes": ["model.p.stg_x"]},
        },
        "test.p.not_null_stg_x_id": {
            "resource_type": "test",
            "name": "not_null_stg_x_id",
            "attached_node": "model.p.stg_x",
            "depends_on": {"nodes": ["model.p.stg_x"]},
        },
        "test.p.assert_something": {
            "resource_type": "test",
            "name": "assert_something",
            "depends_on": {"nodes": ["model.p.mart_x"]},
        },
    },
}
RUN_RESULTS = {
    "metadata": {"generated_at": "2026-12-23T10:00:00Z"},
    "args": {"which": "build"},
    "results": [
        {"unique_id": "test.p.not_null_stg_x_id", "status": "pass", "failures": 0, "execution_time": 0.12},
        {"unique_id": "test.p.assert_something", "status": "fail", "failures": 3, "execution_time": 0.5},
        {"unique_id": "model.p.stg_x", "status": "success", "execution_time": 1.0},
    ],
}


def test_extract_nodes_layers_and_edges():
    nodes, edges, _tests = pub.extract(MANIFEST, RUN_RESULTS)
    layers = {n[0]: n[1] for n in nodes}
    assert layers == {"raw_x.t": "source", "stg_x": "staging", "mart_x": "marts"}
    assert ("raw_x.t", "stg_x") in edges and ("stg_x", "mart_x") in edges


def test_extract_tests_are_attached_to_their_model():
    _nodes, _edges, tests = pub.extract(MANIFEST, RUN_RESULTS)
    by_name = {t[2]: t for t in tests}
    assert len(tests) == 2  # model results are not tests
    assert by_name["not_null_stg_x_id"][1] == "stg_x" and by_name["not_null_stg_x_id"][3] == "pass"
    assert by_name["assert_something"][1] == "(singular tests)" and by_name["assert_something"][4] == 3


def test_docs_generate_results_are_ignored():
    """`dbt docs generate` rewrites run_results.json with fake successes: never publish them."""
    docs_run = {**RUN_RESULTS, "args": {"which": "generate"}}
    nodes, _edges, tests = pub.extract(MANIFEST, docs_run)
    assert tests == [] and nodes  # lineage still comes from the manifest
