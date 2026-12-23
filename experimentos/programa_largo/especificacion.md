# Plan completo de una planta

Todo va por semanas, de la primera a la última. `semanas` dice cuántas son y cada lista semanal tiene ese largo. Datos inventados.

**Entrada**
- `productos`: `nombre`, `inventario`, `demanda` por semana, `maximo` de piezas por semana, `costo_mantener` y `costo_tarde`, por pieza y semana.
- `centros`: `nombre`, `horas` por semana (`null`: no se sabe), `extra` (horas extra que se pueden pagar por semana) y `costo_extra` por hora.
- `rutas`: `articulo`, `centro`, `por_pieza` y `preparar`, en horas. La preparación se gasta en cada semana en que se hace al menos una pieza. Un artículo puede tener varias rutas, o ninguna.
- `componentes`: `nombre`, `inventario`, `seguridad`, `lote`, `plazo` en semanas, `rendimiento` (fracción que sale buena) y `recibos` por semana. Vienen en orden: un padre siempre está antes que sus hijos.
- `estructura`: `padre`, `hijo` y `cantidad` por pieza.
- `ofertas`: `componente`, `proveedor`, `cargo` fijo, `precio` y `minimo` de piezas que se cobran.
- `pedidos`: `folio`, `producto`, `piezas`, `semana` (desde 1) y `por_tarima`. `camiones` por semana y `tarimas_por_camion`.

**1. Plan maestro.** Cuántas piezas enteras de cada producto hacer cada semana, sin pasar de `maximo`. Lo que no alcanza se debe y se entrega después. Las horas de los productos en cada centro no pasan de las normales más las extra; una semana sin dato cuenta con 0 horas normales. Se busca el menor costo: mantener lo que sobra al final de cada semana, deber lo que falta y pagar horas extra. Da `producir` por producto y `costo_plan`.

**2. Componentes.** Lo que se necesita de cada uno en una semana es lo que se produce o se lanza de sus padres esa semana, por la cantidad. Se recibe lo necesario, en múltiplos de `lote`, para cerrar la semana con al menos `seguridad`. Para recibir se lanza `plazo` semanas antes, dividido entre `rendimiento` y redondeado hacia arriba. Si ya no hay tiempo, se lanza en la semana 1 y cuenta como vencido. Da por componente `recibir`, `cierre`, `lanzar` y `vencido`.

**3. Carga.** Por centro y semana, las horas de todo lo que se produce o se lanza. El estado es `no se sabe` si faltan las horas normales, `excede` si la carga pasa de las normales más las extra, y `bien` en otro caso.

**4. Compras.** Para cada componente con ofertas y algo que lanzar, el proveedor más barato por el total: cargo más precio por las piezas, o por el mínimo si es mayor. En empate, la primera oferta. Da `proveedor` y `costo`.

**5. Embarques.** Los pedidos se atienden por semana y, en la misma semana, en el orden en que vienen. Cada uno sale completo en la primera semana, desde la suya, en que alcancen las piezas y las tarimas. Alcanzan las piezas si desde esa semana hasta la última lo producido más el inventario, menos lo ya apartado, nunca queda en negativo. Las tarimas se redondean hacia arriba. Da la semana de cada pedido, o `null`.

**6. ¿Está firme?** Solo si no hay lanzamientos vencidos, todos los centros están `bien` y cada pedido sale en su semana.

**Reglas que prueban los dos programas**
1. Lo que se produce no pasa del máximo, y las horas de los productos no pasan de las disponibles.
2. `costo_plan` no es mayor que no producir nada.
3. Cada componente cuadra: inventario, recibos y recibir, menos lo que piden sus padres, da el último cierre.
4. Ningún cierre baja de la seguridad y todo lo recibido es múltiplo del lote.
5. Lo lanzado alcanza: por el rendimiento, cubre lo recibido.
6. La suma de la carga es la de todas las rutas.
7. Ninguna oferta es más barata que la escogida.
8. Ningún pedido sale antes de su semana, y en ninguna semana se ha embarcado más de lo que había.
9. Las tarimas de cada semana caben en los camiones.
10. Un plan firme no tiene nada vencido, nada que no se sepa y ningún pedido tarde.
