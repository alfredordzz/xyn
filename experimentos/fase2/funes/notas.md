# Notas: punto de reorden con demandas que caducan

Resultado del verificador sobre `salida/modulo.xyn`: compila (21 funciones) y pasan las 11 propiedades.

Datos base: hay **cuatro** demandas vencidas, no tres: RF-102 (día 320), RF-104 (300), RF-107 (290) y RF-111 (310). El límite es `calculada < 325`; el día 325 todavía vale. Resumen: 1 «Pedir ya» (RF-101, 250 piezas, $23,000), 2 «Vigilar», 5 «Bien», 4 «Revisar dato», valor total $23,000.

## 1. El mecanismo y por qué

Xyn no tiene campos privados, ni tipos opacos, ni módulos que escondan un constructor: `m.demanda` se puede leer desde cualquier función. Así que no se puede hacer *imposible* tocar el número. Lo que sí ofrece la guía son tres cosas que, juntas, cubren casi todo el camino normal:

1. **Un tipo con casos para la demanda** (lo revisa el compilador):

        tipo Demanda =
            | Vigente(Flotante)
            | Vencida(Flotante)

    `demanda_de(m)` es la puerta normal. Quien decide algo con la demanda escribe un `segun`, y el verificador **rechaza al compilar** el `segun` que no atienda `Vencida`. La guía dice que sobre un tipo con casos no hay caso general, así que tampoco se puede escribir un comodín para esquivarla. `cantidad_a_pedir` y `estado_de` deciden así.

2. **Una puerta numérica con `requiere`** (la revisa cada llamada): `demanda_para_pedido(m)` da el número solo si `no vencida(m)`. `reorden`, `maximo`, `estado_vigente` y `cantidad_vigente` llevan también `requiere: no vencida(m)`. Si alguien llama cualquier cálculo de pedido con una demanda vencida, el programa se detiene con un error de contrato. Como el verificador cuenta un contrato roto como falla de propiedad, basta con que *alguna* propiedad pase por ahí con un material vencido (y `materiales_base()` trae cuatro).

3. **`asegura` en las salidas** (lo revisa cada llamada): `cantidad_a_pedir` asegura `resultado == 0 o no vencida(m)`; `fila_de` asegura que `vencida` coincide y que una fila vencida tiene cantidad 0; `revision` asegura que toda fila vencida tiene cantidad y valor 0; `demanda_de` asegura que el caso coincide con `vencida(m)`; `estado_de` asegura que da «Revisar dato» exactamente cuando está vencida. Esto atrapa al que escribe la regla mal *dentro* de una función con contrato, aunque no haya llamado a ninguna puerta.

La cobertura es la única regla que puede usar una demanda vencida, y lo hace por una puerta con nombre propio, `demanda_para_cobertura`, para que el uso sea deliberado y se vea al leer.

Encima de esto van las propiedades: la principal dice que para un material vencido la cantidad es 0 **y no cambia si se cambia la demanda** (independencia, no solo «da 0»), y otra dice que cambiar las demandas vencidas de una lista al azar no cambia el resumen.

## 2. Qué tan bien lo impide

Bien en el camino por el que pasa el módulo; mal fuera de él. Todo lo que no es el `segun` es revisión en tiempo de ejecución: el compilador solo obliga a atender `Vencida` a quien *elige* pasar por `demanda_de`. Las garantías viven en los contratos de las funciones que ya existen; una función nueva no hereda ninguna.

**El error que sigue pasando sin que el verificador lo note** (sembrado como e4, 11 de 11 propiedades pasan):

    fn pedido_sugerido(m: Material) -> Flotante
        efectos: ninguno
    =
        redondear_a_lote(m.demanda * (m.entrega + m.seguridad + DIAS_MAXIMO) - posicion(m), m.lote)

Lee el campo directo, no tiene `requiere` ni `asegura`, y ninguna propiedad la llama. Para RF-104 (vencida) da un pedido de 110 piezas, y nada se queja. Lo mismo pasa con una variante más sutil (e9, también pasa): *lavar la fecha*, que deja contento a todo contrato que mire el material copiado:

    fn pedido_urgente(m: Material) -> Flotante
        efectos: ninguno
    =
        cantidad_a_pedir(m con { calculada: HOY })

Otro límite: `Vencida(d)` trae el número dentro. Quien escribe `Vencida(d) -> algo_con(d)` compila sin problema; lo atrapa el `asegura`, no el tipo (e3). Lo dejé así porque la cobertura sí necesita ese número.

Un detalle práctico: cuando un contrato se rompe dentro de una propiedad, el verificador de este experimento solo reporta `FALLA «propiedad»` con el contraejemplo; no dice qué `requiere` o `asegura` se rompió, aunque la guía dice que el error de contrato nombra a quien llamó. Para saber que fueron los contratos agregué una propiedad sonda que no puede ser falsa (`f.clave == f.clave` sobre `fila_de` de un material vencido): falló en e2, e3, e6 y e7, así que ahí fue el contrato y no la afirmación.

