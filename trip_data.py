"""Read the Divvy trip archive and clean rows before building the network."""

import csv
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

from bike_network import BikeNetwork

CSV_MEMBER = "202501-divvy-tripdata.csv"
REQUIRED_COLUMNS = {
    "ride_id", "started_at", "ended_at", "start_station_id",
    "end_station_id", "start_station_name", "end_station_name",
}


@contextmanager
def trip_rows(archive_path: Path):
    """Yield a CSV reader while the named member of the archive is open."""
    with ZipFile(archive_path) as archive, archive.open(CSV_MEMBER) as member:
        with TextIOWrapper(member, encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            missing = REQUIRED_COLUMNS.difference(reader.fieldnames or [])
            if missing:
                raise ValueError("Missing CSV columns: " + ", ".join(sorted(missing)))
            yield reader


@dataclass
class LoadStats:
    """Each input row contributes to exactly one outcome count."""

    accepted: int = 0
    missing_trip_id: int = 0
    missing_station: int = 0
    invalid_duration: int = 0
    duplicate: int = 0

    @property
    def total(self) -> int:
        return (
            self.accepted + self.missing_trip_id + self.missing_station
            + self.invalid_duration + self.duplicate
        )


def load_network(archive_path: Path) -> tuple[BikeNetwork, LoadStats]:
    """Accept the first valid row of each ride ID and account for exclusions."""
    network = BikeNetwork()
    stats = LoadStats()
    ride_ids = set()
    with trip_rows(archive_path) as rows:
        for row in rows:
            trip_id = (row["ride_id"] or "").strip()
            start = (row["start_station_id"] or "").strip()
            end = (row["end_station_id"] or "").strip()
            if not trip_id:
                stats.missing_trip_id += 1
                continue
            if not start or not end:
                stats.missing_station += 1
                continue
            try:
                start_time = datetime.fromisoformat(row["started_at"] or "")
                end_time = datetime.fromisoformat(row["ended_at"] or "")
                seconds = (end_time - start_time).total_seconds()
            except (TypeError, ValueError):
                seconds = 0
            if seconds <= 0:
                stats.invalid_duration += 1
                continue
            if trip_id in ride_ids:
                stats.duplicate += 1
                continue
            ride_ids.add(trip_id)
            network.add_trip(
                start, end, (row["start_station_name"] or "").strip(),
                (row["end_station_name"] or "").strip(), seconds,
            )
            stats.accepted += 1
    return network, stats
