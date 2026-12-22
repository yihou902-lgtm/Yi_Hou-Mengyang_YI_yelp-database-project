"""Shared input discovery for the full Yelp imports and recommendation sample."""
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def input_files(*tables):
    parser = argparse.ArgumentParser(description="Locate extracted Yelp JSON files.")
    parser.add_argument("--data-dir", type=Path, default=os.environ.get("YELP_DATA_DIR") or ROOT / "archive",
                        help="Folder containing Yelp JSON files (default: YELP_DATA_DIR or project/archive)")
    parser.add_argument("--check", action="store_true", help="Check input paths and exit before connecting to MySQL")
    if len(tables) == 1:
        parser.add_argument("--file", type=Path, help="Use a specific JSON file instead of the standard filename")
    args = parser.parse_args()
    folder = args.data_dir.expanduser().resolve()
    override = getattr(args, "file", None)
    files = {table: (override or folder / f"yelp_academic_dataset_{table}.json").expanduser().resolve()
             for table in tables}
    missing = False
    for path in files.values():
        try:
            with path.open("rb") as source:
                if not source.read(1):
                    raise ValueError("empty file")
        except (OSError, ValueError) as exc:
            print(f"Cannot read {path} ({exc})")
            missing = True
        else:
            print(f"Found {path}")
    if missing:
        parser.error("Extract the Yelp JSON files into project/archive or specify --data-dir /path/to/data.")
    if args.check:
        raise SystemExit(0)
    return files


if __name__ == "__main__":
    input_files("business", "user", "review", "checkin")
