# Coloreo de grafos para horarios académicos

El programa asigna cursos a franjas horarias sin colocar en la misma franja dos cursos que compartan estudiantes. Compara coloreo voraz secuencial, Welsh-Powell y DSATUR. El grafo y los algoritmos están implementados directamente; no se utiliza ninguna biblioteca de grafos.

## Requisitos

- Python 3.10 o posterior.
- No requiere instalar paquetes.

## Datos

`data/courses.csv` contiene `course_id,course_name`. `data/conflicts.csv` contiene `course_a,course_b`; cada fila indica que los dos cursos no pueden compartir horario.

El conjunto entregado es sintético y contiene 20 cursos. Está construido como un grafo corona: dos bloques de diez cursos y conflictos entre todo par de bloques salvo los pares con el mismo número. Esta estructura es bipartita y admite dos horarios, pero el orden intercalado de entrada provoca que el voraz secuencial use diez. Sirve para observar con claridad el efecto del ordenamiento.

## Ejecución

Desde la carpeta que contiene `programa`:

```powershell
python -m programa.main --courses programa/data/courses.csv --conflicts programa/data/conflicts.csv
```

La salida muestra número de colores, operaciones, mediana temporal de 1000 ejecuciones, validez y asignación curso-horario.

## Dashboard visual

Para generar una explicación visual autocontenida:

```powershell
python -m programa.main --courses programa/data/courses.csv --conflicts programa/data/conflicts.csv --dashboard Dashboard_coloreo_de_grafos.html
```

Abra `Dashboard_coloreo_de_grafos.html` con doble clic. El generador copia `3d-force-graph.min.js` junto al HTML, por lo que no requiere internet. El grafo WebGL se puede rotar, acercar, pausar y reorganizar; también permite cambiar de algoritmo y seleccionar un curso para aislar sus conflictos.

## Pruebas

```powershell
python -m unittest discover -s programa/tests -v
```

Las pruebas cubren grafos vacíos, trayectorias, ciclos, grafos completos y desconectados, validación de coloraciones, errores CSV y el experimento integral.

## Complejidad

- Voraz secuencial: `O(V + E)` con el orden ya dado; espacio adicional `O(V)`.
- Welsh-Powell: `O(V log V + E)` por ordenamiento y coloración; espacio adicional `O(V)`.
- DSATUR implementado: `O(V² + E)` por selección lineal repetida y actualización incremental de saturaciones; espacio adicional `O(V + E)`.
- El grafo ocupa `O(V + E)` mediante listas de adyacencia.
