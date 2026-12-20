# Lo que se pide: un MRP pequeño, escrito desde cero en Xyn

Escribe en `salida/herramienta.xyn` una herramienta nueva con interfaz (ver «Programas con interfaz» en `guia_xyn.md`, edición 9.36): un MRP (planeación de requerimientos de materiales) para una planta de ejemplo que arma motores eléctricos. Todos los datos son inventados. `ejemplo_planeador.xyn` es otra herramienta en Xyn que puedes leer para ver cómo se arma una interfaz, pero no la copies: esta es otra herramienta.

## La planta y los datos
- Dos productos terminados (por ejemplo, Motor 25 kW y Motor 40 kW), con una lista de materiales de dos niveles: el motor lleva subensambles (estator, rotor) y piezas compradas (carcasa, rodamientos, tornillería); los subensambles llevan piezas (láminas, alambre, flecha). Inventa cantidades por unidad razonables; alguna pieza se usa en los dos motores y en más de un nivel.
- Por cada parte: inventario a la mano contado (con su día de conteo; el conteo vale 7 días), material en tránsito que reporta el proveedor (con su día de llegada), tiempo de entrega en días, lote mínimo y múltiplo de compra o de fabricación, y stock de seguridad.
- Demanda de motores por día para tres semanas de trabajo (lunes a viernes), que viene de un pronóstico calculado cierto día y vale 14 días. Algunos días con pedidos en firme además del pronóstico.

## Lo que calcula
- Para cada parte y cada día: requerimiento bruto (de la demanda de motores o de las órdenes planeadas del nivel de arriba), recepciones programadas, inventario proyectado, requerimiento neto y órdenes planeadas (recepción el día que hace falta, liberación ese día menos el tiempo de entrega, respetando lote mínimo, múltiplo y stock de seguridad). La explosión baja nivel por nivel.
- Mensajes de excepción: una orden planeada que ya debió liberarse (su liberación cae antes de hoy) pide expeditar; una parte cuyo conteo venció pide recontar antes de liberar; una parte cuyo pronóstico venció se avisa.

## Lo que hace la persona
- Ver la tabla de una parte (días en columnas) y elegir otra parte.
- Avanzar un día (el reloj del modelo); deshacer; reiniciar.
- Liberar una orden planeada: solo con inventario medido y vigente de todo lo que la orden necesita en su nivel; si no, la herramienta dice qué recontar.
- Recontar una parte (la cantidad se forma con botones y empieza en 0; guardar es el único lugar que cuenta).
- Cambiar la demanda en firme de un día (más o menos).

## Reglas de Xyn que debe usar
Unidades (piezas y motores no son lo mismo; días y fechas tampoco), datos que vencen (conteo y pronóstico), origen (lo que reporta el proveedor nunca es medido; el pronóstico es supuesto), y quién cuenta y quién regresa el día en el anfitrión.

## Lo que se pide entregar
- `salida/herramienta.xyn` que compile y pase todas sus propiedades.
- Al menos 20 propiedades, varias con `para todo r: Recorrido`. Deben revisar las cuentas del MRP (por ejemplo: el inventario proyectado nunca baja del stock de seguridad después de las órdenes planeadas; cada orden respeta lote mínimo y múltiplo; la liberación es la recepción menos el tiempo de entrega; la explosión del nivel 2 suma lo que piden las órdenes del nivel 1), además de las de la interfaz (deshacer, recontar, liberar).
## Reglas para trabajar

- Lee solo los archivos de tu carpeta (`guia_xyn.md`, este pedido y los demás que estén ahí). No abras /home/claude/repo_xyn ni las carpetas de otros agentes.
- Verifica con `./verificar.sh salida/herramienta.xyn` desde tu carpeta: dice si compila y cuántas propiedades pasan.
- Todos los datos son inventados. No uses nombres de empresas reales. No uses el guion largo (—).
- Si algo de la guía no alcanza o confunde, no lo rodees en silencio: anótalo en `salida/notas.md`.
- Escribe al menos 10 trampas en `borrador/trampa_*.xyn`: cambios que un programador podría hacer de verdad y que las reglas nuevas deberían atrapar (mezclar unidades o fechas, usar un dato vencido o reportado donde va uno medido, contar o regresar el día desde un evento que no debe). Para cada una anota en las notas si no compila, si la atrapa una propiedad o si pasa.
- `salida/notas.md`: qué hiciste y por qué, los errores reales que encontraste, la tabla de trampas y lo que la guía no alcanzó.
