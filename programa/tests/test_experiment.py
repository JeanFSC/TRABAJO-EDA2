import unittest
from pathlib import Path

from programa.experiment import format_results, run_experiment
from programa.io_data import load_graph


class ExperimentTests(unittest.TestCase):
    def test_academic_dataset_produces_valid_comparable_results(self):
        root = Path(__file__).resolve().parents[1]
        graph = load_graph(root / "data" / "courses.csv", root / "data" / "conflicts.csv")
        results = run_experiment(graph, repetitions=5)

        self.assertEqual(graph.vertices().__len__(), 20)
        self.assertEqual(graph.edge_count, 90)
        self.assertIn("MAT101", graph.vertices())
        self.assertIn("PRO101", graph.vertices())
        self.assertNotIn("A01", graph.vertices())
        self.assertEqual(graph.label("MAT101"), "Cálculo I")
        self.assertEqual([result.name for result in results], ["Voraz secuencial", "Welsh-Powell", "DSATUR"])
        self.assertEqual([result.color_count for result in results], [10, 2, 2])
        self.assertTrue(all(result.valid for result in results))
        self.assertTrue(all(result.time_ns >= 0 for result in results))

        table = format_results(results)
        self.assertIn("Voraz secuencial", table)
        self.assertIn("Welsh-Powell", table)
        self.assertIn("DSATUR", table)
        self.assertIn("sí", table)


if __name__ == "__main__":
    unittest.main()
