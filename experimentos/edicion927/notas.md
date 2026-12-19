# Edición 9.27: los cuatro huecos del tablero de liberación

El ensayo 37 llevó la vigencia y el origen al tablero de liberación con la 9.26, y quedaron cuatro huecos. La 9.27 los atiende:

1. **Origen por registro y campo.** El origen de un campo ya no se busca solo por su nombre: `Llegada.cantidad` (reportado) y `OrdenFab.cantidad` (medido) conviven. `error_nombre_de_campo.xyn` compila.
2. **`como medido`.** Una forma escrita, a la vista, para cuando un número de verdad cambia de origen (al recibir y contar). No puede tomar un dato vencido. A cambio, un campo sin marca ya no acepta un número reportado o supuesto: el hueco que usaba la 9.26 se cierra.
3. **Campos `reloj`.** `hoy: Flotante reloj`; `al m.hoy` abre datos con él. Un reloj solo avanza (`m.hoy + n`, n no negativo), un registro nuevo lo pone con una constante o número, y se puede copiar de otro reloj para deshacer.
4. **Marcas en los datos de un caso:** `| FaltaMedido(Texto, Flotante medido)`.

Al reescribir el tablero con la 9.27, el agente encontró cinco huecos más; cerré cuatro antes de cerrar la edición:
- `x al m.hoy es Vencido` no se podía escribir (ahora sí).
- una constante negativa movía el reloj hacia atrás (ahora no compila);
- un parámetro sin marca lavaba el origen al guardarlo en un campo (ahora el error sale en quien llama);
- renovar una fecha armando un registro nuevo con el valor viejo (ahora no compila, como con `con`);
- `al mundo_inicial().hoy` (ahora `al` solo lee el reloj de una variable).
Queda abierto: un reloj se puede copiar de otro reloj aunque sea de un día anterior (lo necesita «Deshacer»), y el reloj no acepta un nombre intermedio (`hoy: nuevo`).

## Medida

- Los diez retrotraducidos del ensayo 35 (`retro/`): con la regla nueva de los campos sin marca, los diez dejan de compilar por lo mismo: su `Fila.estado` se calcula con la demanda supuesta y no estaba marcado. Con una marca (`estado: Texto supuesto`) compilan y dan la misma revisión.
- El tablero de liberación sin rodeos (`liberacion/`, ahora en `herramientas/liberacion.xyn`): 55 propiedades pasan; 0 de 300 recorridos distintos contra la entrada con solo los campos nuevos; intérprete y página iguales en 2,935 clics.
- 32 trampas contra la regla (18 de la 9.26 y 14 nuevas): con el compilador del agente, 18 no compilan, 13 las atrapan propiedades y pasa 1; con los parches, 22 no compilan, 9 propiedades y pasa 1 (T16, escribir a mano lo que dice el proveedor). Con la 9.26, de las 18 primeras no compilaban 7.
- El punto de reorden (`fase3/origen`): 26 de 27 trampas no compilan, como en la 9.25, después de marcar `Resumen` como supuesto.
- Regresión: 272 programas, 0 cambios de árbol; 2,069 propiedades de 223 programas, 0 diferencias (el tablero de liberación queda fuera: sus propiedades cambiaron).
