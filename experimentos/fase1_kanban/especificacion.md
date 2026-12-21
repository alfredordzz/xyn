# Supermercado de línea con kanban

Una herramienta para el surtidor de una línea de ensamble (todos los datos son inventados). Responde una pregunta cada vuelta del surtidor: **¿qué contenedores tengo que reponer ahora en el supermercado de la línea, y en cuáles no puedo confiar en lo que dice el sistema?**

## La línea y el supermercado

- Un supermercado al lado de la línea con 8 ubicaciones. Cada ubicación guarda una parte en contenedores iguales: por ejemplo, tornillos M6 en cajas de 500 piezas, arneses en charolas de 20, soportes en contenedores de 40. Inventa 8 partes razonables.
- Cada parte tiene: cuántas piezas lleva un contenedor, cuántos contenedores caben en su ubicación (el máximo) y en cuántos contenedores llenos se pide reponer (el punto de reorden).
- La línea consume piezas a un ritmo por hora que se estima con el plan de producción.
- El surtidor da vueltas cada hora. La herramienta trabaja en un turno de 8 horas, de la hora 0 a la hora 8, y empieza en la hora 0.

## Los datos y de dónde vienen

| Dato | Unidad | De dónde viene | Vence o puede faltar |
|---|---|---|---|
| Piezas por contenedor | pz por contenedor | Dato de la parte | Puede faltar para una parte nueva |
| Máximo y punto de reorden | contenedores | Dato de la ubicación | No |
| Contenedores llenos en la ubicación | contenedores | Se cuentan al pasar el surtidor | Un conteo vale 2 horas |
| Consumo de la línea | pz por hora | Se estima con el plan de producción | Puede recalcularse cuando cambia el plan |
| Contenedores en camino desde el almacén | contenedores | Los reporta el almacén | No |

En los datos iniciales, haz que una parte nueva no tenga todavía el dato de piezas por contenedor, y que algún conteo venza durante el turno.

## El cálculo

- Los contenedores proyectados de una parte a una hora dada son los contados menos lo que la línea consumió desde el conteo, en contenedores (piezas consumidas entre piezas por contenedor), más los que vienen en camino.
- Una parte se repone cuando los proyectados están en el punto de reorden o abajo. Se piden los contenedores que faltan para llegar al máximo, redondeados hacia abajo, y nunca menos de 1.
- Si el conteo de una parte está vencido, no se calcula su reposición: la herramienta pide recontarla.
- Si falta el dato de piezas por contenedor, no se puede convertir el consumo a contenedores: la herramienta lo dice y no inventa la reposición.
- Una parte que se queda sin contenedores antes de la siguiente vuelta del surtidor es urgente.

## Lo que se ve y se puede hacer

- Un tablero de las 8 ubicaciones con su nivel (proyectados contra máximo y punto de reorden), su estado (en orden, reponer, urgente, recontar, sin dato) y cuántos contenedores pedir. Encabezado con la hora.
- Hacer clic en una ubicación muestra su detalle: el conteo y cuándo se hizo, el consumo, lo que viene en camino, y de dónde viene cada número.
- **Avanzar hora**: el reloj pasa a la hora siguiente.
- **Contar**: el surtidor cuenta los contenedores llenos que de verdad hay en el anaquel de la ubicación seleccionada (en esta versión el anaquel se simula) y pregunta al almacén lo que viene en camino; el conteo es medido ahora. Con el consumo bien estimado, da lo proyectado redondeado hacia abajo.
- **Surtir**: lleva a la ubicación seleccionada los contenedores que pide; llegan llenos y cuentan como conteo de ahora.
- **Recalcular consumo**: vuelve a calcular el consumo con el plan, con la hora de ahora.
- **Deshacer** y **Reiniciar**.

## Lo que deben decir las propiedades

Escribe al menos 25. Entre ellas: que los proyectados sean el cálculo descrito, escrito a mano para algunos valores; que se pida justo lo que falta para el máximo; que un conteo vencido no se use para pedir; que una parte sin dato no tenga reposición calculada y lo diga en la pantalla; que el reloj solo avance salvo con Deshacer o Reiniciar; que solo Contar y Surtir renueven un conteo y solo Recalcular renueve el consumo; que ningún evento invente o borre el dato de piezas por contenedor; que lo que dice la pantalla coincida con lo que se calcula; y que todo lo que se puede hacer esté en la pantalla.
