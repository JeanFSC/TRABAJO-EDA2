"""Heurísticas de coloreo construidas sin bibliotecas de grafos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ColoringResult:
    colors: dict
    color_count: int
    operations: int


def _smallest_available_color(forbidden):
    color = 1
    while color in forbidden:
        color += 1
    return color


def _color_by_order(graph, order):
    assigned = {}
    operations = 0
    for vertex in order:
        forbidden = set()
        for neighbor in graph.neighbors(vertex):
            operations += 1
            if neighbor in assigned:
                forbidden.add(assigned[neighbor])
        assigned[vertex] = _smallest_available_color(forbidden)

    colors = {vertex: assigned[vertex] for vertex in graph.vertices()}
    color_count = max(colors.values(), default=0)
    return ColoringResult(colors, color_count, operations)


def greedy_sequential(graph):
    """Colorea según el orden en que los vértices fueron agregados."""
    return _color_by_order(graph, graph.vertices())


def welsh_powell(graph):
    """Aplica coloreo voraz después de ordenar por grado descendente."""
    order = sorted(graph.vertices(), key=lambda vertex: (-graph.degree(vertex), vertex))
    return _color_by_order(graph, order)


def dsatur(graph):
    """Selecciona por saturación, grado y finalmente identificador."""
    vertices = graph.vertices()
    assigned = {}
    saturation_colors = {vertex: set() for vertex in vertices}
    operations = 0

    while len(assigned) < len(vertices):
        candidates = []
        for vertex in vertices:
            if vertex not in assigned:
                operations += 1
                candidates.append(
                    (-len(saturation_colors[vertex]), -graph.degree(vertex), vertex)
                )
        _, _, selected = min(candidates)
        color = _smallest_available_color(saturation_colors[selected])
        assigned[selected] = color

        for neighbor in graph.neighbors(selected):
            operations += 1
            if neighbor not in assigned:
                saturation_colors[neighbor].add(color)

    colors = {vertex: assigned[vertex] for vertex in vertices}
    color_count = max(colors.values(), default=0)
    return ColoringResult(colors, color_count, operations)


def validate_coloring(graph, colors):
    """Retorna True si todos los vértices tienen colores positivos y compatibles."""
    vertices = graph.vertices()
    if set(colors.keys()) != set(vertices):
        return False
    if any(not isinstance(colors[vertex], int) or colors[vertex] < 1 for vertex in vertices):
        return False
    for vertex in vertices:
        for neighbor in graph.neighbors(vertex):
            if colors[vertex] == colors[neighbor]:
                return False
    return True
