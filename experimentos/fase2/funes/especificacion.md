# Punto de reorden con datos que caducan

Todos los datos son inventados. No uses nombres de empresas reales.

## Qué es
Un módulo de cálculo, sin interfaz, que revisa el inventario de un almacén y dice qué materiales hay que pedir, cuánto y cuánto cuesta. Es un módulo con `# numeros: flotante`.

## Los datos
Un renglón por material: clave, descripción, inventario a mano (piezas), en tránsito (piezas ya pedidas que no han llegado), demanda diaria promedio (piezas por día), tiempo de entrega (días), días de seguridad, lote (el pedido debe ser múltiplo de este número), precio (pesos por pieza) y el día del año en que se calculó la demanda diaria (1 a 365).

```
"RF-101", "Rodamiento 6205", 120, 0, 8, 10, 5, 50, 92, 350
"RF-102", "Sello de flecha 45 mm", 40, 60, 6, 14, 4, 20, 61, 320
"RF-103", "Filtro de aceite FX-10", 300, 0, 12, 7, 3, 24, 185, 355
"RF-104", "Banda BD-22", 15, 0, 2, 20, 10, 10, 310, 300
"RF-105", "Tornillo M12 x 40", 2000, 500, 150, 5, 2, 500, 4.2, 352
"RF-106", "Grasa de litio EP2", 0, 0, 0, 12, 5, 6, 74, 340
"RF-107", "Pintura epóxica gris", 18, 12, 3, 12, 3, 4, 410, 290
"RF-108", "Empaque de cartón 40 x 30", 900, 0, 60, 5, 2, 100, 12.5, 349
"RF-109", "Arandela plana 1/2", 3000, 0, 40, 7, 3, 1000, 0.6, 351
"RF-110", "Cinta de empaque", 55, 30, 9, 5, 2, 12, 28, 330
"RF-111", "Solera de acero 2 x 1/4", 70, 0, 4, 15, 5, 10, 55, 310
"RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353
```

## Los datos caducan
Hoy es el día 355. Una demanda diaria vale 30 días desde que se calculó: si se calculó hace más de 30 días (día de cálculo menor que 355 − 30), está vencida. Una demanda vencida **no se debe usar para ningún cálculo de pedido**: el material queda en el estado «Revisar dato», su cantidad a pedir es 0 y su cobertura se calcula igual, con la demanda vencida, pero se marca.

## Las reglas
- **Posición** = inventario + en tránsito.
- **Punto de reorden** = demanda × (tiempo de entrega + días de seguridad).
- **Máximo** = punto de reorden + demanda × 30.
- **Cobertura** (días) = posición ÷ demanda. Si la demanda es 0, la cobertura es 999.
- **Estado:**
  - Si la demanda está vencida: «Revisar dato».
  - Si la demanda es 0: «Bien».
  - «Pedir ya» si la posición es menor o igual al punto de reorden.
  - «Vigilar» si no, y la posición es menor o igual al punto de reorden + demanda × 7.
  - «Bien» en los demás casos.
- **Cantidad a pedir:** solo para «Pedir ya»: lo que falta para llegar al máximo (máximo − posición), redondeado hacia arriba al siguiente múltiplo del lote. Para los demás estados, 0.
- **Valor del pedido** = cantidad × precio.

## Lo que el módulo ofrece
Usa exactamente estos nombres, porque otro programa los va a llamar:

- `tipo Material = { clave: Texto, descripcion: Texto, inventario: Flotante, transito: Flotante, demanda: Flotante, entrega: Flotante, seguridad: Flotante, lote: Flotante, precio: Flotante, calculada: Flotante }`
- `tipo Fila = { clave: Texto, estado: Texto, cobertura: Flotante, cantidad: Flotante, valor: Flotante, vencida: Bool }`
- `tipo Resumen = { pedir: Flotante, vigilar: Flotante, bien: Flotante, revisar: Flotante, valor_total: Flotante }`
- `materiales_base() -> Lista[Material]`: los doce materiales, en el orden de arriba.
- `posicion(m: Material) -> Flotante`, `reorden(m: Material) -> Flotante`, `cobertura(m: Material) -> Flotante`, `estado_de(m: Material) -> Texto`, `cantidad_a_pedir(m: Material) -> Flotante`.
- `revision(ms: Lista[Material]) -> Lista[Fila]`: una fila por material, ordenadas por cobertura de menor a mayor y, con la misma cobertura, por clave.
- `resumen(ms: Lista[Material]) -> Resumen`: cuántos materiales hay en cada estado y la suma del valor de los pedidos.

- `vencida(m: Material) -> Bool`.

Todas sin efectos. Agrega propiedades que prueben las reglas. Lo más importante: que **ninguna cantidad a pedir dependa de una demanda vencida**. Usa lo que Xyn ofrece para que eso no pueda pasar por descuido, no solo para comprobarlo después.
