"""Import every DAG and check its structure. Needs `apache-airflow` (CI installs it).

    python scripts/check_dags.py

The DAG folder is the one of this repository. Nothing touches the Airflow database:
DAGs are read from the DagBag in memory.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

DAGS = Path(__file__).resolve().parent.parent / "airflow" / "dags"
# Set before Airflow is imported: its configuration is read at import time.
os.environ["AIRFLOW__CORE__DAGS_FOLDER"] = str(DAGS)
os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "false")
sys.path.insert(0, str(DAGS))  # `sports_common` lives next to the DAGs, as in the image

from airflow.models import DagBag  # noqa: E402

SPORTS = ("tennis", "nfl", "baseball", "basketball", "cricket", "f1", "hockey")
EXPECTED = {f"sports_{sport}" for sport in SPORTS} | {"sports_master_daily"}  # 8 DAGs


def main() -> int:
    bag = DagBag(dag_folder=str(DAGS), include_examples=False)
    if bag.import_errors:
        for path, err in bag.import_errors.items():
            print(f"IMPORT ERROR {path}\n{err}")
        return 1
    found = set(bag.dags)
    if found != EXPECTED:
        print(f"unexpected DAG ids: {sorted(found)} (expected {sorted(EXPECTED)})")
        return 1
    for dag_id in sorted(EXPECTED - {"sports_master_daily"}):
        tasks = {t.task_id for t in bag.dags[dag_id].tasks}
        if not {"download", "load_raw", "dbt_source_freshness", "dbt_build", "publish_dbt_metadata"} <= tasks:
            print(f"{dag_id}: missing tasks, found {sorted(tasks)}")
            return 1
    master_tasks = {t.task_id for t in bag.dags["sports_master_daily"].tasks}
    if not {"dbt_cross_sport", "dbt_analyses", "dbt_docs", "publish_dbt_metadata"} <= master_tasks:
        print(f"master DAG tasks incomplete: {sorted(master_tasks)}")
        return 1
    print(f"OK: {len(found)} DAGs import cleanly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
