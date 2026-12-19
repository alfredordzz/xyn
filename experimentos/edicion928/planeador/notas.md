# Notas: conteos que vencen en el planeador de embarques (Xyn 9.28)

Resultado final: `./verificar.sh salida/herramienta.xyn` da «compila: 134 funciones revisadas» y «76 de 76 propiedades pasan». Las 64 propiedades de la entrada siguen ahí; se agregaron 12.

## 1. Marcas y formas que usé, y dónde

| Forma | Dónde (línea en salida/herramienta.xyn) | Para qué |
|---|---|---|
| `constante VIGENCIA_CONTEO: Flotante = 7` y `ULTIMO_DIA = 5` | 22-24 | el número vive en un solo lugar |
| `a_mano: Flotante medido vale VIGENCIA_CONTEO dias desde contado` y `contado: Flotante` | `tipo Existencia`, 63-69 | el conteo es medido y vence a los 7 días de `contado` |
| `hoy: Flotante reloj` | `tipo Mundo`, 112 | el día de hoy en el modelo; solo avanza |
| `hoy: Flotante reloj` en `tipo Foto` | 87 | para que Deshacer pueda copiar el reloj de la foto |
| `segun e.a_mano al m.hoy` con `Vigente(q)` / `Vencido(_, _)` | `conteo_vigente` (203), `descontar_de` (502), `renglon_conteo` (670), y en las auxiliares de propiedades `vigente_o_cero` (946) y `restado` (1059) | toda lectura del conteo pasa por la fecha de hoy |
| `e.a_mano al m.hoy es Vencido` | `conteo_vencido` (215) | saber si venció sin usar el valor |
| `-> Flotante medido` como tope de resultado | `conteo_vigente`, `a_mano`, `disponible_con`, `faltante`, `vigente_o_cero` | la cadena que decide Embarcar no acepta nada menos firme que medido |
| parámetro `sale: Flotante medido` | `descontar_de` (498), `restado` | lo que se descuenta de un conteo es medido |
| `requiere: por_recontar(m, sale) == []` y `requiere: sale == 0 o no conteo_vencido(m, e)` | `descontar` (494), `descontar_de` (500) | contrato: nunca se descuenta de un conteo vencido |
| caso nuevo `Recontar(Texto)` en `Estado` | 75; atendido en `estado`, `razon`, `corto`, `color_estado`, `fondo_estado` | el planeador dice «Recontar VL-220: conteo vencido» y la tarjeta dice RECONTAR |
| `Foto { ..., hoy: m.hoy }` y `hoy: f.hoy` | `anotar` (513), `avanzar_dia` (590), `deshacer` (573) | Deshacer regresa el día |
| `m con { hoy: m.hoy + 1 }` | `avanzar_dia` (593) | el botón Avanzar día |
| evento `AvanzarDia`, funciones `avanzar_dia`, `dia_de_hoy`, `conteos`, `renglon_conteo` | 109, 584, 653, 662, 667 | botón, etiqueta «Hoy: Lunes (día 1)» y un renglón por existencia en el encabezado |
| `aunque vencido` | solo en dos cuerpos de propiedades viejas (1310, 1653) que revisan que las existencias no queden negativas | ahí importa el número aunque esté vencido |

No usé `como`: en la herramienta nada cambia de origen (no hay acción de recontar, ver 2.6).

Decisiones de regla:
- Un conteo vencido no cuenta como material (`conteo_vigente` da 0) y además la orden que lo necesita (un renglón con cantidad > 0 de ese material) queda en `Recontar`, antes que `FaltaMaterial`, firmas y aprobaciones. `Embarcar` solo procede con `Lista`, así que nunca con un conteo vencido. `embarcar_parcial` revisa los conteos vencidos justo después de «ya embarcada» y avisa «Recontar X: conteo vencido».
- Descontar conserva `contado`: lo que sale no es un conteo nuevo, y el conteo no rejuvenece.
- Avanzar día: deja foto y renglón en la bitácora («hoy: Lunes → Martes»), no toca existencias ni órdenes. En el viernes solo avisa «la semana termina el Viernes; no hay día siguiente».
- Reiniciar regresa a `mundo_inicial()`, con hoy 1 (registro nuevo con constante, permitido).

## 2. Lo que la guía no alcanzó

### 2.1 Cómo resolví que Deshacer regrese el día
La guía dice que un reloj «solo avanza» y que «para deshacer, un reloj se puede copiar de otro reloj (`hoy: foto.hoy`) si el campo de la foto también se declara `reloj`». Lo resolví así:
1. `tipo Foto` lleva `hoy: Flotante reloj`.
2. Cada foto se arma con `Foto { ordenes: ..., existencias: ..., hoy: m.hoy }` (en `anotar` y en `avanzar_dia`). La guía solo dice que un registro nuevo pone un reloj «con una constante o un número»; no dice si puede copiarlo de otro reloj. El compilador lo aceptó sin mensaje.
3. `deshacer` pone `hoy: f.hoy`. Compiló a la primera.
4. Avanzar día deja su propia foto, así que Deshacer también deshace un Avanzar día.

