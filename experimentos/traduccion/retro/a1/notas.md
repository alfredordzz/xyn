# Notas de la retrotraducción a1 (Go a Xyn)

Resultado: `retro.xyn` compila (13 funciones) y pasan 6 de 6 propiedades. La salida de la revisión base coincide con la del programa en Go (orden, estados, 4 vencidas, valor total 23000).

## Protecciones del programa y cómo las llevé a Xyn

1. **La demanda vence a los 30 días.** En Go, `Demanda` tiene el valor en un campo privado y solo se abre con `Abrir(hoy)`, que obliga a mirar `Vigente`, o con `AunqueVencido()`. En Xyn esto es nativo: `demanda: Flotante supuesto vale 30 dias desde calculada`. Las aperturas son `segun m.demanda al HOY` con los dos casos (`estado_de`, `cantidad_a_pedir`, `vencida`) y la lectura a la vista es `m.demanda aunque vencido` (solo en `cobertura`). La regla de Go `edad <= 30` es vigente coincide con la de Xyn («vence cuando pasa de 30»). Ventaja sobre Go: en Go, dentro del paquete, cualquiera podía leer `dm.valor` directamente; en Xyn el compilador lo impide.
2. **Tipos con nombre para el origen (`Supuesto`, `Vencido`).** Go usa tipos distintos para que no se mezclen sin conversión. En Xyn los llevé a marcas de origen: la demanda es `supuesto`, los parámetros `d: Flotante supuesto` de `reorden_con`, `estado_con` y `cantidad_con` ponen el tope (no aceptan un dato vencido), y la cobertura es `Flotante vencido` en su función y en el campo de `Fila`. Es más fuerte que en Go: allí `float64(d)` borraba el origen con una conversión, y `Vencido(posicion(m) / float64(d))` podía rotular cualquier cosa; en Xyn el origen se propaga por las cuentas solo.
3. **`Fila.Cobertura` de tipo `Vencido`.** El encargo pedía `cobertura (Flotante)`; lo dejé `Flotante vencido`, porque la guía dice que un campo sin marca no acepta un número vencido y la cobertura sale de la demanda aunque esté vencida. El tipo sigue siendo `Flotante`.
4. **Cantidad y valor.** En Go eran `float64` sin marca. Los marqué `supuesto`, como recomienda la guía para resultados que alguien usa para decidir.
5. **Tipos de números.** Go usa `float64`; en Xyn usé `# numeros: flotante`, y las comparaciones de cálculos en las propiedades usan `casi_igual`, como pide la guía.
6. **Orden estable por cobertura y clave.** `sort.SliceStable` lo llevé al recorrido ordenado `por cobertura(m), m.clave`, que también conserva el orden con claves iguales.
7. **Copia antes de ordenar** (`append([]Material(nil), ms...)`): en Xyn no hace falta, no hay variables que cambien.
8. **`redondearALote` con lote <= 0** (usa `techo`): se conserva igual. No le puse `requiere`, porque el original tampoco rechaza ese caso.

## Propiedades

1. Caso fijo: la revisión base coincide con la salida de Go (claves en orden, estados, valor total, 4 vencidas).
2. Un material con la demanda vencida no pide nada, queda en «Revisar dato» y está marcado como vencida (comparado contra `HOY - calculada > 30`, cálculo propio).
3. La revisión conserva todos los materiales y queda ordenada por cobertura y luego por clave.
4. En «Pedir ya», la cantidad es múltiplo del lote y deja la posición por encima del punto de reorden (calculado a mano).
5. El valor es cantidad por precio.
6. La cobertura es 999 sin demanda y posición entre demanda con ella.

## Dónde me estorbó la guía

- La guía presenta `es` como forma de preguntar por un caso «donde iría una comparación», y sugiere que `m.demanda al HOY es Vencido` funcionaría; no compila («se esperaba NL y llegó al»): `al` solo vale como sujeto de un `segun`. Tuve que escribir un `segun` de dos ramas para algo que es un Bool.
- La tarea pide `cobertura (Flotante)`, y la guía obliga a `Flotante vencido`. No es contradictorio (el tipo es Flotante), pero hay que leer la sección de orígenes con cuidado para verlo.
- La vigencia se escribe como `vale 30 dias` con un literal: no pude usar una constante `VIGENCIA` como en Go, así que el 30 queda repetido en la declaración y en las propiedades.
- El recorrido con `por` está marcado «en prueba; se quitará si las herramientas no la usan». Lo usé porque es la única forma breve de ordenar; si se quita, habría que escribir un ordenamiento recursivo.
- La guía dice que hay que marcar los campos que vienen de fuera, pero el programa no distingue inventario (contado) de tránsito (reportado). No inventé esa distinción: quedaron sin marca, es decir `medido`.
- La revisión de propiedades tardó «0.0 s», lo que no cuadra con «alrededor de un minuto» de la guía; no sé si de verdad se probaron 1000 casos por propiedad.
