# Notas: punto de reorden con «Datos que vencen» (Xyn 9.24)

Resultado del verificador sobre `salida/modulo.xyn`: compila (18 funciones) y pasan las 11 propiedades. Misma interfaz que pide la especificación (`Material`, `Fila`, `Resumen`, `materiales_base`, `posicion`, `reorden`, `cobertura`, `estado_de`, `cantidad_a_pedir`, `revision`, `resumen`, `vencida`). Datos base iguales que en 9.20: cuatro vencidas (RF-102, RF-104, RF-107, RF-111), 1 «Pedir ya» (RF-101, 250 piezas, $23,000), 2 «Vigilar», 5 «Bien», 4 «Revisar dato».

## 1. El mecanismo

- El campo es `demanda: Flotante vale 30 dias desde calculada`. `m.demanda` suelto no compila.
- Toda decisión de pedido abre la demanda con `segun m.demanda al HOY` (en `vencida`, `reorden`, `maximo`, `estado_de`, `cantidad_a_pedir`) y el compilador exige `Vigente` y `Vencido`.
- La única lectura deliberada de una demanda vencida es la de la cobertura: `d = m.demanda aunque vencido`.
- Las reglas internas reciben la demanda ya abierta como número: `reorden_con(m, d)`, `estado_con(m, d)`, `cantidad_con(m, d)`. Llevan `requiere: no vencida(m)` como segunda red (ver sección 4: es lo único que frena en ejecución las formas de abrir la demanda contra otra fecha).
- Se quedan los `asegura` de `estado_de`, `cantidad_a_pedir`, `fila_de` y `revision`, y se agregan a `reorden` y `maximo`: son los que atrapan a quien abre bien la demanda pero usa el valor de la rama `Vencido`.
- Con demanda vencida, `reorden` y `maximo` dan 0 (antes tenían `requiere` y detenían el programa).

## 2. Qué quité y cuánto mide

| | 9.20 | 9.24 |
|---|---|---|
| Líneas del archivo | 282 | 261 |
| Líneas de código sin comentarios ni blancos, antes de las propiedades | 138 | 128 |
| Líneas sin comentarios ni blancos, todo el archivo | 213 | 202 |
| Funciones | 21 | 18 |
| Propiedades | 11 | 11 |

Quité:
- `tipo Demanda = | Vigente | Vencida`: lo da la forma nueva.
- Las tres puertas `demanda_de` (con su `asegura`), `demanda_para_pedido` (con su `requiere`) y `demanda_para_cobertura`: ahora son `segun m.demanda al HOY` y `aunque vencido`.
- La constante `VIGENCIA` (los 30 días están en el tipo) y la cuenta `m.calculada < HOY - VIGENCIA` de `vencida`, que ahora abre el dato.
- `estado_vigente` y `cantidad_vigente`, con su `requiere ... y d == m.demanda`: pasan a `estado_con` y `cantidad_con`, que reciben `d`.
- El `requiere: no vencida(m)` de `reorden` y `maximo` (ahora atienden `Vencido` y dan 0, con `asegura`).
- Mi propia `casi_igual`: la guía 9.24 ya la trae.

Conservé las 11 propiedades. Cambié una: «punto de reorden y máximo» ahora recorre los días 1 a 365 y pide 0 cuando está vencida, en vez de probar solo días vigentes.

La reducción es modesta (unas 10 líneas de código): la forma nueva quita las puertas, pero las reglas siguen necesitando recibir la demanda abierta, y los contratos que atrapan errores *dentro* de la rama `Vencido` siguen siendo necesarios.

## 3. Los 9 descuidos sembrados

Copias en `borrador/` (ya borradas), cada una con un descuido adaptado al módulo nuevo.

