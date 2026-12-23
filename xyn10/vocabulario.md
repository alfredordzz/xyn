# De dónde sale cada palabra

Regla (criterio.md): una palabra entra si la piden 3 problemas de 2 fuentes o más, y en ellos quita 30 % de los renglones o evita un resultado falso que de verdad ocurrió. Los renglones se comparan con la referencia en Python, que no tiene la palabra.

## Entran

| Palabra | Problemas que la piden | Fuentes | Renglones con ella / referencia |
|---|---|---:|---:|
| `recorre ... con` | central_y_regionales, neteo_rendimiento, lote_economico_semanal, dos_centros_orden_optimo, compra_que_caduca, minimo_y_tope. De los reservados: reprogramar_recepciones, lotes_y_disponible_para_prometer, linea_con_variacion | 7 | 96 / 266 |
| `decide`, `sujeto`, `maximiza`, `minimiza` | cuadrillas_a_servicios, pedidos_que_caben, plan_costo_minimo, red_con_capacidades. De los reservados: rollos_maestros, taller_con_rutas_distintas | 4 | 54 / 199 |

## No entran, aunque suenen a planeación

| Candidata | Quién la pide | Por qué no |
|---|---|---|
| Redondear a un lote | neteo, central_y_regionales; después, plan maestro | Con los 20 llega a 3 problemas, pero como función ahorra menos de un renglón. Queda como función |
| Recorrer un pedido por su plazo de entrega | neteo, central_y_regionales | Solo 2 problemas |
| Demanda al azar (Poisson) | compra_que_caduca, minimo_y_tope | Solo 2 problemas. Después de cerrar el experimento se agregó como función, `poisson(k, media)`, no como palabra |
| Lista de materiales, balanceo, eficiencia, tiempo de agotamiento | 1 problema cada una, o ninguno | Nadie más las usa |
| Escoger el mejor con desempate | proveedor, dos_centros, minimo_y_tope | `min` y `sorted` ya lo hacen |

## Lo que no es palabra del dominio

Números exactos, `None` como dato que falta, `sin`, `fn`, `da` y `alto si` son el núcleo. `alto si` lo usan 7 problemas pero no ahorra 30 %: está porque un programa sin otra manera de detenerse necesita una. Contarlo como palabra del dominio sería hacer trampa.
