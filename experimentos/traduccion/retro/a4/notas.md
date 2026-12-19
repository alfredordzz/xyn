# Notas de la retrotraducción a4 (Java a Xyn)

Resultado: `retro.xyn` compila (13 funciones) y pasan 5 de 5 propiedades. La tabla base (claves en orden, cobertura a dos decimales, cantidades y marca de vencida) coincide renglón por renglón con lo que imprime el programa en Java.

## Protecciones encontradas y cómo las llevé

1. **`record Supuesto(double v)` y `record Vencido(double v)`.** Java usa tipos distintos para el origen del número. En Xyn son marcas: `demanda: Flotante supuesto`, parámetros `d: Flotante supuesto` en `reorden_con`, `estado_con` y `cantidad_con` (tope que rechaza un dato vencido), y `cobertura: Flotante vencido` en la función y en `Fila`. En Java, `d.v()` devolvía un `double` sin marca y la protección se acababa ahí; en Xyn la marca se propaga, así que se gana.
2. **Clase `Demanda` final con `valor` privado.** Solo se llega al valor por `abrir(hoy)` o `aunqueVencido()`. En Xyn es el campo `vale 30 dias desde calculada`: no se lee suelto, se abre con `segun m.demanda al HOY`, o a la vista con `aunque vencido`. Coincide la frontera: vigente si `HOY - calculada <= 30`.
3. **Interfaz sellada `Apertura` con `switch` exhaustivo.** En Xyn el `segun ... al` exige `Vigente` y `Vencido`. `instanceof Caducado` (en `vencida`) pasó a un `segun` de dos ramas.
4. **Inmutabilidad (`record`, `final`, `List.of`, `toList()`).** En Xyn todo es inmutable; no hay nada que traducir.
5. **`double`.** `# numeros: flotante`; las propiedades comparan cálculos con `casi_igual`.
6. **Orden con `Comparator.comparingDouble(...).thenComparing(clave)`**, estable. Pasó a `por cobertura(m), m.clave`, también estable. No pude conservar un detalle: `comparingDouble` usa `Double.compare`, que da un orden total (pone NaN al final y distingue -0.0 de 0.0). La guía no dice cómo ordena `por` un NaN, así que con datos absurdos los dos programas podrían diferir.
7. **Estado como `String`.** Queda `Texto`, como pide la tarea.

## Propiedades (5)

1. Caso fijo: la tabla base completa contra la salida de Java (orden, cobertura redondeada, cantidades y vencidas).
2. La frontera de vigencia está en 30 días exactos: se arma un material con `calculada = HOY - edad` (y una demanda nueva, como exige la guía) para edades de 0 a 60.
3. «Vigilar» es exactamente la franja de siete días de demanda por encima del punto de reorden (cálculo propio en la propiedad).
4. El valor total de la revisión es la suma de cantidad por precio de cada material.
5. La revisión no pierde ni repite materiales, y sale ordenada por cobertura y luego clave.

## Dónde estorbó la guía

- `m con { calculada: ... }` exige cambiar también la demanda, y la demanda nueva no puede salir de la vieja. Tiene sentido, pero en la propiedad de la frontera tuve que inventar una demanda (`5`) solo para mover la fecha.
- La guía pide que el campo de cobertura sea `Flotante vencido`, mientras la tarea dice `Flotante`. Lo resolví con la marca, que no cambia el tipo.
- La vigencia del tipo se escribe con el literal 30, no con la constante `VIGENCIA` que tenía Java; si cambia la vigencia hay que tocar el tipo y las propiedades.
- `por` está «en prueba»; no hay otra forma corta de ordenar.
- No hay nada como `Double.compare` ni manera de saber, por la guía, dónde pone `por` un NaN.
- El verificador informa 0.0 s, muy lejos del minuto que menciona la guía; no puedo confirmar cuántos casos se probaron.