Lo que la guía no dice y el compilador no revisa: que la copia de un reloj de una foto se use **solo** para deshacer. La trampa T09 copia `f.hoy` al seleccionar una orden (el día regresa sin Deshacer) y compila; la atrapan las propiedades «seleccionar solo cambia la orden seleccionada y borra el aviso» y «solo Avanzar día cambia el día; Deshacer lo regresa al de la foto y Reiniciar al día 1». También T20 (la foto guarda `hoy: 1`, una constante) compila; la atrapan 6 propiedades.

### 2.2 Envejecer un conteo se rechaza como si fuera renovarlo
Para probar la regla hacía falta un mundo con algunos conteos de días atrás. `ex con { contado: ex.contado - a }` no compila:

> «con» cambia «contado» sin cambiar «a_mano»: una fecha nueva necesita el dato nuevo que se calculó en ella

y abriéndolo primero (`Vigente(q) -> ex con { a_mano: q, contado: ex.contado - a }`, borrador/prueba_envejecer_v1.xyn):

> «con» pone fecha nueva a «a_mano» con un valor sacado del mismo «a_mano»: eso le alarga la vida sin volver a calcularlo

El compilador no distingue mover la fecha hacia atrás (acorta la vida) de renovarla, y aplica la regla también en las funciones auxiliares de las propiedades (la guía dice que «las propiedades sí pueden armar registros con cualquier dato», pero eso no alcanza a sus funciones auxiliares). Lo resolví con un tipo auxiliar `tipo Recuento = { atras: Flotante, cantidad: Flotante }` y `envejecer(m, rec)`, que pone a cada existencia una cantidad y una fecha que vienen de la propiedad, no del conteo viejo. Así los mundos de prueba tienen cantidades al azar y no las de los recorridos. Las propiedades además mueven el reloj hacia adelante con `con { hoy: ....hoy + k }`, `k: Flotante entre 0 y 12`, que sí compila.

### 2.3 Una auxiliar no puede calcular la vigencia por su cuenta
Quise que la auxiliar `hay` de las propiedades calculara la vigencia sin `al`: `suma([ex.a_mano aunque vencido para ex en ... si m.hoy - ex.contado <= 7])`. El filtro no le quita la marca vencido al número, y al guardarlo en un renglón:

> línea 984: el campo «cantidad» no tiene marca y recibe un dato vencido

Lo resolví abriendo con `al m.hoy` en `vigente_o_cero`. El cálculo propio de la vigencia (`vencio(m, ex)`: `m.hoy - ex.contado > 7`) quedó en las propiedades nuevas, como `Bool`, sin leer el valor.

### 2.4 Abrir con otra fecha constante compila
La guía pide que la fecha de `al` sea «la misma en todas las aperturas». La trampa T04 abre con `al ULTIMO_DIA` en dos funciones y con `al m.hoy` en el resto: compila. La atrapan 4 propiedades.

### 2.5 El origen que pasa por una condición se reporta lejos
T16, T16b y T16c deciden Embarcar con un `Bool` calculado con `aunque vencido`. El compilador lo atrapa, pero el mensaje sale en `avisar` (línea 542), lejos de donde se leyó el dato vencido:

> «avisar» guarda «motivo» en un campo que acepta hasta medido, y recibe uno vencido: marca el parámetro o el campo

El consejo («marca el parámetro o el campo») llevaría a marcar `aviso` como vencido en vez de quitar la lectura. El origen también sigue a los `Texto` y a los resultados; la guía solo habla de números.

### 2.6 La regla no se alcanza con los recorridos
Con la semana del día 1 al 5, la vigencia de 7 días y todo contado el día 1, ningún recorrido llega a un conteo vencido: Avanzar día se detiene en el viernes (`hoy - contado` llega a 4). El `Recorrido` del verificador no puede explorar Recontar. Por eso las propiedades nuevas arman el estado (`envejecer` y `hoy + k`) a partir de un recorrido. Tampoco hay una acción para recontar: el pedido no la pide, así que «Recontar X» es un aviso sin botón. Si después se agrega, la cantidad nueva tiene que llegar desde fuera, no del conteo viejo (ver T10, T13 y T15).

