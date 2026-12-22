# Terminar lo antes posible en un taller con rutas distintas

Cada trabajo tiene su propia ruta: una lista de operaciones que se hacen en ese orden, cada una en cierta máquina. Hay que saber en cuánto tiempo, como mínimo, se termina todo, y si se cumple la fecha límite.

## Reglas
1. Una máquina hace una operación a la vez y no la interrumpe.
2. Una operación empieza cuando terminó la anterior del mismo trabajo. Un trabajo puede volver a una máquina.
3. Todo está disponible desde el tiempo 0. No hay tiempos de preparación ni de traslado.
4. `tiempo_minimo` es el menor tiempo posible en que termina la última operación. Suele haber varios programas con ese tiempo, por eso no se pide el programa.
5. `carga_maxima` es la mayor suma de duraciones en una sola máquina.
6. `cumple`: verdadero si `tiempo_minimo` es menor o igual que `fecha_limite`.
7. Sin trabajos (o con rutas vacías) los dos tiempos son 0.

El tamaño es chico: hasta 12 operaciones en total.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `trabajos` (lista de rutas; cada ruta es una lista de `{"maquina": entero ≥ 0, "duracion": entero ≥ 0 (horas)}`), `fecha_limite` (entero ≥ 0, horas).

Salida: `tiempo_minimo` (entero, horas), `carga_maxima` (entero, horas), `cumple` (booleano).
