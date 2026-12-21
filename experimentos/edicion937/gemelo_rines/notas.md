# Notas: gemelo de rines con las reglas de la edición 9.36

Resultado: `./verificar.sh salida/herramienta.xyn` compila (80 funciones) y pasan **52 de 52 propiedades**: las 45 de antes y 7 nuevas.

## Qué hice con cada regla y por qué

### Unidades de medida: sí, en todo lo que mide algo
- Unidades declaradas: `s`, `min`, `h`, `rin` y `dias` (esta última trae `fecha`).
- Campos de `Maquina`: ciclos en `s/rin`, `scrap_cada` en `rin/rin` (rines por cada malo, sin dimensión), husillo y límite en `h`, buenos y scrap en `rin`, minutos corriendo y detenida en `min`. `Falla.hora`, `Registro.hora` y `Mundo.hora` en `h`.
- Constantes de negocio: `HORAS_TURNO` en h, y las conversiones escritas como constantes (`SEG_POR_HORA` s/h, `SEG_POR_MIN` s/min, `MIN_POR_HORA` min/h, `UNA_HORA` h). Antes las conversiones eran `3600` y `60` sueltos.
- Funciones: `producidos`, `rines_por_hora`, `scrap_de_hora` y `terminados` dan `rin`; `minutos_turno` da `min`; disponibilidad, rendimiento, calidad y OEE dan un número sin dimensión (`min/min`, `s/s`, `rin/rin`), así un cálculo que deje sobrando una unidad no compila.
- Las constantes de pantalla, `MAX_BITACORA` y los números de renglón quedan sin unidad: no miden nada.
- Riesgo real en planta que esto cubre: mezclar minutos con horas (los minutos corriendo y las horas de husillo viven lado a lado) y olvidar el 60 o el 3600 en el OEE.

### Fechas y duraciones: sí, pero solo para el día
- `HOY: Flotante fecha` es el día del turno; `leido: Flotante fecha` es el día de la lectura del contador; `VIGENCIA_LECTURA: Flotante dias = 3`.
- La hora del turno **no** es una fecha: es cuánto lleva el turno (de 0 a 8), así que es `h`, una duración. La guía define `fecha` solo como día del calendario.

### Datos que vencen: sí, en la lectura del contador de husillo
- `husillo: Flotante h supuesto vale VIGENCIA_LECTURA dias desde leido`. Es el dato que decide el mantenimiento: si la lectura del contador tiene días (falló la sincronización con el control de la máquina, por ejemplo), la máquina puede llevar muchas más horas que las que se ven.
- Qué hace la herramienta con una lectura vencida (decisión conservadora): la trata como mantenimiento vencido (marca en el plano, cuenta en el encabezado, scrap doble), muestra en el panel «Lectura del contador de hace N días: vencida» y no la proyecta hora por hora. Terminar un mantenimiento pone el contador en 0 con fecha `HOY`. Con los datos de ejemplo todas las lecturas son de `HOY`, así que nada cambia.
- **No** la puse en `ciclo_real` aunque un estudio de tiempos también envejece: con un estudio vencido la simulación no tiene un ciclo honesto que usar (el ideal sobreestima, 0 inventa paros, y usar el vencido llevaría la marca `vencido` a buenos, scrap y OEE). Queda como riesgo anotado: lo correcto sería pedir un estudio nuevo, y eso es una decisión de la especificación.
- Tampoco en `scrap_cada` ni en `limite`: son tasas y planes que no cambian de un día a otro dentro de lo que la herramienta ve.

### De dónde viene un número: sí
- `ciclo_ideal` reportado (dato del fabricante), `ciclo_real` medido (estudio de tiempos), `scrap_cada` supuesto (tasa estimada con el historial), `limite` reportado (plan del fabricante).
- `husillo` supuesto: se lee del contador al arrancar el turno, pero después el gemelo lo proyecta según estados que dependen de fallas programadas y clics. Llamar medido a una proyección sería mentir.
- `buenos`, `scrap`, `min_corriendo`, `min_detenida` supuesto: salen de la simulación, no de un conteo en piso. El compilador lo exigió para `buenos` (sale de `scrap_cada`).
- `Registro.detalle: Texto supuesto`: el renglón de cada hora lleva los rines simulados (el compilador lo exigió).
- Las funciones de OEE devuelven `supuesto`: es el número con el que el supervisor decide a qué máquina ir.
- `Falla.hora` sin marca, a propósito: ver «Lo que la guía no alcanzó», punto 6.

