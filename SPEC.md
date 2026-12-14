# Historical Bike-Share Network Explorer

## 1. What the system does

The program reads Chicago Divvy's January 2025 trip archive. The terminal
supports three commands:

- `station <id>` reports how many accepted trips started and ended at a station.
  A round trip counts once in each total.
- `ranking --limit <n>` shows up to n directed station pairs, ordered by
  decreasing trip count. Ties use ascending start ID, then end ID. The two
  directions are counted separately, and round trips are included.
- `route <start> <end>` displays a path with the fewest legs and a path with
  the lowest sum of mean leg durations. Every leg must have occurred in that
  direction in the dataset. An unreachable destination gives a no-path
  message. A station routed to itself needs zero legs. An unknown ID gives
  an error. If several paths share the best value, any one is sufficient.

The route output is an analysis of historical observations. It does not
estimate current bike availability, transfer times, or a navigable street
route.

## 2. Data contract

The source is the [Divvy System Data page](https://divvybikes.com/system-data)
and its [January 2025 archive](https://divvy-tripdata.s3.amazonaws.com/202501-divvy-tripdata.zip),
provided by Divvy under its [data license agreement](https://divvybikes.com/data-license-agreement).
Use the matching CSV member inside the ZIP. It has a header, UTF-8 text,
and local timestamps that can be parsed as ISO-style date/times.

The program uses the ride ID, beginning and ending timestamps, station IDs,
and station names. IDs and names are stripped of surrounding whitespace.
Stations are identified by ID. The display name is the first nonempty name
observed in the accepted data, when available.

Rows are rejected in this order: blank ride ID, blank start or end station
ID, missing or unparseable times or nonpositive duration, and repeated ride
ID. The first valid instance of a ride ID is kept. Each row contributes to
exactly one outcome count. A connection stores its trip count and the sum
of trip durations in seconds. Its weight is the sum divided by the count.
Bikes or trips without two station IDs are outside this analysis, and
January alone does not describe other seasons.

## 3. Data structure and algorithm decision

A station is a node in a directed graph. An observed start/end pair is an
edge. A nested dictionary stores only the edges that actually exist. A
dense adjacency matrix would reserve an entry for every possible pair,
including the pairs with zero trips. Both representations can store the
same counts and duration means.

The January graph has 1,063 stations and 29,540 directed pairs, including
round trips. Only 2.61% of the 1,129,969 possible cells are occupied.

Let R be the input row count, V the station count, and E the count of
distinct directed pairs. Expected dictionary operations are constant time.
Both designs precompute station totals and keep a set of accepted ride IDs.

| Operation | Adjacency lists | Dense matrix alternative |
|---|---|---|
| Read and build | O(R + V + E) time | O(R + V²) time |
| Stored graph, after reading | O(V + E) space | O(V²) space |
| Look up station totals | O(1) expected | O(1) expected with an ID index |
| Rank pairs | O(V + E log(E + 1)) time | O(V² + E log(E + 1)) time |
| Find fewest legs with BFS | O(V + E) time | O(V²) time |
| Find lowest mean duration | O(V + E log(E + 1)) time with a heap | O(V²) time by scanning rows and distances |

As the file is read, deduplication temporarily uses O(R) additional space.
The command-line interface builds the graph on each invocation, so actual
end-to-end command time includes loading the data. The graph can answer
multiple queries without rebuilding when used from Python.

BFS treats each trip leg as one move. Dijkstra uses positive historical
mean times. If A to C takes 10 minutes on average, but A to B takes one
minute and B to C takes two, BFS takes the direct leg and Dijkstra chooses
the two-leg path. They optimize different quantities.

## 4. Falsification line

If the duration-based route returns the direct 10-minute leg on a graph
with a 3-minute two-leg alternative, the route contract is broken.
