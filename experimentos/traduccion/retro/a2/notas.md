# Notas de la retrotraducción a2 (Rust a Xyn)

Resultado: `retro.xyn` compila (13 funciones) y pasan 5 de 5 propiedades. La revisión base coincide con la salida del programa en Rust (orden, estados, cuatro vencidas, valor total 23000).

## Protecciones encontradas y cómo quedaron

1. **Módulo privado `demanda`.** El campo `valor` de `Demanda` es privado; fuera del módulo solo se llega a él por `abrir(hoy)` (que devuelve `Vigente` o `Caducado`) o por `aunque_vencido()`. En Xyn es el campo `demanda: Flotante supuesto vale 30 dias desde calculada`: no se puede leer suelto, se abre con `segun m.demanda al HOY` y la lectura a la vista es `m.demanda aunque vencido`. La frontera `edad <= VIGENCIA` coincide con «vence cuando pasa de 30».
2. **`match` exhaustivo sobre `Apertura`.** Igual en Xyn: el `segun ... al` exige los dos casos.
3. **Newtypes `Supuesto(f64)` y `Vencido(f64)`.** En Xyn son marcas de origen. Los parámetros `d: Flotante supuesto` ponen el tope en `reorden_con`, `estado_con` y `cantidad_con`, y la cobertura es `Flotante vencido` en la función y en el campo de `Fila`. En Rust bastaba `d.0` para sacar el `f64` y perder la marca; en Xyn la marca viaja con las cuentas, así que la protección queda más fuerte. A cambio, `reorden_con` en Rust devolvía `f64` sin marca y aquí devuelve `supuesto`, porque así lo calcula Xyn.
4. **`partial_cmp(..).unwrap()` al ordenar.** En Rust esto hace que el programa se detenga si alguna cobertura es NaN. Lo convertí en `requiere` de `revision`: todas las coberturas deben ser iguales a sí mismas (un NaN no lo es). Es la única forma que encontré de decir «no NaN» con lo que la guía ofrece.
5. **Orden por cobertura y luego clave** (`then(a.clave.cmp(b.clave))`): `por cobertura(m), m.clave`.
6. **`f64`.** `# numeros: flotante`; en las propiedades uso `casi_igual` para cálculos.
7. **`&'static str` para estados.** Quedan como `Texto`. Podría haber hecho un tipo con casos para el estado, pero la tarea pide `estado (Texto)`.
8. **`let _ = ms[0].descripcion;`** en `main` solo sirve para que Rust no avise de un campo sin usar. No tiene equivalente ni hace falta.

## Propiedades (5)

1. Caso fijo con los doce materiales: orden, quién pide, quién vigila, quién se revisa, que las vencidas son las de «Revisar dato» y el valor total.
2. Demanda de más de 30 días: vencida, «Revisar dato», cantidad y valor en cero.
3. Demanda de 30 días o menos: nunca queda en «Revisar dato» ni marcada vencida (la frontera de 30 se compara con un cálculo propio).
4. Las filas salen ordenadas por cobertura y luego clave, sin perder materiales (con `cuando` para descartar listas con NaN, por el `requiere`).
5. Solo «Pedir ya» lleva cantidad, y esa cantidad son lotes completos.

## Dónde estorbó la guía

- La guía presenta `Caso(..)` como forma de no contar los datos «en un `segun`», pero en el `segun ... al` no se acepta `Vencido(..)`: hay que escribir `Vencido(_, _)`. El mensaje del verificador sí lo explica.
- Para marcar el resultado vencido no hay nada parecido a `unwrap` o a un NaN explícito: tuve que expresar «no es NaN» como `x == x`, un truco que la guía solo insinúa al decir que NaN no es igual a sí mismo.
- La vigencia se escribe con el literal `30` en el tipo; la constante `VIGENCIA` de Rust no tiene dónde ir.
- `por` está «en prueba»: si se quita, ordenar exige escribir un ordenamiento a mano.
- El encargo pide `cobertura (Flotante)`, y la guía obliga a declararla `Flotante vencido`; es el mismo tipo con marca, pero hay que deducirlo.
- La revisión de propiedades reporta 0.0 s; no tengo forma de saber, desde la guía, cuántos casos se corrieron de verdad.
