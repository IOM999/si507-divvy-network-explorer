"""Directed station network built from observed Divvy trips."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush


@dataclass
class Station:
    """A station has a nonempty ID and nonnegative trip counts.

    A trip starting and ending here counts as both a departure and an arrival.
    """

    station_id: str
    name: str
    departures: int = 0
    arrivals: int = 0


@dataclass
class TripTotals:
    """Every stored connection contains at least one positive-duration trip."""

    trip_count: int
    total_seconds: float

    @property
    def mean_seconds(self) -> float:
        return self.total_seconds / self.trip_count


class BikeNetwork:
    """Index station IDs and their outgoing connections.

    Every connection joins known stations and represents trips in one direction.
    """

    def __init__(self) -> None:
        self.stations: dict[str, Station] = {}
        self.outgoing: dict[str, dict[str, TripTotals]] = {}

    def _station(self, station_id: str, name: str) -> Station:
        station = self.stations.get(station_id)
        if station is None:
            station = Station(station_id, name)
            self.stations[station_id] = station
            self.outgoing[station_id] = {}
        elif not station.name and name:
            station.name = name
        return station

    def add_trip(
        self, start: str, end: str, start_name: str, end_name: str, seconds: float
    ) -> None:
        """Record a validated trip with nonempty endpoint IDs and positive duration."""
        self._station(start, start_name).departures += 1
        self._station(end, end_name).arrivals += 1
        connections = self.outgoing[start]
        totals = connections.get(end)
        if totals is None:
            connections[end] = TripTotals(1, seconds)
        else:
            totals.trip_count += 1
            totals.total_seconds += seconds

    def busiest_connections(self, limit: int) -> list[tuple[str, str, TripTotals]]:
        """Return the busiest directed pairs, breaking ties by station IDs."""
        pairs = [
            (start, end, totals)
            for start, neighbors in self.outgoing.items()
            for end, totals in neighbors.items()
        ]
        pairs.sort(key=lambda pair: (-pair[2].trip_count, pair[0], pair[1]))
        return pairs[:limit]

    def route(self, start: str, end: str, *, by_duration: bool = False) -> list[str] | None:
        """Find a path by hop count or by summed mean trip duration."""
        if start not in self.stations:
            raise KeyError(start)
        if end not in self.stations:
            raise KeyError(end)

        if by_duration:
            previous = self._dijkstra(start, end)
        else:
            previous = self._bfs(start, end)
        if end not in previous:
            return None

        path = [end]
        while (parent := previous[path[-1]]) is not None:
            path.append(parent)
        path.reverse()
        return path

    def _bfs(self, start: str, end: str) -> dict[str, str | None]:
        previous = {start: None}
        queue = deque([start])
        while queue:
            station = queue.popleft()
            if station == end:
                break
            for neighbor in self.outgoing[station]:
                if neighbor not in previous:
                    previous[neighbor] = station
                    queue.append(neighbor)
        return previous

    def _dijkstra(self, start: str, end: str) -> dict[str, str | None]:
        previous = {start: None}
        distances = {start: 0.0}
        heap = [(0.0, start)]
        while heap:
            distance, station = heappop(heap)
            if distance > distances[station]:
                continue
            if station == end:
                return previous
            for neighbor, totals in self.outgoing[station].items():
                candidate = distance + totals.mean_seconds
                if candidate < distances.get(neighbor, float("inf")):
                    distances[neighbor] = candidate
                    previous[neighbor] = station
                    heappush(heap, (candidate, neighbor))
        return previous

    def route_seconds(self, path: list[str]) -> float:
        """Sum the historical mean duration of every leg in a path."""
        return sum(
            self.outgoing[start][end].mean_seconds for start, end in zip(path, path[1:])
        )

    @property
    def edge_count(self) -> int:
        return sum(len(neighbors) for neighbors in self.outgoing.values())
