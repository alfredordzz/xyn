# Notas del módulo de punto de reorden

## Decisiones donde la especificación no era clara

1. **Lote 0 o negativo.** La regla «redondeado hacia arriba al siguiente múltiplo del lote» no dice qué hacer si el lote es 0. Los doce materiales tienen lote positivo, así que lo puse como contrato: `cantidad_a_pedir` lleva `requiere: m.lote > 0`, y `revision` y `resumen` llevan `requiere: todas([m.lote > 0 para m en ms])`. Prefiero que el programa se detenga a que invente una cantidad.
2. **Lo que falta para el máximo es 0 o negativo.** Con demanda positiva, «Pedir ya» implica posición ≤ reorden < máximo, así que no ocurre; aun así, `cantidad_a_pedir` solo pide si `falta > 0`, y su `asegura: resultado >= 0` lo deja escrito.
3. **«Siguiente múltiplo».** Si lo que falta ya es múltiplo exacto del lote, pido exactamente eso (`techo(falta / lote) * lote`), no un lote más. Leí «siguiente» como «el múltiplo que alcanza», no como «estrictamente mayor».
4. **Cobertura sin redondear.** La especificación no pide redondeo, así que `cobertura` y la fila guardan el cociente completo (RF-110 da 9.444...). Esto importa para el orden: RF-102 (100/6) y RF-105 (2500/150) empatan exactamente en flotante y quedan por clave. Si otro programa redondea antes de ordenar, el orden podría cambiar en otros datos.
5. **Valores negativos y materiales sin sentido.** Las reglas solo se prueban sobre materiales «con sentido» (`o_sensato`: nada negativo, lote > 0). No los rechazo en las funciones de cálculo, porque la especificación no lo dice.
6. **El resumen cuenta con `Flotante`.** `Resumen.pedir/vigilar/bien` son `Flotante` por la especificación, aunque son conteos; `largo(...)` los da directamente.
7. **Estado como `Texto`.** La interfaz pide `estado_de(m) -> Texto` y `Fila.estado: Texto`. Lo natural en Xyn sería un tipo con casos (`PedirYa | Vigilar | Bien`) y un `segun` que los cubra; respeté los nombres y usé constantes de texto (`PEDIR_YA`, `VIGILAR`, `BIEN`) para no repetir literales.
8. **Función auxiliar `maximo` y `fila_de`.** No están en la lista de la especificación; las agregué como apoyo interno. `mat(...)` construye un material por posición para que la tabla de datos se lea como en la especificación.

## Lo que me estorbó de Xyn

1. **Los valores nombrados se calculan antes del descarte.** Escribí
   ```
   filas = revision(ms)
   (no todas([m.lote > 0 para m en ms]) o ...)
   ```
   y el verificador lo marcó como falla con `ms = [Material { ..., lote: 0, ... }]`: `filas = revision(ms)` rompe el contrato de `revision` antes de que el `o` lo descarte. La guía dice «descarta los demás con `o`», pero no advierte que un `nombre = ...` arriba de esa línea ya llamó la función. Lo resolví filtrando la lista primero (`ms = [m para m en todos si m.lote > 0]`) y, para un solo material, con `q = si m.lote > 0 entonces cantidad_a_pedir(m) sino 0`.
2. **Igualdad exacta con flotantes.** Mi primera propiedad, `reorden(m) == d * e + d * s`, falló con `d = 200, e = 18, s = 11.2213...`: `d * (e + s)` y `d * e + d * s` difieren en el último bit. No es un error del módulo sino de la propiedad, pero el módulo está obligado a `# numeros: flotante` y la guía misma recomienda `Decimal` para cantidades y dinero. Terminé con tolerancias (`abs(a - b) <= 0.000001 * (1 + ...)`) en varias propiedades, y en los casos fijos comparo con `redondear(..., 2)`.
3. **`y` y `o` no continúan la línea.** Las condiciones largas de las propiedades tuvieron que ir entre paréntesis para partirlas; olvidarlo en una (`no o_sensato(m) o m.demanda <= 0 o` al final de línea) habría dejado un valor suelto.
4. **Recorrer pares consecutivos.** Para comprobar el orden de `revision` sin índices usé dos listas a la par: `para a, b en filas, ultimos(filas, max(largo(filas) - 1, 0))`. Funciona, pero el `max(..., 0)` está ahí solo para no pasarle un número negativo a `ultimos` con la lista vacía; la guía no dice qué hace `ultimos` con n negativo.
5. **Comparar listas de registros con flotantes en un caso fijo.** Para la tabla esperada convertí cada fila a textos (`texto(f.cantidad)`, `texto(redondear(f.valor, 2))`), porque escribir los `Fila { ... }` completos obligaba a escribir coberturas como 9.444444444444445.

## Propiedades

17 propiedades: posición, punto de reorden, demanda 0 (cobertura 999, «Bien», sin pedido), cobertura × demanda = posición, los tres estados, las fronteras exactas del estado (en el reorden se pide; un día más, se vigila; en reorden + 7 días se vigila; uno más, «Bien»), tránsito equivalente a inventario, solo se pide en «Pedir ya», cantidad múltiplo del lote que llega al máximo sin sobrarle un lote, una fila por material, orden por cobertura y clave, valor = cantidad × precio, consistencia del resumen, y tres casos fijos con los datos base calculados aparte (5 «Pedir ya», 2 «Vigilar», 5 «Bien», valor total 120 730 pesos).

Limitación: la propiedad del resumen compara `valor_total` contra `revision`, que comparte `cantidad_a_pedir`; el cálculo independiente de la cantidad está en la propiedad de múltiplos del lote y en los casos fijos.
