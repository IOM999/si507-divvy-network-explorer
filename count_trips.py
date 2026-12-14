"""Read the January 2025 Divvy archive and report its raw trip count."""

import argparse
from pathlib import Path
from trip_data import trip_rows


def count_trips(archive_path: Path) -> int:
    """Count the data rows in Divvy's January 2025 trip CSV."""
    with trip_rows(archive_path) as rows:
        return sum(1 for _ in rows)


def main() -> None:
    """Read the archive passed on the command line and print the count."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Path to the Divvy ZIP file")
    args = parser.parse_args()
    print(f"January 2025 Divvy trip records read: {count_trips(args.archive):,}")


if __name__ == "__main__":
    main()
