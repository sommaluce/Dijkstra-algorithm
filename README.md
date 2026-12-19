# Dijkstra’s shortest paths

[![Python tests](https://github.com/sommaluce/Dijkstra-algorithm/actions/workflows/tests.yml/badge.svg)](https://github.com/sommaluce/Dijkstra-algorithm/actions/workflows/tests.yml)

A Python implementation of Dijkstra’s algorithm with an adjacency list and a binary min-heap built from scratch. Run it interactively to watch distances change, or import `Graph` to compute routes without printing the trace.

## Try the six-vertex example

From the repository root, run the following with Python 3. No third-party packages are needed.

~~~sh
python3 dijkstra.py
~~~

Choose **2** to start at A. The graph is undirected. Each edge label gives its cost.

~~~mermaid
graph LR
    A ---|4| B
    A ---|2| C
    B ---|1| C
    B ---|5| D
    C ---|8| D
    C ---|10| E
    D ---|2| E
    D ---|6| F
    E ---|3| F
~~~

**Why does the cheapest route to F take five edges?** The direct edge from A to B costs 4, but going through C costs 3. Later, going from D to F through E saves another unit. The resulting route **A → C → B → D → E → F** costs **13**.

| Destination | A | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- | --- |
| Cost from A | 0 | 3 | 2 | 8 | 10 | 13 |

Choose **1** to enter your own graph. Use zero-based vertex numbers and enter one edge at a time as `start end weight`, for example `0 1 2.5`. Weights must be finite and non-negative.

## Use the graph in Python

~~~python
from dijkstra import Graph

graph = Graph(4, directed=True)
graph.add_edge(0, 1, 6)
graph.add_edge(0, 2, 2)
graph.add_edge(2, 1, 1)

distances, previous = graph.dijkstra(0)
assert distances[1] == 3
assert graph.reconstruct_path(previous, 0, 1) == [0, 2, 1]
assert graph.reconstruct_path(previous, 0, 3) is None
~~~

An unreachable vertex has distance `math.inf` and no path. Pass `trace=True` to see which vertex the algorithm processes next. When two routes tie, the algorithm keeps the first one it found.

## How the heap handles a better route

In the Python example, the heap first holds a route to vertex 1 costing 6. Visiting vertex 2 reveals a route costing 3. The algorithm pushes a new entry and skips the old one when it comes out of the heap. This avoids a linear search for the original entry.

For *V* vertices and *E* edges, the search takes **O(V + E log(E + 2))** time and **O(V + E)** auxiliary space in the worst case. These bounds include queued alternatives and exclude printing paths. Reconstructing one path takes time proportional to its length.

## Verification

~~~sh
python3 -m unittest -v test_dijkstra
~~~

The 12 tests cover directed and undirected edges, parallel edges, equal-cost routes, disconnected components, zero-cost cycles, invalid inputs, heap operations and a 100-vertex complete graph. [GitHub Actions](https://github.com/sommaluce/Dijkstra-algorithm/actions) also runs the interactive example and checks the route to F.

---

Originally developed for the CSC2103 group project, Problem 2. The interactive demonstration and custom heap are retained here alongside the automated tests.
