# Un ERP chico en Xyn

Inventario, compras, producción, ventas y contabilidad de una planta pequeña. Todos los datos de ejemplo son inventados.

```
python -m pip install streamlit plotly
python -m streamlit run pantallas.py
```
Abre con una planta inventada para probar sin miedo. En la barra de la izquierda, «La mía» guarda en `mis_erp.db`, en esta carpeta; Git la ignora.

Sin pantallas:
```
xyn ejemplo.xyn             once semanas de una planta que se maneja con sus propias respuestas; es la que abren las pantallas
xyn planta.xyn              un mes completo de una planta que hace carretillas
python prueba_erp.py        las pruebas de las reglas
python prueba_pantallas.py  las pruebas de las pantallas
```

Para probar con algo propio, copia `planta.xyn` como `mis_planta.xyn` y dale un archivo: `Empresa("mis_planta.db")`. Git ignora los dos. No pongas datos de una empresa donde trabajes.

## La idea
Hay una sola tabla, la de los **hechos**: qué pasó, cuándo y quién lo anotó. Existencias, saldos y faltantes no se guardan, se calculan contando los hechos en orden. De ahí sale todo lo demás:

- **El pasado no se corrige.** La base rechaza cambiar o borrar un hecho. Un error se cancela con otro hecho, y solo si nada posterior depende de él.
- **Todo cuadra siempre.** Cada movimiento de material es también un asiento de partida doble.
- **Las unidades se cuidan solas.** Recibir 300 piezas de algo que se compra por kilo no pasa.
- **Lo que cuesta lo firma alguien.** Una compra mayor al límite (50,000 pesos) necesita que la autorice otra persona.
- **Lo que no está en los datos lo decide una persona.** `que_se_puede_armar()` va por fecha de entrega; con `que_se_puede_armar([9, 8])` manda quien sabe qué cliente va primero.

`agente/` es el esqueleto de un agente que usa este ERP, con su guía y sus pruebas. Está a medias a propósito.

## Las pantallas
- **Hoy:** qué hacer, de lo más urgente a lo menos, con un botón que lleva a la forma ya llena. También los pedidos pendientes, cuánto material hay para ellos y lo que viene en los próximos treinta días.
- **Números:** caja e inventario en el tiempo, y ventas contra materiales por artículo y por cliente.
- **Pedidos, Compras, Almacén, Artículos:** lo que hay y las formas para anotar.
- **Libro:** todos los hechos, cancelar uno, y las cuentas.

Las reglas viven en `erp.xyn`; `pantallas.py` es Python, porque Streamlit no abre archivos `.xyn`. Si una regla impide algo, la pantalla dice cuál y no borra lo que escribiste.

## Qué se anota y qué se pregunta
| Se anota | Se pregunta |
|---|---|
| `articulo`, `capital`, `compra`, `autoriza`, `recibe`, `paga` | `que_se_puede_armar()`: qué pedidos salen con lo que hay, y qué le falta a cada uno |
| `pedido`, `produce`, `embarca`, `cobra`, `cancela` | `que_comprar()`: qué pedir y a más tardar cuándo, y qué compra llega tarde |
| | `que_producir(folio)`: los pasos para completar un pedido, de las partes al producto |
| | `materiales()`: qué hace falta, qué hay y qué viene; `historia()`: los saldos de cada día |
| | `balance()`, `utilidad()`, `por_autorizar()` |

## Cómo se prueba
`prueba_erp.py` inventa 150 empresas y les hace operaciones al azar. Después de cada una revisa que las cuentas sumen cero, que el almacén valga lo que dice la contabilidad y que no haya existencias negativas. Al final compra lo que `que_comprar` pide y comprueba que los pedidos salgan sin que sobre nada.

Luego se prueba a sí misma: rompe el programa a propósito de 25 maneras y revisa que las pruebas se den cuenta. La primera vez se le escaparon 2, y hubo que mejorarlas.

## Lo que no hace
- **Impuestos ni facturas**: no hay IVA ni CFDI. No sirve para llevar la contabilidad legal de un negocio.
- **Usuarios y contraseñas**: el nombre de quien anota se escribe y nadie lo comprueba. La autorización es una regla, no un candado.
- **Mano de obra y máquinas**: el costo es solo de materiales, a costo promedio, y la producción no revisa si hay capacidad.
- **Cierre de mes**: cancelar un hecho viejo cambia los números de ese mes.
- **Devoluciones, pagos parciales y varios almacenes.**
- Vuelve a contar todo al abrir y al cancelar. Está pensado para miles de hechos, no para millones.

## Lo que le faltó a Xyn
- `en` pide la unidad escrita, y aquí viene en una variable (`x en unidad` pondría la unidad «unidad»). Se resolvió con `_en(x, unidad)`, que es la función interna. Pasó 2 veces; con 3 entraría la palabra.
- `python3 xyn.py` cargaba dos copias de Xyn cuando el programa hacía `import xyn`. Ya se arregló.
