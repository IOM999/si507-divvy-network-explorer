# Historical Bike-Share Network Explorer

Explore Chicago's January 2025 Divvy records by station activity, busiest
directed pairs, or paths between stations.

## Run locally

From the repository folder, use Python 3.9 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
curl -fL https://divvy-tripdata.s3.amazonaws.com/202501-divvy-tripdata.zip -o 202501-divvy-tripdata.zip
python -m pytest -q
python explore.py --help
python explore.py ranking --limit 5
```

Use station IDs printed in brackets by the ranking to look up a
station or compare routes. For example:

```sh
python explore.py station KA1503000014
python explore.py route 13217 13216
```

The January archive has 138,689 rows; 101,240 have usable station IDs and
are accepted. For the example route, BFS uses one leg (10.11 minutes of
historical mean duration), and Dijkstra uses two legs (6.31 minutes).

If the ZIP is elsewhere, put `--data /path/to/archive.zip` before the
subcommand. To reproduce the original raw trip count:

```sh
python count_trips.py 202501-divvy-tripdata.zip
```

Tests use small local fixtures and do not require the ZIP or an internet
connection once pytest is installed. For the algorithm comparison shown
in the project, run:

```sh
python -m pytest -q tests/test_explorer.py::test_fewer_legs_and_lower_duration_are_different_paths
```

Historical paths summarize Divvy trips. They do not provide navigation or
live availability. See [SPEC.md](SPEC.md) for the data and routing contract.
Data is supplied by [Divvy](https://divvybikes.com/system-data) under its
[data license agreement](https://divvybikes.com/data-license-agreement).
