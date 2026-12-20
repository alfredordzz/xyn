# Notas: unidades de medida (Xyn 9.33) en el planeador y en el tablero de liberación

## Resultado

| Herramienta | Compila | Propiedades |
|---|---|---|
| `planeador/salida/herramienta.xyn` | sí, 155 funciones | 91 de 91 pasan |
| `liberacion/salida/herramienta.xyn` | sí, 119 funciones (una nueva, `r_cubre_todo`) | 71 de 71 pasan |

Ninguna herramienta cambia lo que hace. El único cambio fuera de las unidades es una propiedad de liberación que tenía un error real de unidades (ver abajo).

## Unidades que puse

### Planeador: `unidad pz, dias, tarimas`

- `pz`: piezas de material.
- `dias`: días del plan. Uso la misma unidad para un día del calendario (`hoy`, `contado`, `Orden.dia`) y para una cantidad de días (`VIGENCIA_CONTEO`, el `delta` de mover). Xyn no distingue «fecha» de «duración».
- `tarimas`.
- `pz/tarimas`: piezas por tarima de cada material.

Dónde:
- Constantes: `CAPACIDAD_TARIMAS: tarimas`, `PASO_CANTIDAD: pz`, `VIGENCIA_CONTEO: dias`, `ULTIMO_DIA: dias`. Las de dibujo (posiciones, anchos, colores) quedan sin unidad.
- Campos: `Renglon.cantidad: pz`, `Orden.dia: dias`, `Existencia.a_mano: pz medido vale ...`, `Existencia.contado: dias`, `Existencia.por_tarima: pz/tarimas`, `Recuadro.cantidad: pz`, `Mundo.hoy` y `Foto.hoy: dias reloj`, `Recuento.atras: dias`, `Recuento.cantidad: pz`.
- Datos de casos: `FaltaMaterial(Flotante pz)` y `SumarRecuento(Flotante pz)`.
- Funciones de la herramienta: `conteo_vigente`, `a_mano`, `cantidad_total`, `pide`, `comprometido_antes`, `disponible_con` y `faltante` devuelven `pz`; `por_tarima` devuelve `pz/tarimas`; `tarimas` y `tarimas_del_dia` devuelven `tarimas`; `mover(delta: dias)`, `ajustar_cantidad(delta: pz)`, `descontar_de(sale: pz)` y `sumar_recuento(delta: pz)`; `nombre_dia`, `dia_semana`, `cuando_se_conto`, `columna` y `tarimas_del_dia` reciben `dias`.
- Funciones auxiliares de las propiedades: `hay`, `vigente_o_cero`, `piezas_de`, `piezas`, `tomado_antes`, `falta_de_material`, `esperado_faltante` y `formado` devuelven `pz`; `piezas_por_tarima` devuelve `pz/tarimas`; `esperadas_tarimas` devuelve `tarimas`; `restado(q: pz)`, `orden_libre(q: pz, dia: dias)`, `chequeo_mover(delta: dias)`, `chequeo_cantidad(delta: pz)`, `p_cuando(c: dias)` y `cantidad_tras_ajuste` (todo en pz).
- Sin unidad: la secuencia, las firmas del PFA (`pfa_faltantes`, `FaltaPfa`), los números de la bitácora y las posiciones en pantalla (`posicion`). No inventé una unidad `firmas` porque las firmas se cuentan con `largo` y no se mezclan con otra cosa.

### Liberación: `unidad pz, ud, dias`

Aquí sí hay una cuarta cantidad, así que agregué una unidad:
- `pz`: piezas de componente (estatores, rodamientos, tornillos...).
- `ud`: unidades de producto terminado que arma una orden (motores, cajas de bornes). `OrdenFab.cantidad` no son piezas de componente: una orden de 10 MT-40 necesita 80 tornillos. Si las dos fueran `pz`, el compilador no vería que alguien olvidó multiplicar por la lista de materiales.
- `pz/ud`: `Uso.por_pieza`, las piezas de un componente que lleva cada ud.
- `dias`, igual que en el planeador.

