# Notas: herramienta de carga contra capacidad en Xyn (guía 9.44)

Archivo: `capacidad/herramienta.xyn`. Resultado final: compila (66 funciones), 41 de 41 propiedades pasan.

Corridas del verificador sobre la herramienta: 4. Además 2 corridas sobre copias en /tmp para comprobar que el compilador sí exige los permisos del anfitrión, y 10 corridas de mutantes (copias con un error metido a propósito) para ver si las propiedades los atrapan. Total: 16.

## 1. Donde la guía no alcanzó

1. **Efectos de la función de inicio.** La guía dice que llega a `regresa` «la que llama a la función de inicio o arma el modelo con un día escrito (`Mundo { hoy: PRIMER_DIA, ... }`)». Declaré `mundo_inicial` con `efectos: regresa` y el compilador respondió XE01: «mundo_inicial tiene efectos (regresa); en la frontera, solo el anfitrión los tiene». Lo resolví declarando `efectos: ninguno` en `mundo_inicial`. El compilador igual sabe que la rama `Reiniciar` llega a `regresa` (lo comprobé quitando `Reiniciar` de `regresa:` en una copia: XE02). La guía debería decir que la función de inicio es la excepción.
2. **Varios efectos en una función.** Todos los ejemplos traen un solo efecto. `actualizar` necesita `cuenta`, `recalcula` y `regresa`. Busqué en «Funciones» y «Contar y regresar el día» y no hay forma escrita. Probé `efectos: cuenta, recalcula, regresa` y compiló.
3. **Tipo del color de las figuras.** La guía usa `ROJO`, `VERDE`, `GRIS` sin decir qué son. Usé constantes `Texto` con código hexadecimal y compiló.
4. **Frontera de la vigencia.** La guía no dice si un dato calculado el día c sigue vigente el día c + N (con `vale N dias`). Escribí la regla a mano en una función de prueba (`hoy - calculado <= vigencia`) y una propiedad que la compara con `al`. Pasó; con `<` en vez de `<=` falló con el recorrido `[AvanzarDia, AvanzarDia, AvanzarDia]` (día 4, edad exacta 7). Conclusión: el día c + N todavía es vigente. Lo averigüé con una propiedad, no con la guía.
5. **Precedencia de `como`.** La tabla «Qué se evalúa primero» no incluye `como`. Escribí `((piezas * estandar) como h) / ef` con paréntesis para no adivinar.
6. **Abrir un dato con un día que viene calculado.** Quería saber si el pronóstico seguirá vigente el día de cada columna (`al (m.hoy + k)` con k variable). La guía solo permite sumar un número o una constante no negativos. Decidí abrir todo con `al m.hoy` (ver decisiones), así que no lo probé.
7. **¿Avanzar día necesita un efecto?** El ejemplo del anfitrión pone `AvanzarDia` bajo `cuenta`, pero «El reloj» no dice que mover el reloj sea un efecto. Dejé `avanzar` con `efectos: ninguno` y sin permiso en el anfitrión; compiló.
8. **Fechas iniciales desde otra lista.** Armé las operaciones iniciales recorriendo la tabla de estudios a la par de una lista de fechas (`estudiado: f`). XV02: «Una fecha nueva sin un dato nuevo». La guía dice que «un día escrito en los datos iniciales no es fecha nueva», pero no que tenga que estar escrito dentro del registro. Lo resolví escribiendo cada `Operacion` con su número y su día literales.
9. **`si` de bloque dentro de un recorrido.** En una función de prueba escribí un `si`/`sino` de varias líneas dentro de `todas([... para a, b en ...])`. XS01: «se esperaba ']' y llegó 'a'». La guía dice que dentro de paréntesis la sangría no cuenta, pero no dice que ahí solo cabe el `si ... entonces ... sino` de una línea. Lo resolví con funciones auxiliares (`o_es_op`, `o_renovada_bien`) y la forma de una línea.
10. **Marca de origen en el resultado sin marcar.** La guía dice que un campo sin marca es medido, pero no qué pasa con el resultado de una función sin marca. `horas_de(...) -> Flotante h` recibe un tiempo estándar vencido y compila: el resultado sin marca no pone tope y hereda el origen. Por eso `carga_producto` sí declara `-> Flotante h vencido`.

## 2. Errores del compilador que costó entender

