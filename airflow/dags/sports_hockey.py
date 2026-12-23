"""Hockey DAG."""

from sports_common import build_sport_dag

from airflow import DAG

# The word "airflow" must appear in every DAG file: Airflow's safe mode skips files without it.
dag: DAG = build_sport_dag(
    "hockey", "Ice hockey (NHL schedule and scores): download, load raw_hockey, dbt build (tag:hockey)"
)
