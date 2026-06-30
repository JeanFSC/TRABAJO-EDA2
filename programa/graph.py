"""Grafo no dirigido implementado mediante listas de adyacencia."""


class Graph:
    """Mantiene vértices en orden de inserción y rechaza aristas inválidas."""

    def __init__(self):
        self._adjacency = {}
        self._labels = {}
        self._edge_count = 0

    @property
    def edge_count(self):
        return self._edge_count

    def add_vertex(self, vertex_id, label=None):
        if not isinstance(vertex_id, str) or not vertex_id.strip():
            raise ValueError("El identificador del vértice debe ser texto no vacío")
        if vertex_id in self._adjacency:
            raise ValueError(f"El vértice '{vertex_id}' ya existe")
        readable_label = vertex_id if label is None else label
        if not isinstance(readable_label, str) or not readable_label.strip():
            raise ValueError("El nombre del vértice debe ser texto no vacío")
        self._adjacency[vertex_id] = []
        self._labels[vertex_id] = readable_label.strip()

    def add_edge(self, origin, destination):
        if origin not in self._adjacency:
            raise ValueError(f"El vértice '{origin}' no existe")
        if destination not in self._adjacency:
            raise ValueError(f"El vértice '{destination}' no existe")
        if origin == destination:
            raise ValueError("No se permiten lazos en el grafo")
        if destination in self._adjacency[origin]:
            raise ValueError(f"La arista '{origin}-{destination}' ya existe")

        self._adjacency[origin].append(destination)
        self._adjacency[destination].append(origin)
        self._edge_count += 1

    def vertices(self):
        return tuple(self._adjacency.keys())

    def neighbors(self, vertex_id):
        self._require_vertex(vertex_id)
        return tuple(self._adjacency[vertex_id])

    def degree(self, vertex_id):
        self._require_vertex(vertex_id)
        return len(self._adjacency[vertex_id])

    def label(self, vertex_id):
        self._require_vertex(vertex_id)
        return self._labels[vertex_id]

    def _require_vertex(self, vertex_id):
        if vertex_id not in self._adjacency:
            raise ValueError(f"El vértice '{vertex_id}' no existe")
