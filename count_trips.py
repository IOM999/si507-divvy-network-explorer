"""Read the January 2025 Divvy archive and report its raw trip count."""

import argparse
import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile


def count_trips(archive_path: Path) -> int:
    """Count the data rows in Divvy's January 2025 trip CSV."""
    with ZipFile(archive_path) as archive:
        with archive.open("202501-divvy-tripdata.csv") as member:
            with TextIOWrapper(member, encoding="utf-8-sig", newline="") as source:
                return sum(1 for _ in csv.DictReader(source))


def main() -> None:
    """Read the archive passed on the command line and print the count."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Path to the Divvy ZIP file")
    args = parser.parse_args()
    print(f"January 2025 Divvy trip records read: {count_trips(args.archive):,}")


if __name__ == "__main__":
    main()