Dónde:
- Constantes: `PASO_CANTIDAD: ud`, `ULTIMO_DIA: dias`, `VIGENCIA_CONTEO: dias`.
- Campos: `Uso.por_pieza: pz/ud`, `Componente.a_mano: pz medido vale ...`, `Componente.contado: dias`, `Llegada.cantidad: pz reportado`, `Llegada.dia: dias`, `OrdenFab.cantidad: ud`, `OrdenFab.dia: dias`, `Recuento.cantidad: pz`, `Mundo.hoy` y `Foto.hoy: dias reloj`.
- Datos de casos: `Faltan(Texto, Flotante pz vencido)` y `FaltaMedido(Texto, Flotante pz medido)`.
- Funciones: `necesita`, `a_mano`, `usable`, `para_liberar`, `habra`, `pedido_antes`, `falta`, `falta_para_liberar` y `delta_paso` devuelven `pz`; `armables` devuelve `ud`; `mover`, `cambiar_dia` y `ultima_prioridad` reciben `dias`; `ajustar(delta: ud)`; `orden(cantidad: ud, dia: dias)`; `partes_nuevas(dia: dias)`; `nombre_dia`, `columna` y `fecha_conteo` reciben `dias`.
- Funciones auxiliares de las propiedades: `r_necesita`, `r_a_mano`, `r_disponible`, `r_apartado`, `r_falta`, `r_recibido`, `r_delta` y `r_formada` devuelven `pz`; `r_por_pieza` devuelve `pz/ud`; `r_completas`, `r_armables` y la nueva `r_cubre_todo` devuelven `ud`; `chequeo_mover(delta: dias)` y `chequeo_cantidad(esperada: ud)`.
- Sin unidad: la prioridad, los números de la bitácora, las posiciones en pantalla y las posiciones `k` de los recorridos.

## Errores reales que encontré

1. **Liberación, propiedades «una orden anterior pendiente se lleva primero los componentes» y «a igual día, la prioridad con número menor se sirve primero» (3 lugares).** Para armar una orden de prueba que se lleve todo, la propiedad ponía `cantidad: 1 + suma([r_disponible(m, u.parte, ULTIMO_DIA) para u en ...])`. Eso guarda piezas de componente (pz) en la cantidad de la orden (ud) sin dividir entre las piezas por ud. Solo funcionaba porque todas las listas de ejemplo usan 1 o más piezas por ud: con una parte de 0.5 pz/ud, la orden de prueba se llevaría la mitad y la propiedad podría fallar sin que la herramienta tenga ningún error. El compilador no lo marcó porque **no revisa unidades en el cuerpo de las propiedades** (lo comprobé: `m.hoy + suma([necesita(...)])` en una propiedad compila). Lo encontré al leer y lo confirmé pasando la misma cuenta a una función: «`r_cubre_todo` promete un resultado en ud y da pz». Lo arreglé con una función que sí se revisa, `r_cubre_todo(m, x) -> Flotante ud`, que divide lo disponible de cada parte entre sus piezas por ud. Las dos propiedades siguen pasando.

2. En el planeador no apareció ninguna cuenta que mezcle unidades. Lo único que dejé anotado, porque no es un error de unidades y no cambia el comportamiento:
   - `vencio` (propiedades) escribe `> 7` en vez de `VIGENCIA_CONTEO`, y la propiedad de la barra escribe `/ 20` y `> 20` en vez de `CAPACIDAD_TARIMAS`. Esos números escritos se acomodan a cualquier unidad, así que nadie revisa si siguen coincidiendo con la constante.
   - `p_cuando` compara la posición `k` de una lista (sin unidad) con un día (`k == c`). Es a propósito (el lugar en la lista de nombres es el día de la semana), y compila porque una posición no tiene unidad.

3. Liberación, cosas de texto (no las cambié porque son lo que muestra la herramienta): la tarjeta y la ficha escriben la cantidad de la orden (ud) con «pz» (`texto(o.cantidad) ++ " pz"`, «la cantidad ya está en el mínimo, 5 pz»), igual que las piezas de componente del recuadro de recuento. Y la columna del día suma las ud de productos distintos («piezas por armar»: motores más cajas de bornes). Las dos cosas tienen la misma unidad para el compilador, pero cualquiera que lea la pantalla puede confundirlas.

## Trampas

Cada trampa es una copia de la herramienta ya con unidades, con un solo cambio y una línea `# TRAMPA:` arriba que dice cuál es. Resultados con `./verificar.sh borrador/trampa_*.xyn`.

