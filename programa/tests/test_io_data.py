import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from programa.io_data import load_graph


class InputDataTests(unittest.TestCase):
    def write_files(self, courses_text, conflicts_text):
        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        courses = root / "courses.csv"
        conflicts = root / "conflicts.csv"
        courses.write_text(courses_text, encoding="utf-8")
        conflicts.write_text(conflicts_text, encoding="utf-8")
        return directory, courses, conflicts

    def test_loads_valid_graph_and_trims_fields(self):
        temp, courses, conflicts = self.write_files(
            "course_id,course_name\n EDA , Estructuras de Datos \n CAL,Cálculo\n",
            "course_a,course_b\nEDA,CAL\n",
        )
        self.addCleanup(temp.cleanup)
        graph = load_graph(courses, conflicts)
        self.assertEqual(graph.vertices(), ("EDA", "CAL"))
        self.assertEqual(graph.label("EDA"), "Estructuras de Datos")
        self.assertEqual(graph.edge_count, 1)

    def test_rejects_wrong_course_header(self):
        temp, courses, conflicts = self.write_files(
            "id,name\nEDA,Estructuras\n", "course_a,course_b\n"
        )
        self.addCleanup(temp.cleanup)
        with self.assertRaisesRegex(ValueError, "encabezado"):
            load_graph(courses, conflicts)

    def test_rejects_duplicate_courses_with_row_number(self):
        temp, courses, conflicts = self.write_files(
            "course_id,course_name\nEDA,Estructuras\nEDA,Duplicado\n",
            "course_a,course_b\n",
        )
        self.addCleanup(temp.cleanup)
        with self.assertRaisesRegex(ValueError, "fila 3.*ya existe"):
            load_graph(courses, conflicts)

    def test_rejects_unknown_course_in_conflict(self):
        temp, courses, conflicts = self.write_files(
            "course_id,course_name\nEDA,Estructuras\n",
            "course_a,course_b\nEDA,CAL\n",
        )
        self.addCleanup(temp.cleanup)
        with self.assertRaisesRegex(ValueError, "fila 2.*no existe"):
            load_graph(courses, conflicts)

    def test_rejects_loops_and_duplicate_edges(self):
        cases = (
            ("EDA,EDA\n", "lazo"),
            ("EDA,CAL\nCAL,EDA\n", "ya existe"),
        )
        for rows, message in cases:
            with self.subTest(rows=rows):
                temp, courses, conflicts = self.write_files(
                    "course_id,course_name\nEDA,Estructuras\nCAL,Cálculo\n",
                    "course_a,course_b\n" + rows,
                )
                self.addCleanup(temp.cleanup)
                with self.assertRaisesRegex(ValueError, message):
                    load_graph(courses, conflicts)

    def test_cli_help_is_available(self):
        result = subprocess.run(
            [sys.executable, "-m", "programa.main", "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--courses", result.stdout)
        self.assertIn("--conflicts", result.stdout)

    def test_cli_generates_dashboard_when_requested(self):
        project = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "dashboard.html"
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "programa.main",
                    "--courses",
                    str(project / "programa" / "data" / "courses.csv"),
                    "--conflicts",
                    str(project / "programa" / "data" / "conflicts.csv"),
                    "--dashboard",
                    str(output),
                ],
                cwd=project,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.exists())
            self.assertIn("Dashboard generado", result.stdout)


if __name__ == "__main__":
    unittest.main()
