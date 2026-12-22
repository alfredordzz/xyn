# Clear to Build

Dice qué órdenes de fabricación se pueden armar hoy con lo que hay contado. La usa planeación en la junta de la mañana. Todos los datos son inventados.

Lo que está en juego: mandar a piso una orden a la que le falta una parte. **Un dato dudoso nunca hace ver lista una orden que no lo está, y lo que no entró de un archivo se dice.**

## Los cuatro archivos

Salen de Excel, en `.csv` o `.xlsx`, de computadoras en español y en inglés.

| Archivo | Columnas |
|---|---|
| `lista` (de materiales) | `Producto`; `Parte`; `Por unidad`, piezas por unidad armada, entera, de 1 a 1000; `Merma`, en por ciento, de 0 a 50, puede venir vacía y entonces es 0. Un producto lleva varias partes, cada una una vez |
| `inventario` | `Parte`; `Ubicacion`; `Hay`, piezas enteras, de 0 a 1000000; `Contado`, el día del conteo, no posterior a hoy. Una parte puede estar en varias ubicaciones, una vez en cada una |
| `ordenes` | `Orden`, sin repetir; `Producto`; `Cantidad`, unidades enteras, de 1 a 10000; `Fecha`, el día en que se arma; `Prioridad`, un número entero de 1 a 9, sin unidad; 1 es la más urgente |
| `llegadas` | `Pedido`; `Parte`; `Cantidad`, piezas enteras, de 1 a 1000000; `Promesa`, el día que dijo el proveedor. Un pedido trae varias partes, cada una una vez |

## Las reglas

**R1. Necesidad.** Cantidad de la orden × piezas por unidad × (1 + merma), redondeada hacia arriba a piezas enteras. 100 unidades × 3 × 1.02 = 306. 10 unidades × 1 × 1.10 = 11, no 12.

**R2. Disponible.** La suma de lo contado de esa parte en todas las ubicaciones, si el conteo sirve. Un conteo vale 10 días: contado el 11 de diciembre, sirve el 21 y ya no el 22. La ubicación `CUARENTENA` nunca cuenta.

**R3. Turno.** Las órdenes toman piezas por fecha, luego por prioridad y luego por clave de orden. Solo una orden LISTA aparta las piezas que necesita; las demás no apartan nada.

**R4. Estado de cada orden**, el primero que aplique:

| Estado | Cuándo |
|---|---|
| `SIN_LISTA` | su producto no viene en la lista de materiales |
| `LISTA_DUDOSA` | algún renglón de la lista de ese producto no entró: no se sabe qué lleva |
| `LISTA` | lo disponible alcanza para todas sus partes |
| `RECONTAR` | alcanzaría si los conteos vencidos (fuera de cuarentena) fueran ciertos |
| `ESPERA` | alcanzaría sumando además las llegadas prometidas para la fecha de la orden o antes |
| `FALTA` | lo demás |

Ni los conteos vencidos ni las llegadas se apartan para nadie.

**R5. Faltante.** De cada orden con estado LISTA, RECONTAR, ESPERA o FALTA se dice cuántas piezas faltan de cada parte contra lo disponible en su turno. Las partes que alcanzan no aparecen.

**R6. Archivos.** Si de un archivo no se puede leer nada por su encabezado, no hay resultado: se dice cuál archivo y por qué. Un renglón que no entra se dice, y los demás sí cuentan. Una orden que no entró no aparece en el resultado, pero sí en los rechazos.

## Cómo se llama desde fuera

`reglas.py` tiene `evaluar(hoy, archivos)`. `hoy` es un `date`; `archivos`, un diccionario con `"lista"`, `"inventario"`, `"ordenes"` y `"llegadas"`, cada uno en texto o en bytes. Da un `Informe`:

- `ordenes`: lista en el orden de R3, de `{ orden: str, estado: str, faltan: dict[str, int] }`. Las claves de `faltan` son las partes como vienen escritas en la lista de materiales.
- `rechazos`: lista de `{ archivo: str, renglon: int }`.
- `detenido`: `""`, o por qué no hay resultado.

Además, una pantalla en Streamlit, `app.py`, para subir los cuatro archivos y ver el resultado y lo que no entró.
