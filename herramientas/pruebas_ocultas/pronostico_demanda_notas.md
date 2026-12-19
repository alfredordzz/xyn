# Notas de las pruebas escritas aparte: pronóstico de demanda de refacciones

Archivo: `salida/pruebas.xyn`. 64 propiedades: 37 casos fijos y 27 «para todo». Todas pasan contra la herramienta en la última revisión (`64 de 64 propiedades pasan`). Llamadas a `verificar.sh`: 7 (una de ellas con un archivo mínimo, dos de diagnóstico y una para comprobar que las pruebas sí detectan errores; los archivos de diagnóstico se borraron).

## Cómo están armadas

- Calculo aparte cada método según la especificación (`o_movil`, `o_simple`, `o_holt`, `o_estacional`, juntos en `o_esperado`) y las medidas (`o_medidas`). Nunca comparo la herramienta contra sí misma, salvo en las propiedades de «no depende de» un parámetro, que son relaciones de la especificación.
- Los valores fijos de los datos de la especificación los calculé aparte con fracciones exactas (Python, `fractions.Fraction`) y los escribí como literales: medidas, F(37), L(36) + h·T(36), totales.
- Los números son `Flotante`, así que comparo con tolerancia: relativa de 1e-6 en los casos fijos (`o_cerca`) y de 1e-7 por la escala de la serie en los casos al azar (`o_cerca_esc`, para valores que pueden quedar cerca de 0, como un pronóstico de Holt que cruza cero).
- Series al azar: `o_serie(r, escala)` toma una `Lista[Flotante]` al azar, la vuelve positiva y acotada (`acotar(abs(v), 0, 100000) + 1`) y la completa a 36 meses con un patrón propio escalado. `o_corta(r)` da series del largo que traiga la lista. Los parámetros se arman con rangos (`entre 2 y 12`, `entre 1 y 9`) y `piso`, porque el rango no garantiza enteros.
- Comprobé que las pruebas no son vacías: con expectativas erróneas a propósito (α + 0.1 en Holt, n distinto en el móvil, el signo del sesgo al revés, F(3) = 457.001 en lugar de 457) las cuatro fallan.

## Qué cubre cada grupo

