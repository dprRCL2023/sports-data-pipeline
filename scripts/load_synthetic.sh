#!/usr/bin/env bash
# Generate the synthetic datasets, load them into a SEPARATE database, run dbt build.
#
# Prerequisites: a PostgreSQL reachable with the WAREHOUSE_* variables (the compose
# warehouse is enough), and the Python dependencies:
#     python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
#
# Settings: WAREHOUSE_HOST/PORT/USER/PASSWORD come from the environment or from the
# local settings file (variables already set win). With the compose stack, the
# published port is 5433:
#     cp .env.example .env && docker compose up -d warehouse && scripts/load_synthetic.sh
#
# The data goes to the database SYNTHETIC_DB (default: warehouse_synthetic), created if
# needed, so the real data loaded by Airflow in WAREHOUSE_DB is never overwritten (the
# synthetic files reuse the names of the real source files).
#
# Usage: scripts/load_synthetic.sh [output-dir]
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

SETTINGS=".env"
if [ -f "$SETTINGS" ]; then
  while IFS='=' read -r key value; do
    case "$key" in '' | \#*) continue ;; esac
    if [ -z "${!key+x}" ]; then export "$key=$value"; fi
  done < "$SETTINGS"
fi
export WAREHOUSE_PASSWORD="${WAREHOUSE_PASSWORD:?set WAREHOUSE_PASSWORD (environment or local settings file)}"
command -v dbt >/dev/null || { echo "dbt not found: pip install -r requirements-dev.txt" >&2; exit 1; }

export WAREHOUSE_DB="${SYNTHETIC_DB:-warehouse_synthetic}"
OUT="${1:-$(mktemp -d)}"

python scripts/create_database.py "$WAREHOUSE_DB"
python -m ingestion.synthetic "$OUT"
python -m ingestion.run load --data-dir "$OUT"
cd dbt
dbt build --vars '{volume_profile: synthetic}'
