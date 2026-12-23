"""Write docs/ANALYSES.md from the warehouse: one section per analysis.

Each section = the documentation header of the SQL model (question, method, limits) + the
conclusion sentence computed by `analysis_conclusions`. Nothing is typed by hand, so the
document can be regenerated after every load:

    python scripts/generate_analyses_doc.py            # reads the WAREHOUSE_* variables
"""

from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

MODELS = REPO / "dbt" / "models" / "analyses"


def header(sql_path: Path) -> str:
    """Documentation comment at the top of a model: {#- ... -#}."""
    match = re.match(r"\{#-(.*?)-#\}", sql_path.read_text(), re.S)
    return match.group(1).strip() if match else ""


def render(conclusions: dict[str, str], coverage: list[tuple]) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")  # noqa: UP017
    lines = [
        "# Analyses",
        "",
        f"Generated on {stamp} by `scripts/generate_analyses_doc.py` from the loaded warehouse.",
        "Each conclusion is computed by SQL (`dbt/models/analyses/analysis_conclusions.sql`) on the data",
        "actually loaded: nothing is written by hand, and the figures change when the data changes.",
        "",
        "Data covered when this file was generated:",
        "",
        "| Sport | Rows | Seasons |",
        "|---|---:|---|",
    ]
    lines += [f"| {sport} | {rows:,} | {first} to {last} |" for sport, rows, first, last in coverage]
    lines += [
        "",
        "Note: the baseball range is not continuous. Retrosheet game logs for **1966 to 2022 are",
        "missing** (source unreachable at load time), so \"1871 to 2025\" means seasons 1871-1965 and",
        "2023-2025 for games. Lahman (yearly statistics) is complete. See the README.",
    ]
    for path in sorted(MODELS.glob("an_*.sql")):
        lines += ["", f"## {path.stem}", "", f"Model: `dbt/models/analyses/{path.name}`", ""]
        lines += ["```text", header(path), "```", ""]
        lines += [f"**Conclusion (computed):** {conclusions.get(path.stem, 'not built')}"]
    return "\n".join(lines) + "\n"


def main() -> int:
    from ingestion import common

    conn = common.connect()
    try:
        with conn.cursor() as cur:
            cur.execute("select analysis_id, conclusion from analyses.analysis_conclusions")
            conclusions = dict(cur.fetchall())
            cur.execute(
                "select sport, row_count, first_season, last_season "
                "from marts.mart_statut_sports order by sport"
            )
            coverage = cur.fetchall()
    finally:
        conn.close()
    out = REPO / "docs" / "ANALYSES.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(conclusions, coverage))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