## 3. Errores sembrados

Copias en `borrador/` (ya borradas), cada una con un descuido de alguien que usa una demanda vencida:

| # | Descuido | ¿Atrapado? | Cómo |
|---|----------|-----------|------|
| e1 | En `cantidad_a_pedir`, el `segun demanda_de(m)` olvida el caso `Vencida` | **Sí, al compilar** | «`segun` no cubre todos los casos de Demanda; faltan: Vencida» |
| e2 | `cantidad_a_pedir` se salta el `segun` y llama directo `cantidad_vigente(m)` | **Sí, contrato** | `requiere: no vencida(m)` de `cantidad_vigente` se rompe; 5 propiedades fallan |
| e3 | En el `segun`, `Vencida(d) -> redondear_a_lote(d * (...) - posicion(m), m.lote)` | **Sí, contrato** | `asegura` de `cantidad_a_pedir` (y de `fila_de`); 5 propiedades fallan |
| e4 | Función nueva `pedido_sugerido` que lee `m.demanda` sin contrato | **No** | Compila y pasan 11 de 11 |
| e5 | `resumen` calcula `valor_total` por su cuenta con `m.demanda` | **Sí, propiedad** | «nunca produce valor de pedido» (compara contra `cantidad_a_pedir`) y «cambiar demandas vencidas no cambia el resumen»; `resumen` no tiene `asegura` |
| e6 | `estado_de` con `Vencida(d) -> si posicion(m) <= reorden(m) ...` | **Sí, contrato** | `requiere` de `reorden`; 6 propiedades fallan |
| e7 | `fila_de` calcula la cantidad a mano con `m.demanda`, sin `cantidad_a_pedir` | **Sí, contrato** | `asegura` de `fila_de` (fila vencida con cantidad > 0) |
| e8 | `revision` lava la fecha: `fila_de(m con { calculada: HOY })` | **Sí, propiedad** | el `asegura` de `revision` **no** lo ve (la fila ya dice `vencida: falso`); lo atrapan «revisar == número de vencidos» y los datos base |
| e9 | Función nueva `pedido_urgente` que lava la fecha antes de `cantidad_a_pedir` | **No** | Compila y pasan 11 de 11 |

Resumen: 1 atrapado al compilar, 4 por contrato, 2 por propiedad, 2 sin atrapar. Los dos que pasan tienen la misma forma: **código nuevo fuera de las funciones con contrato**, que lee el campo o fabrica un material con otra fecha.

## 4. La forma que me habría gustado tener

El problema de fondo es que la caducidad es una propiedad *del dato*, pero en Xyn solo puedo ponerla en *las funciones* que lo usan. Imagino una anotación de vigencia en el campo, revisada por el compilador:

    tipo Material = {
        clave: Texto,
        ...
        calculada: Dia,
        demanda: Flotante vale 30 dias desde calculada,
        ...
    }

    constante HOY: Dia = 355

Con estas reglas:

1. Leer `m.demanda` no da un `Flotante`, da un `Caduco[Flotante]`. Para sacar el número hay que decir contra qué fecha y atender los dos casos; el compilador rechaza cualquier otra lectura:

        segun m.demanda al HOY
            vigente(d) -> d * (m.entrega + m.seguridad)
            vencido(d, dias) -> 0          # dias: cuánto lleva vencido

2. Una función puede declarar que solo acepta datos vigentes, y el compilador lo exige en cada llamada sin esperar al tiempo de ejecución:

        fn reorden(m: Material vigente al HOY) -> Flotante

    Dentro, `m.demanda` ya es `Flotante`. Fuera, solo se le puede pasar un material que venga de la rama `vigente` de un `segun`.

3. Para la cobertura, que usa el dato vencido a propósito, una lectura explícita y fácil de buscar:

        d = m.demanda aunque vencido

4. **El campo de la fecha no se copia con `con`**: `m con { calculada: HOY }` se rechaza («`calculada` fecha a `demanda`; para renovar el dato, construye el material otra vez con su demanda nueva»). Así no se puede lavar una fecha sin volver a escribir también la demanda.

5. Una propiedad nueva que el verificador escribe solo: para cada función que devuelve algo calculado con un dato que caduca por la rama `vencido`, comprueba que el resultado no cambia al cambiar el dato vencido. Es la propiedad de independencia que escribí a mano, pero para todas las funciones, también las que alguien agregue después.

Con eso, e4 y e9 no compilarían: `pedido_sugerido` no podría multiplicar un `Caduco[Flotante]`, y `pedido_urgente` no podría cambiar `calculada` con `con`.
