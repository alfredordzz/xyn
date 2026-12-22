# Neteo semanal de un artículo con lote, reserva y merma

La planta programa un solo artículo, semana por semana. Hay que decidir cuánto debe llegar cada semana y cuánto hay que lanzar, sabiendo que parte de lo lanzado sale defectuoso.

## Reglas
1. El inventario con que abre la semana 1 es `inventario_inicial` menos `apartado` (piezas ya comprometidas con otra producción). Puede quedar negativo.
2. En cada semana, en orden: requerimiento neto = requerimiento bruto + inventario de seguridad − inventario de apertura − recepción programada. Si sale negativo, es 0.
3. Recepción planeada = el menor múltiplo de `lote` que cubre el neto (0 si el neto es 0). Son piezas buenas.
4. Inventario de cierre = apertura + recepción programada + recepción planeada − bruto. Es la apertura de la semana siguiente.
5. Para recibir R piezas buenas en la semana t se lanzan R / `rendimiento` piezas en la semana t − `plazo`. Se redondea al entero más cercano; una mitad exacta sube.
6. Si t − `plazo` es menor que 1, ese lanzamiento ya no se puede hacer a tiempo. No aparece en `lanzamientos`: sus piezas (ya redondeadas, orden por orden) se suman en `lanzamiento_vencido` y la semana t se anota en `semanas_sin_tiempo`. El cálculo del inventario sigue como si la recepción llegara.
7. `factible` es verdadero solo si `semanas_sin_tiempo` está vacía.
8. No se planean lanzamientos para semanas posteriores al horizonte.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada:
- `inventario_inicial` (entero, piezas), `apartado` (entero, piezas), `inventario_seguridad` (entero, piezas)
- `lote` (entero ≥ 1, piezas), `rendimiento` (número en (0, 1], fracción de piezas buenas), `plazo` (entero ≥ 0, semanas)
- `recepciones_programadas` (lista de enteros, piezas por semana), `brutos` (lista de enteros, piezas por semana). Mismo largo: el horizonte.

Salida:
- `netos`, `recepciones_planeadas`, `inventario_cierre`, `lanzamientos` (listas de enteros, piezas por semana, del largo del horizonte)
- `lanzamiento_vencido` (entero, piezas), `semanas_sin_tiempo` (lista de enteros, semanas numeradas desde 1, ascendente), `factible` (booleano)
