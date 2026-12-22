# Orden de trabajos que pasan por dos centros

Todos los trabajos pasan primero por el centro A y después por el B, en el mismo orden. Cada centro atiende un trabajo a la vez y sin interrumpirlo. Se quiere el orden que termina antes y saber si cabe en el tiempo disponible.

## Reglas
1. Entre los trabajos sin colocar se busca la duración más chica de cualquiera de los dos centros. Si es del centro A, el trabajo va en el primer lugar libre; si es del centro B, en el último lugar libre. Se repite hasta colocar todos.
2. Desempates: si la duración más chica aparece en A y en B (en el mismo trabajo o en distintos), se usa la de A. Entre trabajos empatados en el mismo centro, se toma el que está antes en la lista de entrada.
3. B empieza un trabajo cuando ya terminó en A y B está libre. A no espera entre trabajos.
4. `tiempo_total`: desde que A empieza el primero hasta que B termina el último.
5. `ocio_b`: tiempo en que B no trabaja entre el inicio (hora 0) y el final del último trabajo en B.
6. `cabe`: verdadero si `tiempo_total` no pasa de `horas_disponibles`, con una tolerancia de 0.000000001.
7. Sin trabajos: orden vacío, tiempos 0 y `cabe` verdadero.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `trabajos` (lista de `{"nombre": texto, "centro_a": número ≥ 0 (horas), "centro_b": número ≥ 0 (horas)}`, nombres distintos), `horas_disponibles` (número ≥ 0, horas).

Salida: `orden` (lista de nombres), `tiempo_total` (número, horas), `ocio_b` (número, horas), `cabe` (booleano).