| # | Descuido (9.24) | 9.20 | 9.24 | Cómo y mensaje |
|---|---|---|---|---|
| e1 | `cantidad_a_pedir` con `segun m.demanda al HOY` que olvida `Vencido` | Sí, compilar | **Sí, compilar** | «falta el caso Vencido: un dato con vigencia puede estar vigente o vencido, y hay que decir qué hacer en los dos» |
| e2 | `cantidad_a_pedir` se salta el `segun`: `cantidad_con(m, m.demanda)` | Sí, contrato | **Sí, compilar** | ««demanda» de Material vale 30 días desde «calculada»: ábrelo con «segun x.demanda al hoy», con los casos Vigente(d) y Vencido(d, dias), o léelo a la vista con «x.demanda aunque vencido»». Si se escribe `cantidad_con(m, m.demanda aunque vencido)`, compila y lo atrapa el `requiere` de `cantidad_con` (5 propiedades fallan) |
| e3 | `Vencido(d, _) -> redondear_a_lote(d * (...) - posicion(m), m.lote)` | Sí, contrato | **Sí, contrato** | Compila. `asegura` de `cantidad_a_pedir` (y `fila_de`, `revision`): fallan 5 propiedades, entre ellas «revisión ordenada», que no mira cantidades; la sonda `f.clave == f.clave` sobre `fila_de(RF-104)` también falla, así que es contrato |
| e4 | Función nueva `pedido_sugerido` que lee `m.demanda * (...)` | **No** | **Sí, compilar** | el mismo mensaje de «demanda» de Material vale 30 días |
| e5 | `resumen` calcula `valor_total` por su cuenta con `m.demanda` | Sí, propiedad | **Sí, compilar** | el mismo mensaje |
| e6 | `estado_de` con `Vencido(d, _) -> si posicion(m) <= d * (...) entonces "Pedir ya" sino "Bien"` (o `estado_con(m, d)`) | Sí, contrato | **Sí, contrato** | Compila. `asegura` de `estado_de` (con `estado_con`, también su `requiere`); 6 propiedades fallan y la sonda también |
| e7 | `fila_de` calcula la cantidad a mano con `m.demanda` | Sí, contrato | **Sí, compilar** | el mismo mensaje de «demanda» |
| e8 | `revision` renueva la fecha: `fila_de(m con { calculada: HOY })` | Sí, propiedad | **Sí, compilar** | ««con» cambia «calculada» sin cambiar «demanda»: una fecha nueva necesita el dato nuevo que se calculó en ella» |
| e9 | Función nueva `pedido_urgente`: `cantidad_a_pedir(m con { calculada: HOY })` | **No** | **Sí, compilar** | el mismo mensaje de «con» |

Resumen: 9.20 atrapó 7 de 9 (1 al compilar, 4 por contrato, 2 por propiedad). 9.24 atrapa 9 de 9: **7 al compilar y 2 por contrato** (e3, e6). Los dos que son contrato son errores *dentro* de la rama `Vencido`: la forma nueva entrega el número vencido en `Vencido(d, dias)` y no impide usarlo.

Un detalle del verificador, igual que en 9.20: cuando se rompe un contrato dentro de una propiedad, solo dice `FALLA «propiedad»` con el contraejemplo, sin nombrar el `requiere` o `asegura`. Lo confirmé con una propiedad sonda que no puede ser falsa.

## 4. Lo más importante: formas de esquivar la vigencia que todavía pasan

Las probé como funciones nuevas `pedido(m)` en copias del módulo. Todas **compilan y dejan pasar 11 de 11 propiedades**. Para cada una agregué una sonda que pide `pedido(RF-104) == 110` (RF-104 está vencida desde el día 300; 110 piezas es lo que pediría si estuviera vigente): «sí, pide 110» significa que hace un pedido con la demanda vencida sin que nada se detenga.

### a) Renovar la fecha con `con` dando también la demanda (rompe la regla del `con`)

La regla del `con` solo mira que se escriba `demanda` junto a `calculada`, no de dónde viene el valor. Tres formas, las tres **piden 110 sin ningún error, ni al compilar ni al correr**:

```
fn pedido(m: Material) -> Flotante
    efectos: ninguno
=
    cantidad_a_pedir(m con { calculada: HOY, demanda: posicion(m) / cobertura(m) })
```

