"""American football DAG (nflverse, CC BY 4.0)."""

from sports_common import build_sport_dag

dag = build_sport_dag("nfl", "NFL: download, load raw_nfl, dbt build (tag:nfl)")
