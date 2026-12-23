"""Command line entry point.

    python -m ingestion.run download tennis        # download only
    python -m ingestion.run load tennis            # load already downloaded files
    python -m ingestion.run all tennis nfl         # download + load
    python -m ingestion.run load --data-dir out/   # all sports from a directory
                                                   # (used with synthetic data)
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from . import baseball, common, nfl, tennis

SPORTS = {"tennis": tennis, "nfl": nfl, "baseball": baseball}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ingestion.run")
    parser.add_argument("action", choices=["download", "load", "all"])
    parser.add_argument("sports", nargs="*", choices=list(SPORTS))
    parser.add_argument("--data-dir", type=Path, default=None, help="base directory, one folder per sport")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    sports = args.sports or list(SPORTS)
    base = args.data_dir or common.data_dir()
    for name in sports:
        module = SPORTS[name]
        folder = base / name
        if args.action in ("download", "all"):
            module.download(folder)
        if args.action in ("load", "all"):
            conn = common.connect()
            try:
                module.load(conn, folder)
            finally:
                conn.close()


if __name__ == "__main__":
    main()
