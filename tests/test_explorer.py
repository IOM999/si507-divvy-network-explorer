"""Check graph behavior, data cleaning, and the terminal entry point."""

import csv
from io import StringIO
from zipfile import ZipFile

import pytest

from bike_network import BikeNetwork
from count_trips import count_trips
from explore import main
from trip_data import CSV_MEMBER, load_network

COLUMNS = [
    "ride_id", "started_at", "ended_at", "start_station_id",
    "end_station_id", "start_station_name", "end_station_name",
]


def ride(ride_id, start, end, duration="00:05:00"):
    return (
        ride_id, "2025-01-01T00:00:00", f"2025-01-01T{duration}",
        start, end, f"Station {start}", f"Station {end}",
    )


def make_archive(path, rows, columns=COLUMNS):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(columns)
    writer.writerows(rows)
    with ZipFile(path, "w") as archive:
        archive.writestr(CSV_MEMBER, output.getvalue())
    return path


@pytest.fixture
def route_network():
    network = BikeNetwork()
    for start, end, seconds in [
        ("A", "C", 720), ("A", "C", 480), ("A", "B", 60), ("B", "C", 120),
    ]:
        network.add_trip(start, end, start, end, seconds)
    return network


def test_fewer_legs_and_lower_duration_are_different_paths(route_network):
    assert route_network.route("A", "C") == ["A", "C"]
    path = route_network.route("A", "C", by_duration=True)
    assert path == ["A", "B", "C"]
    assert route_network.route_seconds(path) == 180
    assert route_network.route_seconds(["A", "C"]) == 600


@pytest.mark.parametrize("by_duration", [False, True])
def test_direction_self_path_and_unknown_station(route_network, by_duration):
    assert route_network.route("C", "A", by_duration=by_duration) is None
    assert route_network.route("A", "A", by_duration=by_duration) == ["A"]
    with pytest.raises(KeyError, match="missing"):
        route_network.route("A", "missing", by_duration=by_duration)


def test_station_counts_and_ranking_use_observed_direction(route_network):
    route_network.add_trip("A", "A", "A", "A", 240)
    route_network.add_trip("C", "A", "C", "A", 300)
    assert (route_network.stations["A"].departures, route_network.stations["A"].arrivals) == (4, 2)
    top = route_network.busiest_connections(3)
    assert [(start, end, total.trip_count) for start, end, total in top] == [
        ("A", "C", 2), ("A", "A", 1), ("A", "B", 1),
    ]


def test_exclusions_and_first_valid_copy_of_ride(tmp_path):
    rows = [
        ride("", "A", "B"),
        ride("valid-later", "A", ""),
        ride("valid-later", "A", "B"),
        ride("valid-later", "B", "A"),
        ride("zero", "A", "B", duration="00:00:00"),
        ride("bad-time", "C", "A", duration="bad"),
        ride("another", "A", "B"),
    ]
    archive = make_archive(tmp_path / "trips.zip", rows)
    network, stats = load_network(archive)
    assert (stats.accepted, stats.missing_trip_id, stats.missing_station,
            stats.invalid_duration, stats.duplicate) == (2, 1, 1, 2, 1)
    assert count_trips(archive) == stats.total == len(rows)
    assert set(network.stations) == {"A", "B"}
    assert network.outgoing["A"]["B"].trip_count == 2
    assert network.outgoing["B"] == {}


def test_invalid_csv_header_reports_the_missing_column(tmp_path):
    archive = make_archive(tmp_path / "trips.zip", [], columns=["ride_id"])
    with pytest.raises(ValueError, match="end_station_id"):
        load_network(archive)


def test_all_terminal_commands(tmp_path, capsys):
    archive = make_archive(
        tmp_path / "trips.zip",
        [ride("1", "A", "C"), ride("2", "A", "B", "00:01:00"), ride("3", "B", "C", "00:01:00")],
    )
    base = ["--data", str(archive)]
    assert main(base + ["station", "A"]) == 0
    assert "Departures: 2 | Arrivals: 0" in capsys.readouterr().out

    assert main(base + ["ranking", "--limit", "1"]) == 0
    ranking = capsys.readouterr().out
    assert "Station A [A] -> Station B [B]: 1 trips" in ranking
    assert "2. Station" not in ranking

    assert main(base + ["route", "A", "C"]) == 0
    route = capsys.readouterr().out
    assert "Fewest legs (BFS): Station A [A] -> Station C [C]" in route
    assert "Lowest mean duration (Dijkstra): Station A [A] -> Station B [B] -> Station C [C]" in route
    assert "2.00 min" in route


def test_unknown_station_and_missing_input_are_reported(tmp_path, capsys):
    archive = make_archive(tmp_path / "trips.zip", [ride("1", "A", "B")])
    with pytest.raises(SystemExit) as unknown:
        main(["--data", str(archive), "station", "missing"])
    assert unknown.value.code == 2
    assert "Unknown station ID: missing" in capsys.readouterr().err

    with pytest.raises(SystemExit) as missing:
        main(["--data", str(tmp_path / "absent.zip"), "ranking"])
    assert missing.value.code == 1
    assert "Could not read the Divvy archive" in capsys.readouterr().err
