# Lo que se pide

`entrada/herramienta.xyn` es el tablero de liberación a piso: decide qué órdenes de fabricación se pueden liberar con los componentes que hay. Todos los datos son inventados.

Hoy la herramienta trata igual dos números que no valen lo mismo:

- **Lo que hay a la mano** (`a_mano`) es un conteo físico: se contó. Pero un conteo envejece: en la planta, un conteo cíclico vale 10 días; después hay que volver a contar antes de confiar en él.
- **Las llegadas** (`Llegada`) son lo que el proveedor dice que va a entregar: se reportó, no se contó.

La regla de la planta, que la herramienta debe garantizar desde su código y no solo comprobar con propiedades:

1. **Liberar a piso** consume componentes reales, así que solo puede decidirse con material **medido** y con un **conteo vigente**. Nunca con una llegada reportada, ni con un conteo de más de 10 días.
2. **El estado de una orden de un día futuro** (si estará lista) sí puede contar las llegadas reportadas hasta su día, como hace hoy.
3. Un componente cuyo conteo venció no se usa para liberar; el tablero lo debe mostrar como «Recontar» en su renglón, y una orden que lo necesite no se puede liberar hasta que se recuente.
4. Agrega a cada componente el día de su último conteo (`contado`). En los datos de ejemplo todos se contaron el día 1, así que con los datos actuales nada cambia: la herramienta debe dar exactamente el mismo estado y el mismo dibujo que hoy en cualquier recorrido de los primeros días.
5. Cuando una llegada se recibe (al avanzar el día), la cantidad recibida se cuenta al entrar: es medida y su conteo es de ese día.

Usa lo que Xyn 9.26 ofrece para esto (lee las secciones «Datos que vencen» y «De dónde viene un número» de la guía). Si algo de la guía no alcanza para expresar la regla, no lo rodees en silencio: anótalo.
