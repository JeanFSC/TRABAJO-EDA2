# TRABAJO-EDA2

Proyecto académico sobre la aplicación del coloreo de grafos a la asignación de horarios. Compara los algoritmos voraz secuencial, Welsh-Powell y DSATUR sobre un conjunto sintético de 20 cursos y 90 conflictos.

## Ejecución

```powershell
python -m programa.main --courses programa/data/courses.csv --conflicts programa/data/conflicts.csv
```

Para generar el dashboard:

```powershell
python -m programa.main --courses programa/data/courses.csv --conflicts programa/data/conflicts.csv --dashboard Dashboard_coloreo_de_grafos.html
```

## Pruebas

```powershell
python -m unittest discover -s programa/tests -v
```

No requiere paquetes externos. Consulte [programa/README.md](programa/README.md) para más detalles.
