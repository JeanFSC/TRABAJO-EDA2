import unittest

from programa.coloring import (
    dsatur,
    greedy_sequential,
    validate_coloring,
    welsh_powell,
)
from programa.graph import Graph


ALGORITHMS = (greedy_sequential, welsh_powell, dsatur)


def build_graph(vertices, edges):
    graph = Graph()
    for vertex in vertices:
        graph.add_vertex(vertex)
    for origin, destination in edges:
        graph.add_edge(origin, destination)
    return graph


class ColoringTests(unittest.TestCase):
    def assert_all_valid_with_count(self, graph, expected_count):
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(graph)
                self.assertTrue(validate_coloring(graph, result.colors))
                self.assertEqual(result.color_count, expected_count)
                self.assertGreaterEqual(result.operations, 0)

    def test_empty_graph_uses_zero_colors(self):
        self.assert_all_valid_with_count(Graph(), 0)

    def test_isolated_vertex_uses_one_color(self):
        self.assert_all_valid_with_count(build_graph(["A"], []), 1)

    def test_path_uses_two_colors(self):
        graph = build_graph(["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "D")])
        self.assert_all_valid_with_count(graph, 2)

    def test_even_cycle_uses_two_colors(self):
        graph = build_graph(
            ["A", "B", "C", "D"],
            [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
        )
        self.assert_all_valid_with_count(graph, 2)

    def test_triangle_uses_three_colors(self):
        graph = build_graph(["A", "B", "C"], [("A", "B"), ("B", "C"), ("C", "A")])
        self.assert_all_valid_with_count(graph, 3)

    def test_complete_graph_uses_one_color_per_vertex(self):
        vertices = ["A", "B", "C", "D"]
        edges = [(vertices[i], vertices[j]) for i in range(4) for j in range(i + 1, 4)]
        self.assert_all_valid_with_count(build_graph(vertices, edges), 4)

    def test_disconnected_graph_uses_maximum_component_count(self):
        graph = build_graph(["A", "B", "C", "D", "E"], [("A", "B"), ("C", "D"), ("D", "E"), ("E", "C")])
        self.assert_all_valid_with_count(graph, 3)

    def test_algorithms_have_deterministic_tie_breaks(self):
        graph = build_graph(["A", "B", "C"], [("A", "B"), ("B", "C")])
        self.assertEqual(greedy_sequential(graph).colors, {"A": 1, "B": 2, "C": 1})
        self.assertEqual(welsh_powell(graph).colors, {"A": 2, "B": 1, "C": 2})
        self.assertEqual(dsatur(graph).colors, {"A": 2, "B": 1, "C": 2})

    def test_validator_rejects_missing_invalid_and_conflicting_colors(self):
        graph = build_graph(["A", "B"], [("A", "B")])
        self.assertFalse(validate_coloring(graph, {"A": 1}))
        self.assertFalse(validate_coloring(graph, {"A": 0, "B": 1}))
        self.assertFalse(validate_coloring(graph, {"A": 1, "B": 1}))


if __name__ == "__main__":
    unittest.main()