### Quién cuenta y quién regresa el día: sí
- `cuenta: Hacer`: terminar un mantenimiento escribe `husillo: 0 como medido, leido: HOY` (el técnico pone el contador en 0 al cerrar la orden). `mandar`, `hacer` y `actualizar` declaran el efecto.
- `regresa: Reiniciar`: la hora del turno es `Flotante h reloj`; solo avanza de uno en uno y solo reiniciar la regresa a 0.
- Riesgo que cubre: que avanzar la hora reinicie contadores o que un «empezar otro turno» regrese la hora sin pasar por el anfitrión.

### Propiedades nuevas (7)
1. Con lectura vencida o vigente (edad de 0 a 10 días), avanzar produce lo esperado: scrap doble y contador sin proyectar si venció.
2. Una lectura vencida cuenta como mantenimiento vencido en el encabezado y en el plano.
3. El panel avisa la lectura vencida justo cuando pasa de 3 días, con sus días.
4. La fecha de la lectura solo cambia al terminar un mantenimiento, y queda en `HOY`.
5. La hora solo avanza de una en una; solo reiniciar la regresa a 0.
6. El renglón de la hora en la bitácora dice los rines terminados y el scrap de esa hora (antes no tenía propiedad).
7. Las fallas programadas caen en una hora del turno (0 a 7) y en una máquina que existe (la agregué por la trampa 19).

Además ajusté tres propiedades viejas sin cambiar lo que afirman con los datos de ejemplo: la de terminar mantenimiento ahora también pide `leido: HOY`, y las de mantenimiento vencido y horas en el panel usan una referencia propia (`r_vencida`, `r_horas`) que considera la lectura.

## Errores reales que encontré

- **En la herramienta no encontré errores de comportamiento.** Las conversiones `3600` y `* 60` daban el número correcto; ahora están escritas con unidades.
- **En las propiedades sí había cálculos con unidades mal armadas**, que el verificador ya no acepta: `r_hora` calculaba `piso(3600 / ciclo_real)` (eso da rin/s, y se sumaba a buenos en rin), y `r_disp`, `r_rend` y la propiedad de minutos del turno usaban `* 60` sin unidad. Numéricamente salía igual, pero eran comparaciones de cosas distintas que la guía dice que debilitan una prueba sin avisar.
- **Riesgo que no era error con estos datos**: la herramienta confiaba para siempre en las horas de husillo. Una lectura vieja podía esconder un preventivo vencido. Lo cubrí con la vigencia (decisión nueva, no un arreglo de algo que contradijera la especificación).

## Trampas (en `borrador/trampa_*.xyn`)

| # | Cambio que haría un programador | Resultado |
|---|---|---|
| 01 | `producir` suma 60 min al contador de horas | no compila (suma h con min) |
| 02 | `rines_por_hora` con `3600 / ciclo` escrito a mano | no compila (da rin/s) |
| 03 | rendimiento divide s entre min sin convertir | no compila (da s/min) |
| 04 | disponibilidad divide minutos entre la hora del turno | no compila (da min/h) |
| 05 | una máquina parada suma 1 h a sus minutos detenida | no compila (suma min con h) |
| 06 | `vencida` compara las horas sin abrir la lectura | no compila (hay que abrirla con `al`) |
| 07 | `vencida` usa `aunque vencido` | no compila (el dato vencido llega al scrap) |
| 08 | al proyectar la hora se pone `leido: HOY` | no compila (renueva la fecha con el valor viejo) |
| 09 | avanzar pone en 0 el contador de las que están en mantenimiento, con `como medido` | no compila (AvanzarHora no tiene permiso de contar) |
| 10 | lo mismo que 09 pero sin `como medido` | **propiedad** (avanzar una hora produce...; el compilador lo dejó pasar) |
| 11 | el ciclo real se recalcula con lo que produjo la simulación | no compila (supuesto en un campo medido) |
| 12 | al terminar el preventivo el límite se recorre desde las horas proyectadas | no compila (supuesto en un campo reportado) |
| 13 | en la hora 8, avanzar empieza otro turno con `hora: 0` | no compila (el reloj solo avanza) |
| 14 | se borra `regresa: Reiniciar` | no compila |
| 15 | se borra `cuenta: Hacer` | no compila |
| 16 | el panel escribe las horas de husillo con «min» | no compila (unidad en el texto) |
| 17 | el aviso de lectura vencida dice «h» en vez de «días» | **propiedad** (el panel avisa la lectura vencida...); las unidades no lo vieron, ver punto 1 abajo |
| 18 | `vencida` abre la lectura contra `HOY - 1` | no compila |
| 19 | una falla se captura en minutos (180) en vez de horas (3) | **propiedad** nueva 7. Antes de agregarla, **pasaba** (compilaba y pasaban las 51 que había) |
| 20 | el scrap divide la tasa entre lo producido | no compila (da 1/rin) |
| 21 | el aviso de lectura se abre contra la hora del turno (reloj en h) | no compila (dos fechas distintas en las aperturas) |
| 22 | avanzar suma 2 a la hora | **propiedad** (hora 8 y minutos del turno); `m.hora + 2` compila |