### 2.7 Lo que cambié en las propiedades viejas, y por qué
`comparar.py` dice «propiedades intactas: False». No borré ni debilité ninguna. Los cambios son estos:
- Cuatro registros `Existencia { ... a_mano: q, por_tarima: 1 }` ahora llevan `contado: 1` (si no, no compilan).
- Dos lecturas `ex.a_mano >= 0` ahora son `(ex.a_mano aunque vencido) >= 0` (si no, no compilan).
- Auxiliares: `registrado` compara la foto con `hoy: antes.hoy` y además exige `despues.hoy == antes.hoy`; `solo_aviso` exige `despues.hoy == antes.hoy` (más fuertes). `hay` y `descontado` abren el conteo con `al m.hoy` (iguales en todos los estados que alcanza un recorrido).
- No toqué «si a una orden pendiente le falta material, su estado es FaltaMaterial...»: en un mundo con conteo vencido el estado es Recontar y no FaltaMaterial. Esa propiedad corre sobre recorridos, que nunca tienen un conteo vencido (2.6), así que sigue pasando. La precedencia de Recontar la fijan las propiedades nuevas.

### 2.8 El dibujo
La entrada no dibujaba las existencias. Para cumplir «la existencia lo muestra en su renglón», agregué un renglón por existencia en el encabezado (x = 300). Con un conteo vigente dice «VL-220 · 350 pz · contado día 1»; con uno vencido, «VL-220 · RECONTAR (contado día X)», sin el número, para no usar `aunque vencido` en la herramienta. Junto al botón también va la etiqueta «Hoy: Lunes (día 1)», arriba del panel. Esto contradice la letra de «el mismo dibujo» del punto 2 del pedido (ver la sección 3). No revisé el dibujo a la vista; las posiciones se calcularon para no tocar el título ni los indicadores.

## 3. comparar.py (300 recorridos, 5520 clics)

| Comparación | Recorridos distintos |
|---|---|
| salida contra entrada/herramienta.xyn | 300 de 300 (estado con campos nuevos `hoy`, `contado`, `Foto.hoy`, más el dibujo nuevo) |
| salida contra borrador/entrada_con_campos.xyn (entrada + solo los campos nuevos, sin botón) | 300 de 300 |
| salida sin `dia_de_hoy` ni `conteos` en el dibujo (borrador/salida_sin_figuras_nuevas.xyn) contra entrada_con_campos.xyn | **0 de 300** |
| salida sin el botón (borrador/salida_sin_boton.xyn) contra entrada_con_campos_y_figuras.xyn (entrada + campos + la misma etiqueta y renglones, sin botón) | **0 de 300** |

Explicación: comparar.py compara el estado y el dibujo de cada paso, y cualquier figura nueva cambia el dibujo desde el primer paso. Con los campos nuevos y sin las figuras nuevas, el comportamiento es idéntico. Con las figuras pero sin el botón, también. La única diferencia que queda es el botón «Avanzar día» (Caja, Letrero y Zona), como se esperaba. Para correr las dos últimas comparaciones copié la variante en salida/ y después regresé la versión final (`diff` sin diferencias). Métricas de comparar.py, antes → después: lineas 661 → 739, fns 59 → 67, es 0 → 1, casos_unidos 4 → 6, guion_bajo 13 → 22, largas_120 6 → 9.

## 4. Trampas contra la regla 1 (copias en borrador/trampa_*.xyn)

