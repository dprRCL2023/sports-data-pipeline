"""Shared building blocks of the sport DAGs (kept out of the DAG files themselves)."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow.operators.bash import BashOperator

from airflow import DAG

DBT_BIN = "/home/airflow/dbt-venv/bin/dbt"
DBT_DIR = "/opt/airflow/dbt"

# Failures: 3 retries (so 4 attempts) with exponential backoff (sources are public servers, be gentle).
DEFAULT_ARGS = {
    "owner": "data-engineering",
    "retries": 3,
    "retry_delay": timedelta(minutes=2),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(minutes=20),
    "execution_timeout": timedelta(minutes=45),
}


def dbt_command(args: str, target: str) -> str:
    """Bash command running dbt with the project and profile directories of the image.

    `target` names a private artifact folder: DAGs run in parallel and must not share
    dbt's target and log directories (the project folder itself is mounted read-only).
    """
    return (
        f"{DBT_BIN} {args} --project-dir {DBT_DIR} --profiles-dir {DBT_DIR} "
        f"--target-path /tmp/dbt_target/{target} --log-path /tmp/dbt_logs/{target}"
    )


def build_and_publish(args: str, target: str) -> str:
    """dbt command followed, in the same shell command, by the publication of its results.

    The publication runs even when dbt fails (a failed test must show on the quality page),
    then the command exits with dbt's own code, so the task still fails. If dbt succeeded,
    a publication failure fails the task.
    """
    return (
        f"{dbt_command(args, target)}; rc=$?; "
        f"(cd /opt/airflow && python scripts/publish_dbt_metadata.py /tmp/dbt_target/{target}); prc=$?; "
        "if [ $rc -ne 0 ]; then exit $rc; fi; exit $prc"
    )


def build_sport_dag(sport: str, description: str) -> DAG:
    """DAG `sports_<sport>`: download, load into raw_<sport>, `dbt build --select tag:<sport>`.

    Note: the freshness task runs right after the load, on `_loaded_at`. It proves the
    ingestion ran recently (a failed or skipped load is caught), not that the source
    publishes recent matches.
    """
    with DAG(
        dag_id=f"sports_{sport}",
        description=description,
        default_args=DEFAULT_ARGS,
        schedule=None,  # triggered by sports_master_daily, or by hand
        start_date=datetime(2026, 1, 1),
        catchup=False,
        max_active_runs=1,
        tags=["sports", sport],
        doc_md=description,
    ) as dag:
        download = BashOperator(
            task_id="download",
            bash_command=f"cd /opt/airflow && python -m ingestion.run download {sport}",
        )
        load = BashOperator(
            task_id="load_raw",
            bash_command=f"cd /opt/airflow && python -m ingestion.run load {sport}",
        )
        freshness = BashOperator(
            task_id="dbt_source_freshness",
            # raw_<sport>* also matches the sources of the same sport that have a longer name
            # (raw_baseball_lahman, raw_tennis_tour)
            bash_command=dbt_command(f"source freshness --select 'source:raw_{sport}*'", sport),
        )
        build = BashOperator(
            task_id="dbt_build",
            # Also copies test results and lineage to the `meta` schema (read by the web
            # application), in the same command, so that a failed test is published too.
            bash_command=build_and_publish(f"build --select tag:{sport}", sport),
        )
        download >> load >> freshness >> build
    return dag
