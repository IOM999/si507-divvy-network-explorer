"""Explore Chicago Divvy station activity, busy connections, and routes."""

from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import BadZipFile

from bike_network import BikeNetwork
from trip_data import load_network


def _station_label(network: BikeNetwork, station_id: str) -> str:
    station = network.stations[station_id]
    return f"{station.name or 'Unnamed station'} [{station_id}]"


def main(argv: list[str] | None = None) -> int:
    """Run one terminal command against the January 2025 archive."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("202501-divvy-tripdata.zip"))
    subcommands = parser.add_subparsers(dest="command", required=True)
    station = subcommands.add_parser("station", help="Look up departures and arrivals by ID.")
    station.add_argument("station_id")
    ranking = subcommands.add_parser("ranking", help="Find the busiest directed station pairs.")
    ranking.add_argument("--limit", type=int, default=5)
    route = subcommands.add_parser("route", help="Compare fewest legs and lowest historical mean duration.")
    route.add_argument("start")
    route.add_argument("end")
    args = parser.parse_args(argv)
    if args.command == "ranking" and args.limit < 1:
        parser.error("--limit must be at least 1")

    try:
        network, stats = load_network(args.data)
    except (OSError, BadZipFile, KeyError, ValueError) as error:
        parser.exit(1, f"Could not read the Divvy archive: {error}\n")

    print(
        f"Trips: {stats.accepted:,} accepted of {stats.total:,} "
        f"(missing ride ID: {stats.missing_trip_id:,}, "
        f"missing station: {stats.missing_station:,}, "
        f"invalid duration: {stats.invalid_duration:,}, duplicates: {stats.duplicate:,})."
    )
    print(f"Network: {len(network.stations):,} stations, {network.edge_count:,} directed pairs.")

    try:
        if args.command == "station":
            item = network.stations[args.station_id]
            print(_station_label(network, args.station_id))
            print(f"Departures: {item.departures:,} | Arrivals: {item.arrivals:,}")
        elif args.command == "ranking":
            for position, (start, end, totals) in enumerate(
                network.busiest_connections(args.limit), 1
            ):
                print(
                    f"{position}. {_station_label(network, start)} -> "
                    f"{_station_label(network, end)}: {totals.trip_count:,} trips"
                )
        else:
            return _show_routes(network, args.start, args.end)
    except KeyError as error:
        parser.exit(2, f"Unknown station ID: {error.args[0]}. Try ranking to find IDs.\n")
    return 0


def _show_routes(network: BikeNetwork, start: str, end: str) -> int:
    fewest_legs = network.route(start, end)
    if fewest_legs is None:
        print("No directed path in this month's observed trips.")
        return 0

    shortest_duration = network.route(start, end, by_duration=True)
    assert shortest_duration is not None
    routes = (
        ("Fewest legs (BFS)", fewest_legs),
        ("Lowest mean duration (Dijkstra)", shortest_duration),
    )
    for label, path in routes:
        stations = " -> ".join(_station_label(network, station_id) for station_id in path)
        print(f"{label}: {stations}")
        minutes = network.route_seconds(path) / 60
        print(f"  Legs: {len(path) - 1} | Sum of historical means: {minutes:.2f} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