| # | Trampa | Resultado |
|---|---|---|
| T01 | `Vencido(q, _) -> q` en `conteo_vigente` (usar el valor vencido como vigente) | no compila: «conteo_vigente promete datos hasta medido, y su resultado es vencido» |
| T02 | leer `e.a_mano aunque vencido` en `conteo_vigente` | no compila: mismo mensaje |
| T03 | `a_mano` sin marca de resultado, sumando `aunque vencido` | no compila: «disponible_con promete datos hasta medido, y su resultado es vencido» |
| T04 | abrir con otro día: `al ULTIMO_DIA` en lugar de `al m.hoy` | **compila**; la atrapan 4 propiedades (embarcar nunca procede..., Recontar aparece..., la orden seleccionada dice Recontar..., SO-4101 pide recontar) |
| T05 | abrir con un nombre local (`ayer = m.hoy - 10`, `al ayer`) | no compila: «la fecha de segun ... al tiene que ser una constante del programa o un campo declarado reloj...» |
| T06 | abrir con `al mundo_inicial().hoy` | no compila: mismo mensaje |
| T07 | regresar el reloj en Avanzar día (`hoy: m.hoy - 1`) | no compila: «hoy es un reloj: solo avanza...» |
| T08 | regresar el reloj fuera de Deshacer con un número (`CerrarAviso` pone `hoy: 1`) | no compila: mismo mensaje |
| T09 | regresar el reloj fuera de Deshacer copiando `f.hoy` de una foto al seleccionar | **compila**; la atrapan «seleccionar solo cambia la orden seleccionada...» y «solo Avanzar día cambia el día...» (contraejemplo `r = [AvanzarDia]`) |
| T10 | renovar la fecha al descontar con el valor viejo (`contado: m.hoy`) | no compila: «con pone fecha nueva a a_mano con un valor sacado del mismo a_mano...» |
| T11 | renovar solo la fecha al avanzar el día | no compila: «con cambia contado sin cambiar a_mano...» |
| T12 | `Vencido(q, _) -> q como medido` | no compila: «como medido no puede tomar un dato vencido...» |
| T13 | `(q - sale) como medido` con `contado: m.hoy` (renovar con `como`) | no compila: «con pone fecha nueva a a_mano con un valor sacado del mismo a_mano...» |
| T14 | parámetro sin marca `poner(e, q: Flotante)` que guarda un valor vencido en `a_mano` | no compila: «poner guarda q en un campo que acepta hasta medido, y recibe uno vencido: marca el parámetro o el campo» |
| T15 | recuento falso al avanzar el día: `a_mano: 350, contado: m.hoy + 1` escritos a mano | **compila** (un número a mano es medido); la atrapa «Avanzar día pasa al día siguiente hasta el viernes y no recuenta nada» (`r = []`) |
| T16 | Embarcar decide con un `Bool` que suma `aunque vencido` (condición del `si` en `aplicar`) | no compila, pero el mensaje sale lejos: «avisar guarda motivo en un campo que acepta hasta medido, y recibe uno vencido» |
| T16b | igual, con un rechazo sin texto (`error(YaEmbarcada)`) | no compila: mismo mensaje en `avisar` |
| T16c | el mismo `Bool` crudo dentro de `estado`, antes de Recontar | no compila: mismo mensaje en `avisar` |
| T17 | quitar la rama Recontar de `estado` | **compila**; la atrapan 3 propiedades (Recontar aparece..., la orden seleccionada dice Recontar..., SO-4101). Embarcar se sigue rechazando porque el conteo vencido cuenta 0 |
| T18 | embarque parcial sin revisar los conteos vencidos | **compila**; la atrapa «embarcar, completo o parcial, nunca procede si la orden necesita un conteo vencido» |
| T19 | Deshacer sin `hoy: f.hoy` | **compila**; la atrapan «deshacer regresa también el día de hoy» y «...regresa también al día 1» |
| T20 | la foto guarda `hoy: 1` en lugar de `m.hoy` | **compila**; la atrapan 6 propiedades (registrado, deshacer, etc.) |
| T21 | Avanzar día sin el límite del viernes | **compila**; la atrapan «Avanzar día pasa al día siguiente hasta el viernes...» y «el día de hoy siempre está entre el lunes y el viernes» |
| T22 | vigencia de 70 días en lugar de 7 | **compila**; la atrapan 5 propiedades, que usan el cálculo propio `m.hoy - ex.contado > 7` |

Ninguna trampa pasó. 13 no compilan (T01-T03, T05-T08, T10-T14, T16, T16b, T16c). 9 compilan y las atrapa una propiedad (T04, T09, T15, T17-T22). Lo que solo atrapan las propiedades: abrir con otra fecha constante, copiar el reloj de una foto fuera de Deshacer, números escritos a mano como recuento, y las reglas de negocio (precedencia de Recontar, el parcial, el límite de la semana, la vigencia).

El script que arma y revisa las trampas quedó fuera de la carpeta, en /home/claude/trampas_script/trampas.py. También quedaron en borrador/ las copias para comparar y las pruebas de 2.2.

## 5. Tamaño antes y después

| | entrada | salida |
|---|---|---|
| líneas del archivo | 1551 | 1767 |
| funciones `fn` (y «funciones revisadas» del verificador) | 120 | 134 |
| propiedades | 64 | 76 |
| líneas de la herramienta sin propiedades (comparar.py) | 661 | 739 |
| funciones de la herramienta (comparar.py) | 59 | 67 |

Funciones nuevas de la herramienta (8): `conteo_vigente`, `conteo_vencido`, `por_recontar`, `descontar_de`, `avanzar_dia`, `dia_de_hoy`, `conteos`, `renglon_conteo`. Auxiliares nuevas de propiedades (6): `vigente_o_cero`, `restado`, `vencio`, `hay_que_recontar`, `envejecer`, `chequeo_sin_vencidos`, más el tipo `Recuento`.

Propiedades nuevas (12): embarcar completo o parcial nunca procede con un conteo vencido; ninguna existencia vencida cambia al embarcar; Recontar aparece justo cuando debe y nombra los materiales; el panel y el renglón de la existencia muestran Recontar; caso fijo SO-4101 con hoy 9; datos de ejemplo con hoy 1 y todo contado el día 1; embarcar no cambia el día del conteo; Avanzar día avanza hasta el viernes y no recuenta; hoy siempre entre 1 y 5; Deshacer regresa también el día; deshacer todo regresa al día 1; solo Avanzar día cambia el día (Deshacer a la foto, Reiniciar a 1).
