import json
import re
import tempfile
import unittest
from pathlib import Path

from programa.dashboard import build_dashboard_html, write_dashboard
from programa.experiment import run_experiment
from programa.io_data import load_graph


class DashboardTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.graph = load_graph(root / "data" / "courses.csv", root / "data" / "conflicts.csv")
        self.results = run_experiment(self.graph, repetitions=1)

    def test_html_contains_real_metrics_and_assignments(self):
        html = build_dashboard_html(self.graph, self.results)
        self.assertIn("20 cursos", html)
        self.assertIn("90 conflictos", html)
        self.assertIn("80 %", html)
        self.assertIn("Cero violaciones", html)
        self.assertIn("Voraz secuencial", html)
        self.assertIn("Welsh-Powell", html)
        self.assertIn("DSATUR", html)
        self.assertIn("Resultados del experimento", html)
        self.assertIn("¿Qué ocurrió?", html)
        self.assertIn("Cálculo I", html)
        self.assertIn("Programación I", html)
        self.assertNotIn("El orden de los cursos cambia el horario completo.", html)
        self.assertNotIn("A01", html)

        match = re.search(
            r'<script id="dashboard-data" type="application/json">(.*?)</script>',
            html,
            re.DOTALL,
        )
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual([item["color_count"] for item in data["algorithms"]], [10, 2, 2])
        self.assertEqual([item["operations"] for item in data["algorithms"]], [180, 180, 390])
        self.assertTrue(all(item["violations"] == 0 for item in data["algorithms"]))
        self.assertEqual(set(data["algorithms"][0]["colors"]), set(self.graph.vertices()))
        self.assertEqual(data["labels"]["MAT101"], "Cálculo I")

    def test_write_dashboard_creates_parent_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "dashboard.html"
            written = write_dashboard(output, self.graph, self.results)
            self.assertEqual(written, output.resolve())
            self.assertTrue(output.exists())
            self.assertIn("<!doctype html>", output.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