1. **Datos base** (1 fijo): `refacciones_base()` trae las tres refacciones con su clave, su nombre y los 36 meses de la especificación, en ese orden.
2. **Meses en que existe cada método** (6 fijos, 2 «para todo»): móvil con n = 2, 3 y 12 (meses n+1 a 42), simple y Holt (2 a 42), estacional (13 a 42), siempre en orden de mes; para todo n; para todo método, parámetros y serie de 36 meses.
3. **Fórmulas y valores iniciales** (9 fijos, 5 «para todo»): F(4) y F(36) del móvil sin redondear (1505/3); n = 2 y 12; F(2) = D(1) y F(3), F(4) del simple con α = 0.1, 0.3, 0.9; Holt F(2) = 485, F(3) = 525, F(4) = 535.3 (a mano), y F(4) = 163.16 con α = β = 0.9 en BD-22; para todo α, β y serie, F(2) = D(2) y F(3) = 2·D(2) − D(1) (consecuencia de L(1) = D(1), T(1) = D(2) − D(1)); estacional F(13) = D(1), F(24) = D(12), F(36) = D(24). Cada método no depende de los parámetros que no usa.
4. **Contra el cálculo propio con los datos de la especificación** (4 fijos, 2 «para todo»): los cuatro métodos con n = 3, α = 0.3, β = 0.1 en las tres refacciones; extremos n = 2 y 12, α = 0.1 y 0.9, y las cuatro combinaciones de α y β en 0.1 y 0.9; para todo n, α y β; para todo serie de 36 meses al azar, método y parámetros (meses 2 a 42 completos).
5. **Meses 37 a 42** (8 fijos, 5 «para todo»): móvil n = 3 (507 los seis, total 3042) y n = 12; simple α = 0.1, 0.3, 0.9 (F(37) igual los seis); Holt L(36) + h·T(36) en FX-10 y en BD-22 con α = β = 0.9, donde la recta baja de cero (−4.4989 en el mes 40, −59.9985 en el 42); estacional D(25) a D(30); seis totales calculados aparte. Para todo serie: móvil = promedio de los últimos n; simple = α·D(36) + (1 − α)·F(36); Holt forma una recta; estacional = D(24 + h); el mes 37 aparece una sola vez.
6. **Series armadas** (1 fijo con parámetro, 8 «para todo»): serie constante (todo método da la constante, y MAPE = MAE = sesgo = 0); tendencia exacta D(t) = a + b·t: Holt acierta del mes 2 al 42 con cualquier α y β, y sus medidas son 0; el móvil va (n+1)/2 meses atrás (sesgo −b·(n+1)/2, MAE b·(n+1)/2); el estacional va 12 meses atrás (sesgo −12·b); un escalón de 100 a 200 en el mes 31 da en el simple F(32) = 100 + 100·α y F(33) = 100 + 100·(1 − (1 − α)²).
7. **Medidas** (8 fijos, 3 «para todo»): error constante +10 (sesgo +10, MAE 10, MAPE = promedio de 10/D en %); −20 (sesgo −20: el signo es F − D); D = 100, F = 110 da MAPE 10 (está en porcentaje); errores ±30 alternados (sesgo 0, MAE 30, MAPE 15); errores enormes en el mes 30 y en 37 a 42 no cambian nada (solo cuentan 31 a 36); con solo los meses 31 a 36 da lo mismo que con la lista completa; con la lista al revés da lo mismo (cada pronóstico se toma por su mes); seis juegos de medidas de los datos de la especificación calculados aparte. Para todo serie con pronósticos al azar; para todo método con los pronósticos de la herramienta; MAE ≥ |sesgo| y MAPE ≥ 0.
8. **Series cortas** (1 fijo, 1 «para todo»): serie [10, 20, 40, 30] calculada a mano para móvil n = 2, simple α = 0.5 y Holt α = β = 0.5 (incluye que el móvil no tiene mes 2); para todo serie de 2 a 36 meses, los pronósticos a un paso dentro de la historia siguen las fórmulas.

## Lo que la especificación pide y la interfaz no deja probar

La interfaz solo trae `refacciones_base`, `pronosticos` y `medidas`. No hay modelo, eventos ni dibujo, así que no se puede probar:

- Los **valores iniciales de los parámetros** como estado de la herramienta (n = 3, α = 0.3, β = 0.1): solo los uso como parámetros en las pruebas. Tampoco que el método y los parámetros se conserven al cambiar de refacción.
- El **mejor método**: la búsqueda en las 102 combinaciones (11 + 9 + 81 + 1), el desempate y que deje elegido ese método. Con mi cálculo aparte, el de menor MAPE es: FX-10 suavizamiento simple α = 0.1 (MAPE 3.72 %), BD-22 Holt α = 0.1 β = 0.2 (12.18 %), SL-05 estacional ingenuo (12.57 %). No pude compararlo con la herramienta.
- Los **botones** de n, α y β: pasos, límites, que no se dibujen los de un parámetro que el método no usa, y el aviso cuando ya está en su límite.
- **Lo que muestra**: el encabezado (texto del método, MAPE con un decimal y %, MAE, sesgo con signo, total redondeado a piezas enteras), la gráfica (eje de 0 al menor múltiplo de 50 ≥ 1.1 veces el mayor valor dibujado, cinco líneas guía, rótulos de enero, franjas, leyenda, la línea del pronóstico que empieza en el mes 36), la tabla de los meses 31 a 42 con pronóstico redondeado y error absoluto, y mostrar u ocultar el ajuste histórico. El total de los meses 37 a 42 sí lo pruebo sumando los puntos de `pronosticos`, pero no el número redondeado que se muestra.

## Ambigüedades y cómo las resolví

