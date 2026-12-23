"""Baseball DAG (Retrosheet game logs)."""

from sports_common import build_sport_dag

dag = build_sport_dag("baseball", "Baseball: download, load raw_baseball, dbt build (tag:baseball)")
