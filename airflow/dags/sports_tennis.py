"""Tennis DAG (Match Charting Project, CC BY-NC-SA 4.0)."""

from sports_common import build_sport_dag

dag = build_sport_dag("tennis", "Tennis: download, load raw_tennis, dbt build (tag:tennis)")
