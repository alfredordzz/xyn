# Notas del MRP en Xyn (edición 9.36)

## Qué hice

`salida/herramienta.xyn` es un MRP pequeño con interfaz para una planta de ejemplo que arma dos motores eléctricos (M25 y M40). Todos los datos son inventados. Compila y pasa 33 de 33 propiedades (unos 35 a 60 s).

- **Lista de materiales de dos niveles.** Cada motor lleva estator (EST-25 o EST-40), un rotor que comparten los dos (ROT-01), una carcasa (CAR-25 o CAR-40), 2 rodamientos (ROD-62) y tornillería (TOR-08, 12 o 16). Los subensambles llevan lámina (LAM-01), alambre (ALA-01), flecha (FLE-01) y también tornillería. TOR-08 va en los dos motores y en los dos niveles. Por eso su `nivel` es 2 (el código de nivel más bajo) y se explota después de los subensambles.
- **Datos por parte.** Conteo a la mano (medido, vale 7 días desde `contado`), tránsito que reporta el proveedor (`reportado`, con su día), entrega en días, lote mínimo, múltiplo y stock de seguridad.
- **Demanda.** Hay 15 días hábiles (3 semanas, de lunes a viernes) por motor. Cada día tiene un pronóstico (`supuesto`, vale 14 días desde su cálculo: M25 se calculó el día -9 y vence el día 6, M40 se calculó el día -5 y vence el día 10) y pedidos en firme.
- **Cálculo.** Para cada parte y cada día del horizonte (de hoy al día 15) calcula el bruto, las recepciones, el proyectado, el neto y la orden planeada (con su recepción y su liberación, que es la recepción menos la entrega). El nivel 1 sale de la demanda de motores por las piezas por motor. El nivel 2 sale de lo que liberan las órdenes del nivel 1 (planeadas y ya liberadas) por las piezas por padre, más la demanda directa de motores si la tiene (TOR-08).
- **Excepciones.**
  - EXPEDITAR: una orden planeada cuya liberación cae antes de hoy.
  - RECONTAR: una parte con el conteo vencido.
  - PRONÓSTICO VENCIDO: avisa en cada parte que va en ese motor.
- **Interfaz.**
  - Lista de partes con su conteo o RECONTAR, para elegir una parte y abrir su recuento.
  - Tabla de la parte elegida, con los días en columnas. Un clic en una orden planeada la libera.
  - Demanda de cada motor, con − y + para el firme de cada día.
  - Mensajes de excepción.
  - Botones Avanzar día, Deshacer y Reiniciar.
  - Recuadro de recuento: empieza en 0, se forma con −10, −1, +1, +10 y +100, y Guardar conteo es el único lugar que cuenta.

### Decisiones de interpretación (el pedido no las fija)
- **Calendario.** Las fechas son días hábiles del plan. "Vale 7 días" se lee como 7 días hábiles. Xyn no tiene conversiones de días naturales a hábiles.
- **Demanda.** La demanda del día es el firme más el pronóstico (el pedido dice "además del pronóstico"). Con el pronóstico vencido solo cuenta el firme, y se avisa.
- **Conteo vencido.** No cuenta como inventario en el plan (vale 0), y la parte pide recontar.
- **Atrasos.** Lo que debió pasar antes de hoy (liberaciones o recepciones atrasadas) cae en el día de hoy.
- **Recepciones y conteo.** Una recepción con fecha anterior al día del conteo ya está dentro del conteo y no se suma. Lo del mismo día o después sigue pendiente. Igual con lo que se liberó antes del conteo de un componente: ya salió del almacén.
- **Qué revisa Liberar.** Pide conteo vigente de la parte misma y de sus componentes directos ("lo que la orden necesita en su nivel"). Si falta alguno, dice cuáles recontar. Una orden liberada pasa a recepción programada (`Liberada`, cantidad `supuesto` porque sale de un plan con pronóstico). Sus componentes se piden el día en que se liberó.

## Reglas de Xyn que usé y dónde

