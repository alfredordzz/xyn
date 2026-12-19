# Pronóstico de demanda de refacciones

Todos los datos son inventados: productos, claves y cantidades. No uses nombres de empresas reales.

## Qué es
Una herramienta con interfaz para el planeador de demanda de un almacén de refacciones. Muestra en una gráfica de líneas la demanda mensual de una refacción durante tres años, el pronóstico de un método elegido y el error de ese método en los últimos seis meses, y pronostica los seis meses siguientes. El planeador elige la refacción, el método y sus parámetros, o pide el mejor método.

## Los datos
36 meses, de enero de 2024 (mes 1) a diciembre de 2026 (mes 36), en piezas por mes:

- FX-10, «Filtro de aceite FX-10»: 445, 485, 435, 503, 518, 490, 414, 388, 394, 344, 388, 376, 468, 471, 544, 596, 591, 561, 441, 475, 417, 388, 448, 496, 583, 549, 629, 493, 586, 573, 520, 538, 474, 508, 523, 490
- BD-22, «Banda de transmisión BD-22»: 158, 162, 162, 154, 152, 163, 142, 141, 153, 150, 141, 128, 121, 150, 149, 162, 159, 138, 136, 133, 130, 133, 143, 134, 135, 131, 127, 127, 125, 130, 136, 108, 103, 116, 142, 100
- SL-05, «Sello de flecha SL-05»: 82, 104, 116, 119, 123, 103, 82, 82, 64, 68, 71, 85, 95, 109, 121, 135, 116, 120, 104, 97, 67, 74, 83, 85, 119, 119, 132, 156, 148, 135, 116, 92, 73, 90, 102, 100

## Los métodos
Cada método da un pronóstico a un paso: el pronóstico del mes t usa solo la demanda real hasta el mes t − 1. D(t) es la demanda real del mes t.

1. **Promedio móvil de n meses**, n entero de 2 a 12. F(t) = promedio de D(t−n) … D(t−1). Existe para t > n.
2. **Suavizamiento exponencial simple**, con α de 0.1 a 0.9 en pasos de 0.1. F(2) = D(1); F(t+1) = α·D(t) + (1 − α)·F(t).
3. **Holt (nivel y tendencia)**, con α y β de 0.1 a 0.9 en pasos de 0.1. Nivel y tendencia iniciales: L(1) = D(1), T(1) = D(2) − D(1). Para t ≥ 2: L(t) = α·D(t) + (1 − α)·(L(t−1) + T(t−1)); T(t) = β·(L(t) − L(t−1)) + (1 − β)·T(t−1). El pronóstico a un paso es F(t+1) = L(t) + T(t), para t ≥ 1.
4. **Estacional ingenuo**: F(t) = D(t − 12). Existe para t > 12.

Valores iniciales de los parámetros: n = 3, α = 0.3, β = 0.1. Al cambiar de refacción, el método y los parámetros se conservan.

## El error
Se mide en los meses de prueba, 31 a 36, con los pronósticos a un paso de esos meses:
- MAPE = promedio de |D(t) − F(t)| / D(t), en porcentaje.
- MAE = promedio de |D(t) − F(t)|, en piezas.
- Sesgo = promedio de F(t) − D(t), en piezas (positivo: el método pronostica de más).

## El pronóstico de los meses 37 a 42 (enero a junio de 2027)
Con toda la historia, h = 1 … 6:
- Promedio móvil: el promedio de los últimos n meses, igual para los seis.
- Suavizamiento simple: F(37), igual para los seis.
- Holt: L(36) + h·T(36).
- Estacional ingenuo: D(36 + h − 12).
La herramienta muestra también la suma de los seis meses, que es lo que el planeador pide.

## El mejor método
El botón «Mejor método» prueba todas las combinaciones (n de 2 a 12; α de 0.1 a 0.9; α y β de 0.1 a 0.9 cada una; y el estacional ingenuo) y elige la de menor MAPE en los meses de prueba. Si hay empate, gana la que aparece primero en este orden: promedio móvil por n creciente, suavizamiento simple por α creciente, Holt por α creciente y luego β creciente, estacional. Deja elegido ese método con esos parámetros.

## Lo que el usuario puede hacer
- Elegir una de las tres refacciones.
- Elegir uno de los cuatro métodos.
- Subir o bajar n (de 1 en 1), α y β (de 0.1 en 0.1), sin salir de sus rangos. Los botones de un parámetro que el método elegido no usa no se dibujan.
- Pedir el mejor método.
- Mostrar u ocultar el ajuste histórico (los pronósticos a un paso de los meses 2 a 36).

## Lo que muestra
- Encabezado: refacción, método con sus parámetros (por ejemplo «Holt α 0.3 β 0.1»), MAPE con un decimal y %, MAE con un decimal, sesgo con un decimal y signo, y el total pronosticado de los meses 37 a 42 redondeado a piezas enteras.
- La gráfica, de 42 meses:
  - Eje horizontal con los meses; marca y rótulo de enero de cada año («ene 2024», «ene 2025», «ene 2026», «ene 2027»).
  - Eje vertical de 0 al menor múltiplo de 50 que sea mayor o igual a 1.1 veces el mayor valor que se dibuja (demanda, ajuste mostrado o pronóstico); cinco líneas guía con su rótulo, igualmente espaciadas entre 0 y ese tope.
  - La demanda real como línea con un punto por mes; el ajuste como otra línea, si se muestra; el pronóstico de 37 a 42 como una tercera línea que empieza en el punto del mes 36; una franja sombreada sobre los meses de prueba y otra sobre los meses pronosticados.
  - Una leyenda con los tres colores.
- Una tabla con los meses 31 a 42: mes, demanda real (vacía en 37 a 42), pronóstico redondeado a enteros y error absoluto (vacío en 37 a 42).
- Un aviso cuando un botón no hace nada porque el parámetro ya está en su límite.
