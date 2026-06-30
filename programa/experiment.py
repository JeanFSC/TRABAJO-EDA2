"""Ejecución comparable y validada de las heurísticas."""

from dataclasses import dataclass
from statistics import median
from time import perf_counter_ns

from programa.coloring import dsatur, greedy_sequential, validate_coloring, welsh_powell


@dataclass(frozen=True)
class ExperimentResult:
    name: str
    color_count: int
    operations: int
    time_ns: int
    valid: bool
    colors: dict


def run_experiment(graph, repetitions=1000):
    """Ejecuta cada algoritmo varias veces y reporta la mediana temporal."""
    if not isinstance(repetitions, int) or repetitions < 1:
        raise ValueError("El número de repeticiones debe ser un entero positivo")

    algorithms = (
        ("Voraz secuencial", greedy_sequential),
        ("Welsh-Powell", welsh_powell),
        ("DSATUR", dsatur),
    )
    results = []
    for name, algorithm in algorithms:
        durations = []
        result = None
        for _ in range(repetitions):
            start = perf_counter_ns()
            result = algorithm(graph)
            durations.append(perf_counter_ns() - start)
        valid = validate_coloring(graph, result.colors)
        if not valid:
            raise RuntimeError(f"{name} produjo una coloración inválida")
        results.append(
            ExperimentResult(
                name=name,
                color_count=result.color_count,
                operations=result.operations,
                time_ns=int(median(durations)),
                valid=valid,
                colors=result.colors,
            )
        )
    return results


def format_results(results):
    """Convierte resultados experimentales en una tabla de texto."""
    lines = [
        "Algoritmo          Colores  Operaciones  Mediana (ns)  Válida",
        "-----------------  -------  -----------  ------------  ------",
    ]
    for result in results:
        valid = "sí" if result.valid else "no"
        lines.append(
            f"{result.name:<17}  {result.color_count:>7}  "
            f"{result.operations:>11}  {result.time_ns:>12}  {valid:>6}"
        )
    return "\n".join(lines)
