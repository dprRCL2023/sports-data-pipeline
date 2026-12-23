"""Tennis DAG (Match Charting Project, CC BY-NC-SA 4.0)."""

from sports_common import build_sport_dag

from airflow import DAG

# The word "airflow" must appear in every DAG file: Airflow's safe mode skips files without it.
dag: DAG = build_sport_dag("tennis", "Tennis: download, load raw_tennis, dbt build (tag:tennis)")