| Trampa | Error | Resultado |
|---|---|---|
| planeador/`trampa_boton_cantidad_mueve_dia` | `CantidadMas -> mover(o, PASO_CANTIDAD)`: piezas donde van días | **no compila**: «`mover` espera `delta` en dias y recibe pz» |
| planeador/`trampa_tarimas_sin_dividir` | `tarimas()` olvida dividir entre piezas por tarima | **no compila**: «promete un resultado en tarimas y da pz» |
| planeador/`trampa_tarimas_multiplica` | `tarimas()` multiplica por piezas por tarima | **no compila**: «da pz^2/tarimas» |
| planeador/`trampa_recuento_guarda_dia` | Guardar conteo pone `m.hoy` en `a_mano` | **no compila**: «`a_mano` se mide en pz y recibe dias» |
| planeador/`trampa_por_tarima_con_fecha` | `por_tarima` suma `contado` en vez de `por_tarima` | **no compila**: «promete pz/tarimas y da dias» |
| planeador/`trampa_faltante_suma_tarimas` | `faltante` resta `tarimas(m, o)` de las piezas | **no compila**: «resta pz con tarimas» |
| planeador/`trampa_dia_y_cantidad_cruzados_literales` | en los datos de ejemplo, `orden(..., 1, 120, ...)`: cantidad y día cruzados, escritos como números | compila (los números escritos no tienen unidad); **propiedad**: el `requiere` de `orden` se rompe, pasan 4 de 91 |
| planeador/`trampa_indicador_tarimas_con_piezas` | «tarimas por salir» suma `cantidad_total` | compila (`texto` no tiene unidad); **propiedad** «el encabezado cuenta ... las tarimas pendientes», pasan 90 de 91 |
| planeador/`trampa_cantidad_cuenta_renglones` | `cantidad_total` devuelve `largo(o.renglones)` | compila (`largo` no tiene unidad y entra en un resultado `pz`); **propiedad**: 3 del texto de la tarjeta y el panel, pasan 87 de 91 |
| planeador/`trampa_dia_contra_secuencia` | `antes_que` compara `a.dia < b.secuencia` | compila (la secuencia no tiene unidad); **propiedad**, pasan 74 de 91 |
| planeador/`trampa_propiedad_compara_tarimas_con_piezas` | en una propiedad, tarimas del día `==` piezas del día | compila (no hay revisión de unidades en las propiedades); la **propiedad** falla porque los valores no coinciden, pasan 90 de 91 |
| planeador/`trampa_barra_con_piezas` | la barra del día se llena con piezas / capacidad en tarimas | compila (`min(1, pz/tarimas)`: el 1 se acomoda y la figura no revisa unidades); **pasa**, 91 de 91: la propiedad de la barra solo mira las barras rojas |
| liberacion/`trampa_necesita_suma_en_vez_de_multiplicar` | `o.cantidad + suma(por_pieza)` | **no compila**: «suma ud con pz/ud» |
| liberacion/`trampa_necesita_olvida_lista` | `necesita` devuelve `o.cantidad` | **no compila**: «promete pz y da ud» |
| liberacion/`trampa_habra_suma_dias_de_llegada` | `habra` suma `l.dia` en vez de `l.cantidad` | **no compila**: «suma pz con dias» |
| liberacion/`trampa_parte_nueva_cruzada` | parte nueva con `a_mano: dia, contado: 0` | **no compila**: «`a_mano` se mide en pz y recibe dias» |
| liberacion/`trampa_dia_mas_con_paso_de_cantidad` | `DiaMas -> cambiar_dia(m, o, PASO_CANTIDAD)` | **no compila**: «`cambiar_dia` espera dias y recibe ud» |
| liberacion/`trampa_armables_sin_dividir` | `armables` olvida dividir entre `por_pieza` | compila, aunque luego hace `min(ud, pz)`: `menor_de` pierde la unidad; **propiedad** «solo se cuentan piezas completas», pasan 69 de 71 |
| liberacion/`trampa_dia_contra_prioridad` | `antes_que` compara `a.dia < b.prioridad` | compila (la prioridad no tiene unidad); **propiedad**, pasan 63 de 71 |
| liberacion/`trampa_vencido_con_semana_en_dias` | `fecha_conteo` divide los días entre 10 en vez de 7 | compila (el 7 no es «dias por semana»); **propiedad** del texto de la fecha, pasan 70 de 71 |
| liberacion/`trampa_columna_suma_piezas_de_componente` | «piezas por armar» suma las pz de componente en vez de las ud | compila (`texto` no tiene unidad); **pasa**, 71 de 71: ninguna propiedad mira ese texto |
| liberacion/`trampa_cubre_todo_sin_dividir_en_propiedad` | el error real de arriba, otra vez en el cuerpo de la propiedad | compila y **pasa**, 71 de 71 |

En resumen, de 22 trampas: **11 no compilan**, **8 las atrapa una propiedad** y **3 pasan**. Las que no compilan son todas iguales: un valor con unidad entra donde se espera otra (campo, parámetro, resultado, suma o resta). Las que se escapan del compilador siempre pasan por un hueco: un número escrito, `largo`, `texto`, `menor_de`, un campo sin unidad (secuencia, prioridad), una figura o el cuerpo de una propiedad.

## Lo que la guía no alcanzó o me confundió

