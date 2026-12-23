"""Master DAG: runs the three sport DAGs, then the cross-sport mart.

    trigger_tennis   \
    trigger_nfl       >-- all must succeed --> dbt_cross_sport --> dbt_docs
    trigger_baseball /

The sport DAGs run in parallel. If one sport fails (after its own retries), the
cross-sport mart is not built, so it never mixes fresh and half-updated data.
"""

from datetime import datetime

from airflow.operators.bash import BashOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from sports_common import DEFAULT_ARGS, dbt_command

from airflow import DAG

SPORTS = ["tennis", "nfl", "baseball"]

with DAG(
    dag_id="sports_master_daily",
    description="Daily: all sports, then the cross-sport mart",
    default_args=DEFAULT_ARGS,
    schedule="0 5 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["sports", "master"],
    doc_md=__doc__,
) as dag:
    triggers = [
        TriggerDagRunOperator(
            task_id=f"trigger_{sport}",
            trigger_dag_id=f"sports_{sport}",
            wait_for_completion=True,
            poll_interval=20,
            reset_dag_run=True,
            failed_states=["failed"],
        )
        for sport in SPORTS
    ]
    # eager: the singular tests that compare the cross mart with each sport run here.
    cross = BashOperator(
        task_id="dbt_cross_sport",
        bash_command=dbt_command("build --select tag:cross_sport --indirect-selection eager"),
    )
    docs = BashOperator(
        task_id="dbt_docs",
        bash_command=dbt_command("docs generate"),
    )
    triggers >> cross >> docs
