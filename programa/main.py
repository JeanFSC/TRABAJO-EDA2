"""Interfaz de línea de comandos del experimento de coloreo."""

import argparse

from programa.dashboard import write_dashboard
from programa.experiment import format_results, run_experiment
from programa.io_data import load_graph


def build_parser():
    parser = argparse.ArgumentParser(
        description="Asigna cursos a horarios mediante coloreo de grafos."
    )
    parser.add_argument("--courses", required=True, help="CSV con los cursos")
    parser.add_argument("--conflicts", required=True, help="CSV con los conflictos")
    parser.add_argument("--dashboard", help="Ruta opcional para generar el dashboard HTML")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        graph = load_graph(args.courses, args.conflicts)
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from error

    results = run_experiment(graph)
    print(format_results(results))
    for result in results:
        assignments = ", ".join(
            f"{course}=H{color}" for course, color in result.colors.items()
        )
        print(f"{result.name}: {assignments}")
    if args.dashboard:
        output = write_dashboard(args.dashboard, graph, results)
        print(f"Dashboard generado: {output}")


if __name__ == "__main__":
    main()
