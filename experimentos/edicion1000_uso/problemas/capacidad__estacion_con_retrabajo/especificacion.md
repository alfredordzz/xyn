# Capacidad de una estación que a veces repara dos defectos

Una estación termina un juego de piezas en un tiempo fijo. Después puede aparecer un defecto en la primera pieza, en la segunda, en las dos o en ninguna. Los dos defectos se reparan **al mismo tiempo** y el juego sale cuando terminan las dos reparaciones. Se quiere el tiempo promedio por juego y cuántos juegos por hora aguanta la estación.

## Reglas
1. Los defectos aparecen de forma independiente, cada uno con su probabilidad.
2. Cada reparación dura un tiempo aleatorio exponencial con ritmo r (por minuto), es decir, en promedio 1/r minutos. Las dos duraciones son independientes.
3. Si hay un solo defecto, se suma su reparación. Si hay dos, se suma la más larga de las dos. El promedio de la más larga de dos exponenciales con ritmos r1 y r2 es 1/r1 + 1/r2 − 1/(r1 + r2).
4. Tiempo promedio = tiempo fijo + el promedio de lo anterior sobre los cuatro casos. No empieza otro juego hasta que sale el actual.
5. Capacidad = 60 / tiempo promedio, en juegos por hora.
6. Uso = demanda por hora / capacidad. `estable` es verdadero solo si el uso es menor que 1 por más de 0.000000001: con uso de 1 la fila crece sin fin.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `minutos_fijos` (número > 0, minutos), `defectos` (lista de exactamente dos `{"probabilidad": número de 0 a 1, "ritmo_reparacion": número > 0 (reparaciones por minuto)}`), `demanda_por_hora` (número ≥ 0, juegos por hora).

Salida: `minutos_promedio` (número, minutos por juego), `capacidad_por_hora` (número, juegos por hora), `uso` (número, fracción), `estable` (booleano).
