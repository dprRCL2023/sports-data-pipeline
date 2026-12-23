"""Master DAG: runs the seven sport DAGs, then the cross-sport mart and the analyses.

    trigger_tennis ... trigger_cricket (7 sports)
        >-- all must succeed --> dbt_cross_sport --> dbt_analyses --> dbt_docs --> publish_dbt_metadata

The sport DAGs run in parallel as far as the Airflow parallelism (16 in docker-compose.yml)
allows: the 7 waiting triggers hold 7 slots, which leaves 9 for the tasks of the sport DAGs.
If one sport fails (after its own retries), the cross-sport mart and the analyses are not built,
so they never mix fresh and half-updated data.
"""

from datetime import datetime, timedelta

from airflow.operators.bash import BashOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from sports_common import DEFAULT_ARGS, dbt_command

from airflow import DAG

SPORTS = ["tennis", "nfl", "baseball", "basketball", "hockey", "f1", "cricket"]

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
            poke_interval=20,
            reset_dag_run=True,
            failed_states=["failed"],
            # The child DAG already retries its own tasks: never relaunch the whole child here.
            retries=0,
            execution_timeout=timedelta(hours=3),
        )
        for sport in SPORTS
    ]
    # eager: the singular tests that compare the cross mart with each sport run here.
    cross = BashOperator(
        task_id="dbt_cross_sport",
        bash_command=dbt_command("build --select tag:cross_sport --indirect-selection eager", "master"),
    )
    # The twelve cross-sport analyses and their conclusions (they read marts of several sports).
    analyses = BashOperator(
        task_id="dbt_analyses",
        bash_command=dbt_command("build --select tag:analyses --indirect-selection eager", "master"),
    )
    docs = BashOperator(
        task_id="dbt_docs",
        bash_command=dbt_command("docs generate", "master"),
    )
    # After `docs generate` the manifest is complete: publish lineage and test results for the web app.
    publish = BashOperator(
        task_id="publish_dbt_metadata",
        bash_command="cd /opt/airflow && python scripts/publish_dbt_metadata.py /tmp/dbt_target/master",
    )
    triggers >> cross >> analyses >> docs >> publish
