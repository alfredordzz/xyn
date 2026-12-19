# Notas de la retrotraducción a3 (C a Xyn)

Resultado: `retro.xyn` compila (13 funciones) y pasan 5 de 5 propiedades. El resumen de la revisión base coincide con la salida del programa en C (pedir=1, vigilar=2, bien=5, revisar=4, valor total 23000, primero RF-104 y último RF-106).

## Protecciones del programa y cómo las llevé

1. **Structs distintos `Supuesto` y `Vencido`.** En C son dos `struct { double v; }` que el compilador no deja intercambiar, aunque cualquiera puede escribir `x.v` y sacar el `double` crudo. En Xyn los convertí en marcas de origen: la demanda es `Flotante supuesto`, los parámetros `d` de `reorden_con`, `estado_con` y `cantidad_con` son `Flotante supuesto` (tope: no aceptan un dato vencido), y `cobertura` devuelve `Flotante vencido`, igual que el campo `cobertura` de `Fila`. La marca ya no se pierde al sacar el número, así que la protección mejora.
2. **`Demanda` con `valor_` y las funciones `abrir()` / `aunque_vencido()`.** En C esto es solo una convención: el guion bajo pide no leer `valor_` directamente, pero nada lo impide, y `Apertura` deja leer `a.vigente` aunque el caso sea `CADUCADO` (el `memset` lo deja en cero). En Xyn es una regla del compilador: `demanda: Flotante supuesto vale 30 dias desde calculada`, que solo se abre con `segun m.demanda al HOY` con sus dos casos, o a la vista con `aunque vencido`. Aquí la traducción protege más que el original.
3. **`enum Caso` con `a.caso == VIGENTE ? ... : ...`.** En C no hay revisión de casos completos; en Xyn el `segun ... al` exige `Vigente` y `Vencido`.
4. **`#define` de constantes.** Pasaron a `constante`. `VIGENCIA` no tiene equivalente directo: el 30 queda escrito en `vale 30 dias`.
5. **`double` y `ceil`.** `# numeros: flotante` y `techo`. En las propiedades uso `casi_igual` para comparar cálculos.
6. **`qsort` con `por_cobertura`.** `qsort` no es estable, pero el comparador desempata por clave; lo llevé a `por cobertura(m), m.clave`, que además es estable. Un detalle: con NaN el comparador de C da respuestas incoherentes (dice «mayor» en los dos sentidos) y el orden queda indefinido; en Xyn no le puse contrato, porque el programa en C tampoco lo prevé, solo se comporta mal.
7. **Copia con `memcpy` antes de ordenar.** No hace falta en Xyn: nada cambia en sitio.
8. **`int vencida`** pasó a `Bool`; **`const char *` del estado** a `Texto`, como pide la tarea.

## Propiedades (5)

1. Caso fijo: los cuatro indicadores del resumen (pedir, vigilar, bien, revisar), el valor total y los extremos del orden.
2. Con demanda vigente, el estado coincide con un cálculo propio del punto de reorden escrito en la propiedad.
3. Con demanda vencida no hay pedido ni valor, y la fila queda en «Revisar dato» marcada como vencida.
4. La lista conserva todos los materiales y sale ordenada por cobertura, desempatando por clave.
5. Al pedir, la posición más lo pedido llega al menos al tope, en lotes enteros.

## Dónde me estorbó la guía

- El campo `cobertura` de la tarea dice `Flotante`, y la guía exige `Flotante vencido` para guardar un número calculado con `aunque vencido`. Tuve que deducir que la marca no cambia el tipo.
- La guía dice que `Caso(..)` sirve en cualquier `segun`; no lo probé aquí, por prudencia, y escribí `Vencido(_, _)` con sus dos datos.
- La vigencia del campo solo acepta un literal; no pude ligarla a una constante como `VIGENCIA` en C, y las propiedades repiten el 30.
- El recorrido con `por` está «en prueba»: si desaparece, el ordenamiento que en C era una llamada a `qsort` tendría que escribirse a mano con recursión y patrones de lista.
- Para escribir en la propiedad 2 la regla esperada usé una cadena de `si ... entonces ... sino` en una línea; la guía avisa que el `sino` se lleva el resto de la línea, y eso obliga a dejar la decisión sola en su asignación.
- El verificador informa 0.0 s, lejos del «alrededor de un minuto» que describe la guía; no puedo confirmar cuántos casos corrió.