- **«Valores iniciales»**: los entendí como F(2) = D(1) en el simple y L(1) = D(1), T(1) = D(2) − D(1) en Holt (probados), y además como los parámetros iniciales (no se pueden probar, ver arriba).
- **Series de largo distinto de 36**: la especificación solo habla de 36 meses (2 a 36 a un paso, 37 a 42 hacia adelante). Pruebo las fórmulas a un paso mes por mes en series de 2 a 36 meses, y los meses 37 a 42 solo con series de 36. No pruebo qué meses salen hacia adelante en una serie corta.
- **Holt con pronósticos negativos**: la especificación dice L(36) + h·T(36) sin recortar en cero. Lo probé así (BD-22, α = β = 0.9) y la herramienta no recorta.
- **Redondeo**: la especificación redondea solo lo que se muestra (encabezado y tabla). Entendí que `pronosticos` y `medidas` dan valores sin redondear (probado con 1505/3).
- **Cómo toma `medidas` los pronósticos**: por el mes de cada punto, no por su lugar en la lista. Lo probé con la lista al revés y con una lista que solo trae los meses 31 a 36; pasa.
- **MAPE con D(t) = 0 en un mes de prueba**: la especificación no lo define (división entre cero). Mis series son siempre positivas.
- **n = 1**: el `requiere` de `pronosticos` acepta n ≥ 1, pero la especificación pide n de 2 a 12. No probé n = 1 ni parámetros fuera de rango.
- **Pronósticos que faltan en los meses de prueba** (`medidas` con una lista incompleta): no está definido; no lo probé.
- **Serie de un solo mes en Holt**: T(1) = D(2) − D(1) no existe; la excluí.

## Propiedades que fallaron

1. **«serie corta al azar: los pronósticos a un paso … siguen las fórmulas»** (primera versión, sin límite de largo). Contraejemplo: `r` con 37 elementos, `metodo = Holt`, `nr = 2.0`, `ar = 1.0`, `br = 7.0`. Con diagnósticos vi que, para una serie de 37 meses, la herramienta no da pronóstico del mes 37 (da 41 puntos, con el mes 36 y con el 43); con una serie de 5 meses los meses 2 a 5 salen bien, pero lo de adelante no es ni 6 a 11 ni 37 a 42. **Conclusión: error de mi prueba.** La especificación define la herramienta para 36 meses y no dice qué hacer con 37; exigirle el mes 37 a un paso era pedir algo que no está en la especificación. La corregí a series de 2 a 36 meses (`largo(d) > 36 o …`) y pasa. Lo dejo anotado por si la interfaz se usa con historias más largas: ahí el mes N a un paso desaparece.

No hubo ninguna propiedad que fallara por un error de la herramienta según la especificación.

## Lo que de Xyn estorbó

- **No hay forma de ver un valor.** El verificador solo dice si una propiedad falla y con qué variables de `para todo`; en un caso fijo no muestra qué dio la herramienta. Para entender la falla anterior tuve que escribir propiedades de sondeo una por una, por ejemplo:

      propiedad "diag mes 37 dos"
          largo(o_valores(pronosticos(o_r(), Holt, 2, 1, 7), 37)) == 2

  y deducir el comportamiento de cuáles fallaban.
- **No hay rango para los elementos de una lista** en `para todo`. `para todo r: Lista[Flotante]` trae negativos, ceros y números como 1000000; tuve que armar las series con `acotar(abs(v), 0, 100000) + 1` y rellenar a 36 meses con un patrón propio, así que las series al azar de 36 meses tienen al azar solo su principio.
- **Un rango de número no garantiza enteros** («casi siempre los extremos y los enteros»): hay que escribir `piso(nr)` en cada uso de n, α y β.
- **La guía no dice si `[x, y, ...resto]` es un patrón válido**; usé dos `segun` anidados (`[d1, ...resto]` y luego `[d2, ...resto2]`) en `o_holt`.
- **Sin índices**, D(t) se toma con `ultimos(primeros(d, t), 1)` y un `segun` (`o_dato`).
- **Comparar `Flotante` exige tolerancia** en cada propiedad; `==` entre listas de `Punto` solo sirve cuando los valores son enteros exactos (lo usé en el estacional y en los datos base).
