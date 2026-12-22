# Interfaz: cómo se prueba la herramienta desde fuera

Los nombres son fijos. Los lectores reciben la lista de renglones del archivo como texto, uno por elemento, sin el salto de línea.

- `inicio()` da el modelo inicial.
- `leer_tarimas(renglones)`, `leer_pesadas(...)`, `leer_tarifas(...)`: leen un archivo y dan un evento. El renglón 1 es el encabezado. Si el lector necesita saber qué día es hoy, recibe ese número primero: `leer_pesadas(hoy, renglones)`.
- `actualizar(modelo, evento)` da el modelo siguiente, sin cambiar el anterior.
- `resumen(modelo)` da un `Resumen`: lo que la herramienta le dice a quien la usa.
- Para la pantalla: en Python, `pantalla(modelo) -> list[str]`; en Xyn, `dibujar(modelo) -> Lista[Figura]`, con el bloque `anfitrion`. Un texto por renglón basta; no se califica el diseño.

Eventos, además de los que dan los lectores: `Asignar(tarima, camion)`, `Quitar(tarima)` (la saca de su camión), `Pesar(tarima, kg)`, `Despachar(camion)`, `AvanzarDia`, `Deshacer`, `Reiniciar`.

`Resumen` tiene estos campos. Un dato que puede no saberse es una **lista**: vacía si no se sabe, con un número si se sabe.

| Campo | Qué es |
|---|---|
| `dia` | el día de hoy |
| `tarimas` | lista de `{ tarima, destino, camion, peso, de, despachada }`. `camion` es `""` si no tiene. `peso` es la lista con el peso para planear (en una despachada, el peso con que salió). `de` es `"bascula"`, `"vencida"`, `"declarado"` o `"falta"`; en una despachada, `"bascula"`. `despachada` es sí o no |
| `camiones` | los tres: `{ camion, despachado, posiciones, peso, costo, motivos }`. `posiciones` es cuántas usa. `peso` y `costo` son listas. `motivos` es la lista de textos de R7, en cualquier orden; vacía si ya salió |
| `rechazos` | los renglones que no entraron en la última carga: lista de `{ tabla, renglon }`, con `tabla` `"tarimas"`, `"pesadas"` o `"tarifas"`, y `renglon` el número en el archivo. Si no entró nada del archivo por su encabezado, un rechazo con el renglón 1. Puede haber más de uno por renglón |
| `ignoradas` | las tarimas ignoradas en la última carga (R10 y R11), por su clave |
| `aviso` | `""` si la última acción se hizo; si no, por qué no |

En Python son clases de datos (`dataclass`); los eventos sin datos también (`AvanzarDia()`). Los números de `Resumen` son `float` o `int`.
