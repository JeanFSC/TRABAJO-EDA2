"""Lectura validada de cursos y conflictos desde archivos CSV."""

import csv
from pathlib import Path

from programa.graph import Graph


def _rows(path, expected_header):
    file_path = Path(path)
    try:
        handle = file_path.open("r", encoding="utf-8-sig", newline="")
    except FileNotFoundError as error:
        raise ValueError(f"No se encontró el archivo '{file_path}'") from error

    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(expected_header):
            raise ValueError(
                f"El encabezado de '{file_path}' debe ser: {','.join(expected_header)}"
            )
        for row_number, row in enumerate(reader, start=2):
            normalized = {key: (value or "").strip() for key, value in row.items()}
            if any(not normalized[key] for key in expected_header):
                raise ValueError(f"'{file_path}', fila {row_number}: hay campos vacíos")
            yield row_number, normalized


def load_graph(courses_path, conflicts_path):
    """Construye un grafo a partir de cursos y pares incompatibles."""
    graph = Graph()

    for row_number, row in _rows(courses_path, ("course_id", "course_name")):
        try:
            graph.add_vertex(row["course_id"], row["course_name"])
        except ValueError as error:
            raise ValueError(f"'{courses_path}', fila {row_number}: {error}") from error

    for row_number, row in _rows(conflicts_path, ("course_a", "course_b")):
        try:
            graph.add_edge(row["course_a"], row["course_b"])
        except ValueError as error:
            raise ValueError(f"'{conflicts_path}', fila {row_number}: {error}") from error

    return graph
