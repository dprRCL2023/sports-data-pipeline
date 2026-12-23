"""Import every DAG and check its structure. Needs `apache-airflow` (CI installs it).

    python scripts/check_dags.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from airflow.models import DagBag

DAGS = Path(__file__).resolve().parent.parent / "airflow" / "dags"
EXPECTED = {"sports_tennis", "sports_nfl", "sports_baseball", "sports_master_daily"}


def main() -> int:
    bag = DagBag(dag_folder=str(DAGS), include_examples=False)
    if bag.import_errors:
        for path, err in bag.import_errors.items():
            print(f"IMPORT ERROR {path}\n{err}")
        return 1
    found = set(bag.dag_ids)
    if found != EXPECTED:
        print(f"unexpected DAG ids: {sorted(found)}")
        return 1
    for dag_id in sorted(EXPECTED - {"sports_master_daily"}):
        tasks = {t.task_id for t in bag.get_dag(dag_id).tasks}
        if not {"download", "load_raw", "dbt_build"} <= tasks:
            print(f"{dag_id}: missing tasks, found {sorted(tasks)}")
            return 1
    master = bag.get_dag("sports_master_daily")
    master_tasks = {t.task_id for t in master.tasks}
    if not {"dbt_cross_sport", "dbt_docs"} <= master_tasks:
        print(f"master DAG tasks incomplete: {sorted(master_tasks)}")
        return 1
    print(f"OK: {len(found)} DAGs import cleanly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
