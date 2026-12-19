"""Run with python -m unittest -v from the repository root."""

import io
import math
import random
import unittest
from contextlib import redirect_stdout

from dijkstra import Graph, PriorityQueue, create_sample_graph


class ShortestPathTests(unittest.TestCase):
    def test_parallel_edges_in_undirected_graph(self):
        graph = Graph(5)
        for edge in [(0, 1, 10), (0, 4, 5), (1, 2, 1), (1, 4, 2),
                     (2, 3, 4), (3, 0, 7), (3, 2, 6), (4, 1, 3),
                     (4, 2, 9), (4, 3, 2)]:
            graph.add_edge(*edge)
        distances, previous = graph.dijkstra(0)
        # The reverse edge 4 -> 1 costs 2. Vertex 3 has two equally good paths.
        self.assertEqual(distances, [0, 7, 8, 7, 5])
        self.assertEqual(graph.reconstruct_path(previous, 0, 2), [0, 4, 1, 2])
        self.assertIn(graph.reconstruct_path(previous, 0, 3), ([0, 3], [0, 4, 3]))

    def test_sample_graph(self):
        with redirect_stdout(io.StringIO()):
            graph = create_sample_graph()
        distances, previous = graph.dijkstra(0)
        self.assertEqual(distances, [0, 3, 2, 8, 10, 13])
        self.assertEqual(graph.reconstruct_path(previous, 0, 5), [0, 2, 1, 3, 4, 5])

    def test_directed_edges_and_stale_entries(self):
        graph = Graph(4, directed=True)
        for edge in [(0, 1, 1), (0, 2, 4), (1, 2, 2), (1, 3, 6), (2, 3, 3)]:
            graph.add_edge(*edge)
        distances, previous = graph.dijkstra(0)
        self.assertEqual(distances, [0, 1, 3, 6])
        self.assertEqual(graph.reconstruct_path(previous, 0, 3), [0, 1, 2, 3])
        self.assertEqual(graph.dijkstra(3)[0], [math.inf, math.inf, math.inf, 0])

    def test_disconnected_components(self):
        graph = Graph(4)
        graph.add_edge(0, 1, 3)
        graph.add_edge(2, 3, 1)
        distances, previous = graph.dijkstra(0)
        self.assertEqual(distances, [0, 3, math.inf, math.inf])
        self.assertIsNone(graph.reconstruct_path(previous, 0, 3))

    def test_single_vertex(self):
        graph = Graph(1)
        distances, previous = graph.dijkstra(0)
        self.assertEqual(distances, [0])
        self.assertEqual(graph.reconstruct_path(previous, 0, 0), [0])

    def test_zero_cycle_and_self_loop(self):
        graph = Graph(3)
        graph.add_edge(0, 0, 0)
        graph.add_edge(0, 1, 0)
        graph.add_edge(1, 2, 2.5)
        distances, previous = graph.dijkstra(0)
        self.assertEqual(distances, [0, 0, 2.5])
        self.assertEqual(graph.reconstruct_path(previous, 0, 2), [0, 1, 2])

    def test_invalid_vertices(self):
        with self.assertRaises(ValueError):
            Graph(0)
        graph = Graph(3)
        for vertex in (-1, 3):
            with self.subTest(vertex=vertex):
                with self.assertRaises(ValueError):
                    graph.dijkstra(vertex)
                with self.assertRaises(ValueError):
                    graph.add_edge(vertex, 0, 1)
                with self.assertRaises(ValueError):
                    graph.add_edge(0, vertex, 1)
                with self.assertRaises(ValueError):
                    graph.reconstruct_path([None] * 3, 0, vertex)

    def test_invalid_weights(self):
        graph = Graph(2)
        for weight in (-1, math.inf, -math.inf, math.nan):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                graph.add_edge(0, 1, weight)

    def test_trace_is_optional(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 5)
        output = io.StringIO()
        with redirect_stdout(output):
            reference = graph.dijkstra(0)
            self.assertEqual(output.getvalue(), "")
            self.assertEqual(graph.dijkstra(0, trace=True), reference)
        self.assertIn("Step 2", output.getvalue())

    def test_complete_graph(self):
        graph = Graph(100)
        for u in range(100):
            for v in range(u + 1, 100):
                graph.add_edge(u, v, v - u)
        self.assertEqual(graph.dijkstra(0)[0], list(range(100)))


    def test_predecessor_validation(self):
        graph = Graph(3)
        for chain in ([None], [None, 2, 1], [None, 0, -1], [None, 0, 3]):
            with self.subTest(chain=chain), self.assertRaises(ValueError):
                graph.reconstruct_path(chain, 0, 2)
        self.assertEqual(graph.reconstruct_path([None, 0, 1], 1, 2), [1, 2])

    def test_against_floyd_warshall(self):
        """Check every source and destination using independent all-pairs distances."""
        rng = random.Random(2103)
        for directed in (False, True):
            for n in range(2, 10):
                graph = Graph(n, directed=directed)
                cost = [[math.inf] * n for _ in range(n)]
                for u in range(n):
                    cost[u][u] = 0
                for _ in range(n * 2):
                    u, v, w = rng.randrange(n), rng.randrange(n), rng.randrange(8)
                    graph.add_edge(u, v, w)
                    cost[u][v] = min(cost[u][v], w)
                    if not directed:
                        cost[v][u] = min(cost[v][u], w)
                best = [row[:] for row in cost]
                for k in range(n):
                    for i in range(n):
                        for j in range(n):
                            best[i][j] = min(best[i][j], best[i][k] + best[k][j])
                for src in range(n):
                    with self.subTest(directed=directed, n=n, src=src):
                        distances, previous = graph.dijkstra(src)
                        self.assertEqual(distances, best[src])
                        for dst, expected in enumerate(best[src]):
                            path = graph.reconstruct_path(previous, src, dst)
                            if expected == math.inf:
                                self.assertIsNone(path)
                            else:
                                self.assertEqual((path[0], path[-1]), (src, dst))
                                total = sum(cost[a][b] for a, b in zip(path, path[1:]))
                                self.assertEqual(total, expected)


class PriorityQueueTests(unittest.TestCase):
    def test_extraction_order_and_empty_queue(self):
        queue = PriorityQueue()
        for value in [5, 1, 3, 2, 4]:
            queue.insert(value, str(value))
        self.assertEqual([queue.extract_min() for _ in range(5)],
                         [(i, str(i)) for i in range(1, 6)])
        self.assertTrue(queue.is_empty())
        self.assertIsNone(queue.extract_min())

    def test_decrease_key(self):
        queue = PriorityQueue()
        queue.insert(3, "A")
        queue.insert(9, "B")
        queue.decrease_key("B", 1)
        self.assertEqual(queue.extract_min(), (1, "B"))


if __name__ == "__main__":
    unittest.main()
