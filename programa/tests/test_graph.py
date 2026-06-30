import unittest

from programa.graph import Graph


class GraphTests(unittest.TestCase):
    def test_vertex_can_store_a_readable_course_name(self):
        graph = Graph()
        graph.add_vertex("MAT101", "Cálculo I")
        self.assertEqual(graph.label("MAT101"), "Cálculo I")

    def test_vertices_preserve_insertion_order(self):
        graph = Graph()
        graph.add_vertex("EDA")
        graph.add_vertex("CAL")
        self.assertEqual(graph.vertices(), ("EDA", "CAL"))

    def test_duplicate_vertex_is_rejected(self):
        graph = Graph()
        graph.add_vertex("EDA")
        with self.assertRaisesRegex(ValueError, "ya existe"):
            graph.add_vertex("EDA")

    def test_edge_is_symmetric_and_updates_counts(self):
        graph = Graph()
        graph.add_vertex("EDA")
        graph.add_vertex("CAL")
        graph.add_edge("EDA", "CAL")
        self.assertEqual(graph.neighbors("EDA"), ("CAL",))
        self.assertEqual(graph.neighbors("CAL"), ("EDA",))
        self.assertEqual(graph.degree("EDA"), 1)
        self.assertEqual(graph.edge_count, 1)

    def test_unknown_vertex_is_rejected(self):
        graph = Graph()
        graph.add_vertex("EDA")
        with self.assertRaisesRegex(ValueError, "no existe"):
            graph.add_edge("EDA", "CAL")

    def test_self_loop_is_rejected(self):
        graph = Graph()
        graph.add_vertex("EDA")
        with self.assertRaisesRegex(ValueError, "lazo"):
            graph.add_edge("EDA", "EDA")

    def test_duplicate_edge_is_rejected(self):
        graph = Graph()
        graph.add_vertex("EDA")
        graph.add_vertex("CAL")
        graph.add_edge("EDA", "CAL")
        with self.assertRaisesRegex(ValueError, "ya existe"):
            graph.add_edge("CAL", "EDA")

    def test_returned_neighbors_cannot_mutate_graph(self):
        graph = Graph()
        graph.add_vertex("EDA")
        graph.add_vertex("CAL")
        graph.add_edge("EDA", "CAL")
        neighbors = graph.neighbors("EDA")
        self.assertIsInstance(neighbors, tuple)
        self.assertEqual(graph.degree("EDA"), 1)


if __name__ == "__main__":
    unittest.main()
