# Plan maestro y cuánto se le puede prometer al cliente

Con pronóstico y pedidos en firme se decide en qué semanas producir lotes y cuántas piezas quedan libres para prometer a clientes nuevos.

## Reglas
1. Se recorren las semanas. Lo que sale en una semana es el mayor entre pronóstico y pedidos. Saldo antes de producir = inventario proyectado anterior − lo que sale.
2. Si ese saldo es negativo, se programa esa semana el menor número de lotes completos que lo deja en 0 o más, sin pasar de `lotes_maximos` (null: sin tope). Si no es negativo, no se programa. Inventario proyectado = saldo + lo programado; si el tope no deja llegar a 0 queda negativo y ese atraso se arrastra.
3. Disponible para prometer (ATP): se calcula en la semana 1 y en cada semana con producción. Vale lo programado en esa semana (más el inventario inicial, si es la 1) menos los **pedidos** de esa semana y de las siguientes hasta antes de la próxima semana con producción. El pronóstico no cuenta. En las demás semanas es null.
4. Un ATP negativo quiere decir que hay pedidos que se cubren con producción anterior. Se corrige de la última semana hacia la primera: el faltante se le resta al ATP anterior que exista y el negativo queda en 0.
5. Si después de corregir el de la semana 1 queda negativo, se deja negativo y `sobrevendido` es verdadero.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `inventario_inicial` (entero ≥ 0, piezas), `lote` (entero ≥ 1, piezas), `lotes_maximos` (entero ≥ 0 o null, lotes por semana), `pronostico`, `pedidos` (listas no vacías de enteros ≥ 0, piezas por semana, del mismo largo).

Salida: `programado` (lista de enteros, piezas por semana), `inventario_proyectado` (lista de enteros, piezas), `atp` (lista de enteros o null, piezas), `sobrevendido` (booleano).