| Regla | Dónde |
|---|---|
| Unidades `pz`, `motores`, `dias` (y `fecha`) | `unidad pz, motores, dias`. `LineaMotor.por_motor: Flotante pz/motores`, y `bruto_dia` multiplica motores por pz/motores para dar pz. `Demanda.firme`, `PASO_FIRME` y `CambiarFirme(..., Flotante motores)` van en motores. `Renglon.*` va en pz |
| Fechas contra duraciones | `Parte.contado`, `Demanda.dia`, `Renglon.dia` y `liberacion` son `fecha`. `entrega`, `VIGENCIA_*` y `UN_DIA` son `dias`. `liberacion: e.dia - p.entrega` (fecha menos días). `dias_plan()` usa `PRIMER_DIA + k * UN_DIA`. Para mostrar o contar uso `(d - PRIMER_DIA) / UN_DIA` |
| Datos que vencen | `Parte.a_mano ... vale VIGENCIA_CONTEO dias desde contado` y `Demanda.pronostico ... vale VIGENCIA_PRONOSTICO dias desde calculado`. Se abren con `al m.hoy` en `conteo_vigente`, `conteo_vencido`, `demanda_de`, `pronostico_vencido` y `ficha_parte`. Las propiedades leen `aunque vencido` con su propio cálculo de vigencia |
| Reloj | `Mundo.hoy: Flotante fecha reloj`. `avanzar_dia` hace `hoy: m.hoy + 1`. `Foto.hoy` también es reloj y se copia de `m.hoy` |
| Origen | `Llegada.cantidad: pz reportado` (el proveedor nunca es medido). `Demanda.pronostico: motores supuesto`. Los campos de `Renglon`, `Entrada`, `Liberada.cantidad` y `Expeditar` son `supuesto`. `conteo_vigente -> pz medido`. `aviso: Lista[Texto] supuesto`, porque lleva cantidades del plan |
| `como medido` (efecto `cuenta`) | Solo en `recontada`, que llama `guardar_recuento`, y solo en la rama `GuardarRecuento`. El anfitrión dice `cuenta: GuardarRecuento` |
| `como regreso` (efecto `regresa`) | `deshacer` (`hoy: f.hoy como regreso`). `Reiniciar -> mundo_inicial()`. El anfitrión dice `regresa: Deshacer, Reiniciar` |
| Recorrido, `zonas_en` y `textos_en` | 29 de las 33 propiedades usan `para todo r: Recorrido`. La 28 y la 29 revisan zonas y la 30 revisa los indicadores del encabezado |
| Recorrido que acumula | `plan_de`: `[r = inicio, paso(p, r, e) para e en entradas]` |
| Recorrido con un caso | `[c para Recontar(c) en excepciones(m)]` y `[z para z en ... si z es Liberar]` |

## Errores reales que encontré
1. **Una orden liberada se perdía.** Con la regla original, una recepción con fecha igual o anterior al conteo ya estaba contada. Si ALA-01 se contó el día 1 y se libera hoy (día 1) una orden que recibe el día 1, la orden desaparecía de las recepciones y el plan volvía a pedirla. Lo atrapó la propiedad 16 ("liberar vuelve la orden recepción programada: el proyectado queda igual"), con el contraejemplo `[CambiarFirme("M40", 3, 1), Seleccionar("ALA-01")]`. Cambié la regla a "antes del día del conteo". El tránsito de FLE-01 pasó al día -1 para seguir probando "ya contado".
2. **Las propiedades no llegaban a días con datos vencidos.** Las primeras versiones de las trampas 09 (con el pronóstico vencido se pierde el firme) y 12 (liberar sin revisar componentes) pasaban. Los recorridos casi nunca hacen 3 a 6 clics en "Avanzar día" entre unas 90 zonas, así que nunca vencían el conteo de LAM-01 ni el pronóstico de M25. Agregué `p_tarde(m)`, que lleva el estado 6 días adelante, en las propiedades 5, 13 y 15. Con eso, la 15 atrapa la trampa 12 y la 5 atrapa la 09.
3. Varios errores de compilación por cosas que la guía no dice (ver abajo): marca de origen en una lista, unidad en `para todo`, `segun` entre paréntesis, filtro antes del segundo `para` y datos iniciales armados con una función.

## Trampas (`borrador/trampa_*.xyn`)

| # | Cambio | Resultado |
|---|---|---|
| 01 | bruto directo sin las piezas por motor (motores donde van piezas) | **no compila**: «bruto_dia promete un resultado en pz y da motores» |
| 02 | liberación = día menos día de conteo (fecha menos fecha) | **no compila**: «liberacion se mide en fecha y recibe dias» |
| 03 | leer `p.a_mano` sin abrirlo | **no compila**: pide `segun ... al` |
| 04 | `p.a_mano aunque vencido` en el plan | **no compila**: resultado vencido donde se promete medido |
| 05 | Avanzar día suma al conteo lo que llega del tránsito y renueva la fecha | **no compila**: fecha nueva sin conteo nuevo |
| 06 | Avanzar día toma el tránsito como conteo con `como medido`, y se agrega `AvanzarDia` a `cuenta:` | **compila; la atrapan propiedades** 21, 25 y 32. Una primera versión, que sumaba sobre el mismo `a_mano`, no compilaba: «valor sacado del mismo a_mano» |
| 07 | CancelarRecuento llama a `deshacer` (regresa el día) | **no compila**: el anfitrión no le da `regresa` |
| 08 | `x.pronostico aunque vencido` en la demanda | **no compila**: vencido donde se promete supuesto |
| 09 | con el pronóstico vencido se pierde también el firme | **compila; la atrapan propiedades** 5 (con `p_tarde`) y 33 |
| 10 | la orden respeta el lote mínimo pero no el múltiplo | **la atrapa la propiedad** 2 |
| 11 | liberación = recepción MÁS la entrega | **la atrapan propiedades** 3, 4, 12 y 30 |
| 12 | Liberar solo revisa la parte, no sus componentes | **la atrapa la propiedad** 15 (con `p_tarde`; antes pasaba) |
| 13 | CambiarFirme renueva `calculado` del pronóstico | **no compila**: «cambia calculado sin cambiar pronostico» |
| 14 | el recuento empieza con la cantidad vieja | **la atrapa la propiedad** 22 |
| 15 | el neto no cuenta el stock de seguridad | **la atrapan propiedades** 1 y 7 |
| 16 | el tránsito de antes del conteo se suma otra vez | **la atrapan propiedades** 9 y 31 |
| 17 | Deshacer copia `hoy: f.hoy` sin `como regreso` | **no compila** |
| 18 | se quita Reiniciar de `regresa:` | **no compila** |
| 19 | `Llegada.cantidad` declarada sin `reportado` (medida) | **pasa**. Los datos son literales y nada lee el tránsito donde importe el origen. La guía lo advierte («el origen sigue a los datos»), pero es justo el error que pide el pedido |
| 20 | Avanzar día en el día 15 vuelve el reloj a `PRIMER_DIA` | **no compila**: el reloj solo avanza |
| 21 | CambiarFirme sin revisar que no quede negativo | **la atrapan propiedades** 24 y 27 |
| 22 | `Entrada.bruto` sin marca (el pronóstico entra a un campo medido) | **no compila**. Ojo: el mensaje sugiere «si de verdad se contó, escribe como medido» para un pronóstico |

