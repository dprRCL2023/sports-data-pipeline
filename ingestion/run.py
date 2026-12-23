"""Command line entry point.

    python -m ingestion.run download tennis        # download only
    python -m ingestion.run load tennis            # load already downloaded files
    python -m ingestion.run all tennis nfl         # download + load
    python -m ingestion.run all cricket --purge    # ... then delete the downloaded files
    python -m ingestion.run load --data-dir out/   # all sports from a directory
                                                   # (used with synthetic data)
"""

from __future__ import annotations

import argparse
import logging
import shutil
from pathlib import Path

from . import baseball, basketball, common, cricket, f1, hockey, nfl, tennis

SPORTS = {
    "tennis": tennis,
    "nfl": nfl,
    "baseball": baseball,
    "basketball": basketball,
    "hockey": hockey,
    "f1": f1,
    "cricket": cricket,
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ingestion.run")
    parser.add_argument("action", choices=["download", "load", "all"])
    parser.add_argument("sports", nargs="*", choices=list(SPORTS))
    parser.add_argument("--data-dir", type=Path, default=None, help="base directory, one folder per sport")
    parser.add_argument(
        "--purge", action="store_true", help="delete the downloaded files of a sport once it is loaded"
    )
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
            if args.purge:
                shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main()