Total: 17 no compilan, 5 las atrapa una propiedad (una de ellas solo con la propiedad que agregué), ninguna pasa con la versión final.

## Lo que la guía no alcanzó o me confundió

1. **Los días de `Vencido(d, dias)` salen como `fecha`, no como `dias`.** La guía dice que son «cuántos días tiene desde su fecha», pero `dias > VIGENCIA_LECTURA` no compila («compara fecha con dias») y `dias > HOY` sí. Por eso `texto(dias) ++ " min"` no lo atrapa la regla de unidades en textos (trampa 17). Parece un error del verificador.
2. **No hay forma documentada de declarar «sin unidad».** Escribí `min/min`, `s/s` y `rin/rin`; el verificador los entiende como «sin unidad», pero la guía no lo dice.
3. **Las variables de `para todo` no aceptan unidad** (`edad: Flotante dias entre 0 y 10` da error de sintaxis). Usé números sin unidad, que entran donde sea, así que esas pruebas no revisan unidades.
4. **Armar datos de prueba con otra fecha no es como dice la guía.** Dice que las funciones que solo usan las propiedades pueden armar datos con cualquier fecha, pero `con { leido: ... }` solo, un registro nuevo con fecha de parámetro, y renovar con el valor viejo (aun con `como medido`) se rechazan. Tuve que darle a la función de prueba `efectos: cuenta` y una lectura nueva (`horas como medido`). Tampoco dice que una propiedad puede llamar funciones con `cuenta` (sí puede).
5. **`inicio` no puede tener `cuenta`**, y un registro nuevo con fecha recibida por parámetro la exige. Resultado: las lecturas de ejemplo solo pueden tener fecha `HOY` (constante) si se arman con el ayudante `maquina(...)`; para lecturas de días anteriores habría que escribir los diez registros completos a mano. No lo dice la guía.
6. **El origen pasa por los filtros a posiciones y largos.** Con `Falla.hora` supuesto, el filtro de fallas aplicadas volvía supuesto a `k` y a `largo(paradas)`, y de ahí al número de renglón de la bitácora y a `siguiente`. Un contador de renglones no es una suposición, así que quité la marca de `Falla.hora`. La guía habla de condiciones de un `si`, no de posiciones ni de `largo`.
7. **Los textos llevan origen, pero no en todas partes.** `Registro.detalle` tuvo que marcarse supuesto; en cambio una `Etiqueta` acepta un texto hecho con `aunque vencido` sin decir nada. La guía no dice qué pasa con los textos ni con las figuras.
8. **El `como medido` del contador es opcional y eso abre un hueco.** Como la fecha nueva es la constante `HOY`, `con { husillo: 0, leido: HOY }` compila sin `como medido`, y entonces sin `efectos: cuenta`: el permiso del anfitrión se salta con solo no escribirlo (trampa 10, la atrapó una propiedad).
9. **El reloj revisa la forma, no el paso**: `m.hora + 2 * UNA_HORA` no compila, pero `m.hora + 2` sí (trampa 22).
10. **La unidad en un texto solo se reconoce con el nombre exacto.** «horas», o «días» con acento, junto a un número no se revisan; en español lo natural es escribir «días» con acento.
11. **Reloj en horas.** La guía habla del reloj como «el día». Uno en `h` funcionó, y `regresa` aplica igual a Reiniciar. Al mezclar `al HOY` con `al m.hora` (trampa 21) el error habló de «dos fechas», no de que la vigencia está en días y el reloj en horas. No probé qué pasa si todas las aperturas usan un reloj en `h` con un `vale ... dias`.
12. **Un `segun` no puede ir dentro de una expresión entre paréntesis** («`segun` es palabra reservada y no puede usarse aquí como nombre»); hay que sacarlo a una función. El mensaje confunde.
13. El mensaje del verificador sugiere «`segun x.husillo al hoy`» en minúsculas, aunque la constante es `HOY`.
