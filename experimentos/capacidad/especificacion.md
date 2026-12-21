# Carga contra capacidad por celda

Una herramienta para el planeador de una planta de maquinado y ensamble (todos los datos son inventados). Responde una pregunta diaria: **¿alcanzan las horas de cada celda para lo que hay que hacer en los próximos días, y qué tan confiable es esa respuesta?**

## La planta

- Cuatro celdas: **Torneado**, **Soldadura**, **Pintura** y **Ensamble**.
- Tres productos: **BR-10** (brazo), **BS-22** (base) y **CJ-05** (caja). Cada producto pasa por algunas celdas, con un tiempo estándar por pieza en cada una (en minutos por pieza). Inventa una ruta razonable: por ejemplo, BR-10 pasa por Torneado, Soldadura y Pintura; BS-22 por Soldadura, Pintura y Ensamble; CJ-05 por Torneado y Ensamble.
- El horizonte son 10 días, del día 1 al día 10. La herramienta empieza el día 1.

## Los datos y de dónde vienen

| Dato | Unidad | De dónde viene | Vence |
|---|---|---|---|
| Tiempo estándar de una operación | min/pz | Se midió en un estudio de tiempos | Sí: un estudio vale 180 días desde que se hizo |
| Horas disponibles de una celda por día | h | Las reporta el supervisor de la celda | No |
| Eficiencia de una celda | proporción (0 a 1) | Se estimó con el historial | No |
| Órdenes firmes (producto, día, piezas) | pz | Están confirmadas en el sistema | No |
| Pronóstico de demanda (producto, día, piezas) | pz | Se calcula con una tabla por día de la semana | Sí: vale 7 días desde que se calculó |

En los datos iniciales, haz que al menos un estudio de tiempos ya esté vencido o venza dentro del horizonte, y que el pronóstico venza a media semana, para que las reglas se vean al usar la herramienta.

## El cálculo

- La **carga** de una celda en un día, en horas, es la suma, por producto que pasa por ella, de (piezas firmes + piezas pronosticadas de ese día) × tiempo estándar, convertida de minutos a horas y dividida entre la eficiencia de la celda.
- La **capacidad** de una celda en un día son sus horas disponibles.
- La **utilización** es carga entre capacidad. Más de 1 es sobrecarga.
- Si el pronóstico de un día está vencido, ese día se planea solo con las órdenes firmes, y la herramienta lo dice.
- Si el estudio de tiempos de una operación está vencido, la carga se calcula con el tiempo viejo, pero a la vista: esa celda se marca «RE-ESTUDIAR».

## Lo que se ve y se puede hacer

- Una tabla de celdas por días, con la utilización de cada una como barra o como color: verde hasta 0.85, amarillo hasta 1, rojo arriba de 1. Encabezado con el día de hoy.
- Hacer clic en una casilla muestra su detalle: carga por producto, capacidad y de dónde viene cada número (firme, pronóstico, vencido).
- **Avanzar día**: el reloj pasa al día siguiente.
- **Recalcular pronóstico**: vuelve a calcular el pronóstico con la tabla, con fecha de hoy. Es lo único que puede renovar el pronóstico.
- **Registrar estudio**: el analista vuelve a medir el tiempo estándar de la operación seleccionada. En esta versión, el nuevo tiempo es el mismo valor de la tabla de estudios, medido hoy. Es lo único que puede renovar un estudio.
- **Deshacer**: vuelve al estado anterior, con su día.
- **Reiniciar**: vuelve al inicio.

## Lo que deben decir las propiedades

Escribe al menos 25. Entre ellas, que la carga sea la suma descrita, que la conversión de minutos a horas sea la correcta, que la utilización y el color coincidan, que un pronóstico vencido no entre a la carga, que una celda con estudio vencido se marque, que el reloj solo avance salvo con Deshacer o Reiniciar, que Recalcular y Registrar estudio sean lo único que renueva sus datos, que todo lo que se puede hacer esté en la pantalla, y que los datos iniciales sean razonables (ningún tiempo, eficiencia u hora disponible en cero).
