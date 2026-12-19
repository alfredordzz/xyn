# Resultados de la fase 2 (ideas 3, 7, 8 y 9)

## 3. El cohete antes que su sonido: `buscar`

Forma nueva en el prototipo: `buscar "texto"` con `con a: Flotante entre 1 y 9` y una condición. `scripts/buscar.py` prueba todas las combinaciones si las variables tienen rango con límites enteros (hasta 20,000) y si no, 2,000 valores al azar.

| Pregunta al pronóstico (`cohete/pronostico_busquedas.xyn`) | Xyn | Referencia en Python |
|---|---|---|
| α del suavizamiento simple con MAPE < 5 % en FX-10 | 2 de 9; la primera α = 0.1 | α = 0.1 y 0.2 |
| n del móvil con MAPE < 10 % en las tres refacciones | ninguna de 11 | ninguna |
| Holt con MAPE < 12.5 % en BD-22 | 3 de 81; la primera α = 0.1, β = 0.2 | (0.1, 0.2), (0.1, 0.8), (0.1, 0.9) |
| Una serie de 36 meses con sesgo positivo y MAPE < 2 % | ninguna de 2,000 al azar | (no se buscó) |

Las cuatro búsquedas tardan menos de un segundo. La última muestra el límite: al azar no aparece una lista larga con una forma precisa; haría falta describir cómo se arman los candidatos.

## 7. Funes: datos que caducan (`funes/`)

Un agente escribió el punto de reorden con demandas que vencen a los 30 días, usando lo que Xyn ya tiene: un tipo con casos `Vigente(d) | Vencida(d)`, una sola puerta para pedidos con `requiere: no vencida(m)` y `asegura` en las funciones de salida. De 9 descuidos sembrados, el verificador atrapó 7 (1 al compilar, 4 por contratos, 2 por propiedades). Se escaparon 2: una función nueva que lee `m.demanda` directo, y otra que renueva la fecha con `m con { calculada: HOY }`. Su propuesta: la vigencia escrita en el campo (`demanda: Flotante vale 30 dias desde calculada`), de modo que leerlo dé un valor que hay que abrir con `segun`.

## 8. Rayuela: dos órdenes de lectura (`rayuela/`)

`barajar.py` baraja las declaraciones de 276 programas (corpus, herramientas y piloto) cinco veces cada uno: los 276 dan el mismo árbol en los cinco órdenes. Un programa de Xyn se puede leer en cualquier orden. `dos_lecturas.py` escribe datos maestros en dos órdenes, el de uso (de la pantalla hacia abajo) y el de auditoría (cada regla seguida de sus propiedades), y los dos son el mismo programa.

## 9. Hofstadter: una regla de Xyn escrita en Xyn (`hofstadter/`)

`continuacion.xyn` escribe en Xyn la regla de cuándo una línea sigue en la de abajo. En los 305 programas que se pueden leer (95,575 líneas) da lo mismo que el tokenizador de Python. Con la regla escrita en Xyn se probó el cambio que pidieron 5 de 9 agentes del piloto, que `y` y `o` continúen la línea: tal cual rompería 3 programas, donde `y` y `o` son nombres (`j.pelota.y`, `-> o`, una línea con solo `o`). La versión refinada, que solo continúa si `y` u `o` hacen de operador, no cambia ningún programa.
