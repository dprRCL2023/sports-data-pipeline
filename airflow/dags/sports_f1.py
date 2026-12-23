"""F1 DAG."""

from sports_common import build_sport_dag

from airflow import DAG

# The word "airflow" must appear in every DAG file: Airflow's safe mode skips files without it.
dag: DAG = build_sport_dag("f1", "Formula 1 (Jolpica API): download, load raw_f1, dbt build (tag:f1)")