1. **El cuerpo de una propiedad no se revisa.** La guía dice que las propiedades pueden armar registros «con cualquier dato» (hablando de los orígenes), pero no dice que las unidades tampoco se revisan ahí. Fue justo donde estaba el único error real. Si es a propósito, habría que decirlo; si no, la regla debería ser la misma que en las funciones. Mientras tanto, la forma de que se revise es pasar la cuenta a una función.
2. **`Lista[Flotante pz]` no se puede escribir** («se esperaba ']' y llegó 'pz'»). Por eso `p_vigentes`, `fechas`, `formado(pasos: ...)` y `primera_cantidad` quedaron como `Lista[Flotante]`. La guía dice que la lista conserva la unidad con `suma`, pero no cómo declararla en una firma.
3. **`para todo d: Flotante dias` tampoco se puede escribir** («se esperaba 'NL' y llegó 'dias'»), ni con `entre`. Las variables de las propiedades quedan sin unidad.
4. **`menor_de` y `mayor_de` pierden la unidad.** La guía dice que `abs`, `techo`, `piso`, `redondear` y `suma` la conservan, y no habla de estas dos. Lo comprobé: `min(o.cantidad, menor_de([pz], 0))` compila, y `min(o.cantidad, piso(suma([pz])))` no. Por eso la trampa de `armables` compila.
5. **«Sin unidad» y «sin dimensión» son dos cosas, y la guía las llama igual.** Lo comprobé: una cuenta pz entre pz no entra en un resultado `pz` («promete un resultado en pz y da sin unidad»). Pero `largo(...)`, una posición `k`, la secuencia o la prioridad sí entran donde va `pz` o `dias` sin aviso (trampas de renglones, secuencia y prioridad), porque son números «sin unidad declarada» que no se revisan. La guía usa «sin unidad» para los dos casos; convendría separar «sin dimensión» (se revisa) de «sin declarar» (no se revisa) y decir que `largo` es de los segundos.
6. **Números escritos.** «Un número escrito se acomoda a la unidad con la que se suma o compara». Eso deja pasar el `7` de `vencio` en vez de `VIGENCIA_CONTEO`, el `20` en vez de `CAPACIDAD_TARIMAS`, y los argumentos cruzados `orden(..., 1, 120, ...)`. La pregunta es si `7` debería tener unidad. Mi propuesta: un número escrito en una comparación con una cantidad que tiene unidad podría pedir la constante, o al menos un aviso.
7. **Conversiones.** No hay forma de escribir «7 dias por semana». En `fecha_conteo`, `piso((dia - 1) / 7)` da un número que significa semanas pero queda en `dias`, y `semana >= 0` compara «dias» con 0. No sé si lo correcto es declarar `unidad semanas` con una constante `DIAS_POR_SEMANA: dias/semanas = 7` (no lo probé por no cambiar la herramienta), y la guía no dice si una unidad compuesta con una unidad que nadie más usa está bien.
8. **Fecha y duración.** `hoy`, `contado` y `Orden.dia` son un día del calendario; `VIGENCIA_CONTEO` y `delta` son una cantidad de días. Con una sola unidad, `hoy + hoy` compila, aunque no tiene sentido. La guía no dice si hay forma de separarlas.
9. **Porcentajes y posiciones en pantalla.** La guía no dice qué hacer con ellos. Dejé las posiciones sin unidad. En `columna` y `tarjeta`, `COL_X + (d - 1) * COL_PASO` multiplica días por una constante sin unidad y la suma a otra: compila porque las constantes de dibujo no tienen unidad. Si alguien les pusiera una unidad `px`, haría falta `px/dias` para `COL_PASO`. La barra (`min(1, carga / CAPACIDAD_TARIMAS)`) es la fracción que se llena, y no tiene unidad.
10. **Dónde va la unidad cuando hay `reloj`.** La guía lo dice para el origen (tipo, unidad, origen) pero no para `reloj`. Probé `Flotante dias reloj` y funcionó.
11. **Unidad `dias` y la palabra `dias` de `vale ... dias desde`.** Funcionan juntas (el ejemplo de la guía hace lo mismo), pero se leen igual. Y el compilador no revisa que la vigencia esté en días: con `constante VIGENCIA_CONTEO: Flotante pz = 7` el planeador compila y pasa sus 91 propiedades. Lo esperable es que `vale X dias` pida que X esté en `dias`, o que no tenga unidad.
12. **Lo que el texto dice.** `texto` no tiene unidad, así que una etiqueta que dice «pz» con un número en ud (liberación) o «tarimas» con un número en piezas (trampa del indicador) solo la atrapa una propiedad del texto, si existe.
