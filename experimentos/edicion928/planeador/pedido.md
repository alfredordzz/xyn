# Lo que se pide

`entrada/herramienta.xyn` es el planeador de embarques semanal: decide qué órdenes se pueden embarcar con las existencias que hay, con aprobaciones y capacidad del andén. Todos los datos son inventados.

Hoy la herramienta trata cada existencia (`a_mano`) como un número seguro, pero en el almacén las existencias son conteos, y un conteo envejece: en esta planta un conteo vale 7 días; después hay que volver a contar antes de embarcar con él.

La regla, que la herramienta debe garantizar desde su código y no solo comprobar con propiedades:

1. **Embarcar** (completo o parcial) consume existencias reales: solo puede decidirse con un conteo **medido y vigente**.
2. Agrega a cada existencia el día de su último conteo (`contado`) y al modelo el día de hoy. En los datos de ejemplo hoy es el día 1 y todo se contó el día 1, así que con los datos actuales nada cambia: el planeador debe dar exactamente el mismo estado y el mismo dibujo en cualquier recorrido.
3. Una orden que necesita una existencia con conteo vencido no se puede embarcar: el planeador lo dice (por ejemplo «Recontar MT-40») y la existencia lo muestra en su renglón.
4. **Deshacer** debe seguir regresando todo como estaba, también el día de hoy si cambió.
5. Agrega un botón «Avanzar día» que mueva hoy al día siguiente (la semana va del día 1 al 5); no recuenta nada.

Usa lo que Xyn 9.28 ofrece para esto (lee «Datos que vencen» y «De dónde viene un número» en la guía). Si algo de la guía no alcanza para expresar la regla, no lo rodees en silencio: anótalo.
