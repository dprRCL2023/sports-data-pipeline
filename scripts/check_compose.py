"""Static validation of docker-compose.yml when `docker compose config` is unavailable.

Checks: valid YAML, every published port is bound to 127.0.0.1, passwords come from
the environment (no literal secret), every named volume is declared.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

COMPOSE = Path(__file__).resolve().parent.parent / "docker-compose.yml"


def main() -> int:
    data = yaml.safe_load(COMPOSE.read_text())
    problems = []
    for name, svc in data["services"].items():
        for port in svc.get("ports", []):
            if not str(port).startswith("127.0.0.1:"):
                problems.append(f"{name}: port {port} is not bound to 127.0.0.1")
        for vol in svc.get("volumes", []):
            src = str(vol).split(":")[0]
            if not src.startswith((".", "/")) and src not in data["volumes"]:
                problems.append(f"{name}: volume {src} is not declared")
    for match in re.finditer(r"^\s*\w*PASSWORD\w*:\s*(\S+)", COMPOSE.read_text(), re.M):
        if "${" not in match.group(1):
            problems.append(f"literal password value: {match.group(0)}")
    print("services:", ", ".join(sorted(data["services"])))
    print("volumes:", ", ".join(sorted(data["volumes"])))
    for p in problems:
        print("PROBLEM:", p)
    if not problems:
        print("OK: compose file is valid YAML, ports on 127.0.0.1, no literal password")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
