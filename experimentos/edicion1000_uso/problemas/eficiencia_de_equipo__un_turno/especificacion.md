# Eficiencia global de una máquina en un turno

Con los datos de un turno se calcula qué parte del tiempo planeado se convirtió en piezas buenas al ritmo ideal, y dónde se perdió el resto.

## Reglas
1. Tiempo planeado = duración del turno − suma de los descansos planeados. Tiempo en marcha = tiempo planeado − paros no planeados.
2. Disponibilidad = tiempo en marcha / tiempo planeado.
3. Desempeño = ciclo ideal × piezas totales / tiempo en marcha. Ojo: el ciclo va en segundos y los tiempos en minutos. No se recorta aunque pase de 1.
4. Calidad = piezas buenas / piezas totales. Buenas = totales − rechazadas.
5. OEE = disponibilidad × desempeño × calidad, sin redondear los factores.
6. Si el denominador de un factor es 0, ese factor vale 0.
7. `dato_sospechoso` es verdadero si el desempeño pasa de 1 (más allá de 0.000000001): el ciclo ideal o el conteo están mal.
8. Si los descansos pasan del turno, los paros pasan del tiempo planeado, o los rechazos pasan de las piezas totales, los datos son imposibles: `valido` es falso y todo lo demás es null.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `turno` (número ≥ 0, minutos), `descansos` (lista de números ≥ 0, minutos), `paros` (número ≥ 0, minutos), `ciclo_ideal` (número > 0, segundos por pieza), `piezas_totales` (entero ≥ 0), `piezas_rechazadas` (entero ≥ 0).

Salida: `valido` (booleano), `tiempo_planeado`, `tiempo_en_marcha` (números o null, minutos), `piezas_buenas` (entero o null), `disponibilidad`, `desempeno`, `calidad`, `oee` (números o null, fracciones), `dato_sospechoso` (booleano o null).