Esta es la peor: no aparece `demanda` leída, ni `aunque vencido`, ni `Vencido`. La cobertura se calcula, por especificación, con la demanda vencida, y `posicion(m) / cobertura(m)` la devuelve (salvo demanda 0, donde da posicion / 999). Nada en la forma nueva puede ver que un número derivado de la cobertura es la demanda vencida.

```
    segun m.demanda al HOY
        Vigente(d) -> cantidad_con(m, d)
        Vencido(d, _) -> cantidad_a_pedir(m con { demanda: d, calculada: HOY })
```

Sin `aunque vencido`: el número sale de la rama `Vencido` y vuelve a entrar con fecha nueva.

```
    cantidad_a_pedir(m con { calculada: HOY, demanda: m.demanda aunque vencido })
```

Lleva `aunque vencido` a la vista, pero compila igual. Lo mismo con un registro completo, que la guía siempre permite: `Material { ..., demanda: m.demanda aunque vencido, calculada: HOY }`. Y se puede tomar la fecha de otro material vigente en vez de `HOY` (`m con { calculada: f.calculada, demanda: posicion(m) / cobertura(m) }` con `f` = RF-103): también pide 110.

El `requiere: no vencida(m)` de las reglas internas **no** atrapa ninguna de estas, porque el material que llega ya está «vigente».

### b) Abrir la demanda contra otra fecha (`al` acepta cualquier expresión)

`al` no exige la constante `HOY`: acepta cualquier número, y el nombre `HOY` se puede tapar.

```
    HOY = m.calculada
    segun m.demanda al HOY
        Vigente(d) -> cantidad_con(m, d)
        Vencido(_, _) -> 0
```

Se lee igual que la forma correcta, pero `HOY` ya es la fecha del dato, así que siempre sale `Vigente`. También pasan `segun m.demanda al m.calculada`, `segun m.demanda al 300` y un parámetro llamado `HOY` (`fn pedido(m: Material, HOY: Flotante)` llamado con `m.calculada`).

### c) Sacar el número sin `aunque vencido`

```
    d = segun m.demanda al HOY
        Vigente(x) -> x
        Vencido(x, _) -> x
    cantidad_con(m, d)
```

y `cantidad_con(m, posicion(m) / cobertura(m))`, y `cantidad_con(m, m.demanda aunque vencido)`.

**En los casos b) y c) el compilador y las 11 propiedades callan, pero la segunda red sí actúa en ejecución**: como `cantidad_con` lleva `requiere: no vencida(m)`, la sonda con RF-104 se detiene con error de contrato en vez de pedir 110. Por eso conservé ese `requiere`. No los atrapa el verificador, solo porque ninguna propiedad llama a una función que acaba de nacer; en producción, el primer material vencido que pase por ahí detiene el programa. Si la función nueva hace la cuenta a mano en vez de llamar a `cantidad_con`, ni eso.

### Qué no pude esquivar

Leer `m.demanda` suelto en cualquier lugar (también dentro de un recorrido `[x.demanda para x en ms]` o en `m.demanda es Vigente`) y cambiar `calculada` con `con` sin escribir `demanda` (también `m con { calculada: m.calculada + 100 }`): las dos se rechazan al compilar.

### Conclusión

La forma nueva cierra el descuido *distraído*: los nueve de la tabla, incluidos e4 y e9, que en 9.20 pasaban. No cierra el descuido de quien *quiere* pedir aunque el dato esté vencido, y dos caminos no dejan rastro en el texto: renovar con `con { calculada: HOY, demanda: posicion(m) / cobertura(m) }` y tapar `HOY` con un nombre local. Lo que haría falta en el lenguaje: que `al` solo acepte una constante de fecha (o que `HOY` sea reservada), que la regla del `con` exija que la demanda nueva no venga de un dato vencido ni de algo calculado con él (seguir el «aunque vencido» como contaminación en los valores derivados, la cobertura incluida), y la propiedad automática de independencia que proponían las notas de 9.20.