En total: 11 no compilan, 10 las atrapa al menos una propiedad (contando la 06) y 1 pasa (la 19).

## Lo que la guía no alcanzó o me confundió
1. **Marca de origen en una lista.** La guía dice que "una lista lleva el origen de sus elementos", pero no dice cómo se escribe en un tipo. `Lista[Texto supuesto]` y `Lista[Flotante pz supuesto]` no compilan («se esperaba ']'»). `Lista[Texto] supuesto` sí compila. Lo descubrí probando.
2. **Unidades en `para todo`.** `d: Flotante fecha entre 0 y 16` no compila («se esperaba NL y llegó fecha»). Tuve que dejar `d` sin unidad, y así entra en `Liberar(c, d)` sin que se revise.
3. **`segun` dentro de una expresión.** `(segun ev ...)` entre paréntesis da «segun es palabra reservada y no puede usarse aquí como nombre». La guía solo muestra `segun` a la derecha de `=`, y el mensaje confunde.
4. **Filtro antes de un segundo `para`.** `[... para f en xs si c para t en ...]` no compila. La guía no dice dónde puede ir el filtro con dos recorridos, ni si el segundo puede depender del primero (`para r en pl.renglones`). Usé `aplanar`.
5. **Datos iniciales armados con una función.** Una función auxiliar `parte(clave, ..., a_mano, contado, ...)` para los datos iniciales no compila: «un registro nuevo pone fecha nueva a a_mano con un valor que no se acaba de contar ... escrito como medido». Tuve que escribir cada `Parte { ... }` literal.
   - Con `Demanda`, el pronóstico sale de una función (`pronostico_m25(k)`) y no compilaba con `calculado: -9` escrito a mano. Sí compiló con `calculado: CALCULO_M25` (una constante).
   - La guía dice "una fecha que no es una constante", pero no aclara que un número escrito no cuenta como constante.
   - El mensaje sugiere `como medido` para un pronóstico, que sería mentir: un pronóstico se calcula, no se cuenta. Falta una forma honesta de decir "dato calculado hoy" para datos `supuesto` con vigencia, algo como `como calculado`.
6. **Los mensajes empujan a `como medido`.** Lo mismo pasa en la trampa 22: con un dato supuesto, el compilador ofrece `como medido` como salida. Para orígenes supuestos convendría sugerir marcar el campo y no contar.
7. **Unidad sin dimensión.** Piezas por pieza (`LineaSub.por_padre`) no tiene forma explícita de escribirse. ¿`pz/pz`? La dejé sin unidad, así que no se revisa.
8. **Los recorridos no llegan a lo que vence.** La guía dice que el recorrido "avanza", pero en una herramienta con muchas zonas (aquí unas 90, sobre todo los − y + del firme) casi nunca avanza el reloj varios días. Las reglas de datos que vencen quedan sin probar si uno no lo fuerza. Convendría que la guía lo advirtiera, o que el verificador pesara más los eventos que mueven el reloj.
9. **Unidades en textos.** La guía dice que la unidad escrita después de un número debe ser la suya. No sé si reconoce "días" (con acento) como `dias`, ni "motores". Por si acaso escribí `texto(p.entrega / UN_DIA) ++ " días hábiles"` y nunca escribí un número en motores seguido de la palabra.
10. **Días hábiles y naturales.** No hay forma de decir que la vigencia del conteo es de días naturales y el plan de días hábiles. Asumí que todo son días hábiles.
11. **`cuenta` revisa el evento, no lo que se cuenta.** La trampa 06 muestra que basta escribir el evento en `cuenta:` para que un `como medido` falso compile. Es la intención de la guía ("a la vista de quien revisa"), pero el compilador no puede atraparlo; solo las propiedades.
