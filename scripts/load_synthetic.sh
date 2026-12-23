#!/usr/bin/env bash
# Generate the synthetic datasets, load them into the warehouse, run dbt build.
# Environment: WAREHOUSE_HOST/PORT/DB/USER/PASSWORD (see .env.example). Used by CI.
# Usage: scripts/load_synthetic.sh [output-dir]
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-$(mktemp -d)}"
python -m ingestion.synthetic "$OUT"
python -m ingestion.run load --data-dir "$OUT"
cd dbt
dbt build --vars '{volume_profile: synthetic}'
