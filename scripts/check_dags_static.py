"""Static DAG checks that need no Airflow: syntax, retries, schedule, dbt selectors.

Used where Airflow cannot be installed (small servers). CI also runs the real
import check (`check_dags.py`).
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

DAGS = Path(__file__).resolve().parent.parent / "airflow" / "dags"


def main() -> int:
    problems = []
    for path in sorted(DAGS.glob("*.py")):
        ast.parse(path.read_text(), filename=str(path))
    common = (DAGS / "sports_common.py").read_text()
    for needle in ('"retries": 3', "retry_exponential_backoff", "catchup=False", "tag:{sport}"):
        if needle not in common:
            problems.append(f"sports_common.py: missing {needle!r}")
    master = (DAGS / "sports_master_daily.py").read_text()
    for needle in ('schedule="0 5 * * *"', "tag:cross_sport", "max_active_runs=1"):
        if needle not in master:
            problems.append(f"sports_master_daily.py: missing {needle!r}")
    for path in sorted(DAGS.glob("*.py")):
        text = path.read_text().lower()
        # Airflow's safe mode skips any file that lacks "dag" or "airflow" (re-checked here).
        if path.name != "sports_common.py" and not ("dag" in text and "airflow" in text):
            problems.append(f"{path.name}: would be ignored by Airflow safe mode")
    for needle in ("build_and_publish", "tag:analyses", "dbt_analyses"):
        if needle not in master:
            problems.append(f"sports_master_daily.py: missing {needle!r}")
    # the results are published in the same command as the build, then dbt's exit code is returned
    for needle in ("publish_dbt_metadata.py", "rc=$?", "exit $rc"):
        if needle not in common:
            problems.append(f"sports_common.py: missing {needle!r}")
    for sport in ("tennis", "nfl", "baseball", "basketball", "hockey", "f1", "cricket"):
        if f'"{sport}"' not in master:
            problems.append(f"sports_master_daily.py: {sport} is not triggered")
        text = (DAGS / f"sports_{sport}.py").read_text()
        if not re.search(rf'build_sport_dag\(\s*"{sport}"', text):  # the call may be wrapped over lines
            problems.append(f"sports_{sport}.py: build_sport_dag call missing")
    for p in problems:
        print("PROBLEM:", p)
    if not problems:
        print("OK: static DAG checks passed (Airflow itself not imported)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