- **XE01** (línea del `anfitrion`): ««mundo_inicial» tiene efectos (regresa); en la frontera, solo el anfitrión los tiene». El mensaje era claro, pero contradice la guía (punto 1). Lo que de verdad estaba mal: la función de inicio no puede declarar efectos.
- **XV02** (línea de `operaciones_iniciales`): «Una fecha nueva sin un dato nuevo». `xync explicar XV02` solo repite la regla general. Lo que estaba mal: la fecha venía de una lista y no escrita en el registro, así que el compilador la tomó como fecha nueva y el `estandar` copiado de otro registro no contó como dato nuevo.
- **XS01**: «se esperaba ']' y llegó 'a'». El más confuso: no dice que el problema es el `si` de bloque dentro de corchetes. Señala la primera palabra de la condición.
- Útil (visto en un mutante): **XV01** «pron_valor promete datos hasta supuesto, y su resultado es vencido (sale de el caso Vencido de segun ... .piezas al, línea 270)». Al meter a propósito el error de usar el pronóstico vencido en la carga, el compilador lo atrapó antes que cualquier propiedad, y dijo la línea exacta del origen.
- Útil: **XE02** «el evento «Reiniciar» llega a «regresa» ... escribe «regresa: Reiniciar» en el anfitrión si de verdad le toca, o quita la llamada de esa rama».

## 3. Errores reales de cálculo que encontraron las propiedades

En la primera corrida completa pasaron las 41 propiedades: no apareció ningún error real en la herramienta. Para comprobar que no eran propiedades débiles, corrí 10 mutantes, cada uno con un error plausible:

| Mutante | Lo atrapó |
|---|---|
| `unidad h = 100 min` | la propiedad fija de la conversión y otras 6 |
| quitar la división entre la eficiencia | 6 propiedades (carga, utilización, indicador...) |
| verde con `<` en vez de `<=` | solo la propiedad fija de fronteras (la de `u` al azar entre 0 y 3 no cayó en 0.85) |
| regla de vigencia con `<` | carga, utilización, vigencia e indicador, con `[AvanzarDia ×3]` |
| vigencia de estudios con `<` | 4 propiedades de RE-ESTUDIAR e indicador |
| Deshacer sin regresar el día | «Deshacer vuelve al estado anterior, con su día» con `e = AvanzarDia` |
| Registrar estudio renueva todas las operaciones del producto | 2 propiedades de Registrar estudio |
| Avanzar día sin guardar foto | «cada cambio de datos guarda una foto» |
| el día de hoy pintado gris como pasado | «cada casilla se pinta con el color de su utilización» |
| el pronóstico vencido entra a la carga | no compila (XV01), antes de las propiedades |

Lección: la propiedad al azar del color no basta para las fronteras; hizo falta el caso fijo con 0.85 y 1.

## 4. Decisiones de diseño

- **Tiempo estándar: `medido`**, con `vale VIG_ESTUDIO dias desde estudiado`. Viene de un estudio de tiempos (se midió). Registrar estudio lo renueva con `como medido` y `estudiado: m.hoy`; por eso solo esa rama está en `cuenta`.
- **Horas disponibles: `reportado`** (las dice el supervisor). No vencen.
- **Eficiencia: `supuesto`** (estimada con el historial). No vence.
- **Órdenes firmes: `medido`**. Están confirmadas en el sistema: son un registro contado, no una estimación ni algo que alguien dijo de palabra. Se podría defender `reportado`; no cambia el resultado porque la carga ya es supuesta por la eficiencia.
- **Pronóstico: `supuesto`** con `vale VIG_PRON dias desde calculado`. La tabla `tabla_pron` devuelve `Flotante pz supuesto` aunque sean números escritos. Recalcular arma registros nuevos con `calculado: g.hoy`; está en `recalcula`.
- **Carga y utilización: `vencido`** en su tipo. La carga usa el tiempo estándar aunque esté vencido (la especificación lo pide, a la vista con `aunque vencido`), así que la marca estática es la menos firme. Lo que dice si un número concreto es firme, pronóstico o vencido se muestra en el detalle.
- **Vigencia del pronóstico con `al m.hoy`**: un día se planea solo con firmes cuando la entrada de pronóstico de ese día ya venció hoy. Con los datos iniciales (calculado el día -3, vale 7) el pronóstico vale los días 1 a 4 y vence el día 5, así que al avanzar se ve la regla «a media semana».
- **Estudios iniciales**: BR-10 en Torneado del día -185 (ya vencido el día 1) y BS-22 en Pintura del día -176 (vence el día 5).
- **El reloj** va del día 1 al 10; Avanzar día no pasa del 10 (el botón se ve apagado, pero su zona sigue en pantalla). Los días anteriores a hoy se pintan gris y dicen «pasado».
- **Deshacer**: cada evento que cambia datos (Avanzar, Recalcular, Registrar con una operación válida) guarda una `Foto` con su reloj; Deshacer regresa con `como regreso`. Elegir casilla u operación no guarda foto.
- **Registrar estudio** sin operación válida elegida no hace nada ni guarda foto.
- **Pruebas**: cada cálculo se compara contra una versión escrita a mano (`o_carga` divide entre `60 min/h` en lugar de usar `como h`; `o_color` usa los códigos y las fronteras escritos otra vez).
