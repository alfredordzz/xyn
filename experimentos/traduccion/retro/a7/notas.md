# Notas de la carpeta a7 (programa.php a Xyn)

## Protecciones de programa.php

1. **`declare(strict_types=1)` y clases `Supuesto` y `Vencido`.** Son clases finales distintas que envuelven un `float`. Con tipos estrictos, PHP rechaza al correr un `Vencido` donde la firma pide `Supuesto` (`reordenCon`, `estadoCon`, `cantidadCon`). Es una revisión en tiempo de ejecución, y solo de las llamadas que de verdad ocurren.
   - **En Xyn:** marqué el campo `demanda` como `Flotante supuesto` y los parámetros `d` de esas tres funciones como `Flotante supuesto`. La guía dice que la marca en un parámetro es tope: pasar ahí algo vencido no compila. Es la misma protección, pero antes de correr y para todos los caminos.
   - `cobertura()` devuelve `Vencido` en PHP; en Xyn devuelve `Flotante vencido` porque lee `m.demanda aunque vencido`, y el campo `Fila.cobertura` es `Flotante vencido` (PHP también tipa `Fila::$cobertura` como `Vencido`).
2. **`Demanda` con `$valor` privado y solo dos salidas, `abrir()` y `aunqueVencido()`.** En Xyn es `demanda: ... vale 30 dias desde calculada`. Leerla suelta no compila; se abre con `segun m.demanda al HOY` con `Vigente` y `Vencido`, o se lee a la vista con `aunque vencido`. El tipo de retorno `Vigente|Caducado` de PHP y el `match (true)` con `default` pasan a un `segun` que exige los dos casos; en PHP el `default` aceptaría cualquier tercer caso sin aviso.
3. **`readonly` en todas las propiedades.** En Xyn no hay variables que cambien; además la guía prohíbe `m con { calculada: HOY }` sin una demanda nueva, que es una protección que PHP no tiene (en PHP se podría construir otra `Demanda` con la fecha de hoy y el valor viejo).
4. **Tipos de número.** Todo es `float` en PHP. Usé `# numeros: flotante` como pide la tarea. No pasé a `Decimal`, aunque la guía lo recomienda para dinero.
5. **División entre cero en `cobertura`.** Se conserva el `SIN_DEMANDA = 999` con un `si`.
6. **Lo que no llevé:** PHP no marca `inventario` ni `transito`; los dejé sin marca (cuentan como `medido`). No agregué orígenes que el programa no tenía.

## Propiedades (6, pasan las 6)

- con la demanda vencida la fila no pide y dice «Revisar dato» (y al revés: «Revisar dato» solo si está vencida);
- solo se pide cuando el estado es «Pedir ya»;
- la cantidad pedida es múltiplo del lote;
- el valor es cantidad por precio;
- la revisión tiene una fila por material, con las mismas claves;
- caso fijo de la base: orden de claves, 1/2/5/4 estados y valor total 23000, como imprime `programa.php`.

## Dónde estorbó la guía

- `Vencido(..)` no se acepta en `segun ... al HOY`: el verificador pide `Vencido(d, dias)` aunque la guía presenta `Caso(..)` como válido «en un segun». Tuve que escribir `Vencido(_, _)`.
- La tarea pide `cobertura (Flotante)`, pero la guía exige marcar `vencido` un campo que guarda un dato vencido. Quedó `Flotante vencido`.
- `por` está «en prueba; se quitará si las herramientas no la usan», y es lo único que traduce `usort` sin escribir un ordenamiento a mano.
- La guía recomienda `Decimal` para dinero y la tarea fija `flotante`; `valor` queda en flotante.
- No está claro si un `segun ... al` hace que el resultado tome el origen `vencido` (la guía dice que las condiciones de un `si` sí cuentan). Compiló con `-> Flotante supuesto`, así que parece que no, pero tuve que probarlo.
- La propiedad del valor necesita `f.valor != f.valor` para tolerar NaN (por ejemplo, precio infinito por cantidad 0), un truco que la guía solo insinúa.
