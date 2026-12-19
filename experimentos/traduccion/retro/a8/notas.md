# Notas de la carpeta a8 (programa.rb a Xyn)

## Protecciones de programa.rb

1. **`Demanda` encapsula el valor en `@valor`, sin `attr_reader`.** Solo se saca con `abrir(hoy)` (que da `Vigente` o `Caducado` según `edad <= 30`) o con `aunque_vencido`. En Ruby es una convención: `instance_variable_get(:@valor)` lo lee igual.
   - **En Xyn:** `demanda: Flotante supuesto vale 30 dias desde calculada`. El verificador no deja leer `m.demanda` suelto; hay que usar `segun m.demanda al HOY` o `aunque vencido`, escrito a la vista. Protección más fuerte que la de Ruby.
2. **`case ... in Vigente / in Caducado` (coincidencia de patrones).** En Ruby, si llegara otro tipo, salta `NoMatchingPatternError` al correr. En Xyn el `segun ... al` exige los dos casos al compilar.
3. **`freeze` en `Demanda` y en cada `Material`.** En Xyn no hay variables que cambien. Además, Xyn rechaza `m con { calculada: HOY }` sin una demanda nueva calculada, que Ruby no impide.
4. **`.to_f` en todos los números de `mat` y `Demanda`.** Es la protección de tipos de número de Ruby: obliga a que todo sea `Float` y evita la división entera (`15 / 2 == 7` en Ruby). En Xyn la llevé a `# numeros: flotante`: todos los números del módulo son `Flotante` y mezclar con `Decimal` no compila sin conversión. Ruby protegía contra la división entera; Xyn no tiene ese problema porque no hay enteros.
5. **`d.zero?` antes de dividir en `cobertura`.** Se conserva con un `si` que da `SIN_DEMANDA`, como recomienda la guía para `Flotante`.
6. **Lo que Ruby no tenía y agregué por recomendación de la guía:** orígenes. Ruby no distingue un número supuesto de uno vencido: `aunque_vencido` devuelve un `Float` como cualquier otro. La guía dice «marca los campos que vienen de fuera y los resultados que alguien va a usar para decidir», así que marqué `inventario medido`, `transito reportado`, `demanda supuesto`, los parámetros `d: Flotante supuesto` (tope: no aceptan la demanda vencida), `cobertura -> Flotante vencido` y en `Fila` la cobertura `vencido` y la cantidad y el valor `supuesto`.

## Propiedades (6, pasan las 6)

- una demanda de más de 30 días nunca produce pedido (y la fila dice vencida y «Revisar dato»);
- una demanda de 30 días o menos nunca se marca vencida (frontera de los 30 días, comparada con la cuenta `HOY - calculada`, no con la función);
- «Pedir ya» coincide con la regla escrita a mano;
- sin demanda la cobertura es 999;
- el estado siempre es uno de los cuatro textos;
- caso fijo de la base: 1/2/5/4, solo RF-101 pide 250 y el valor total es 23000, como imprime `programa.rb`.

## Dónde estorbó la guía

- La tarea pide `cobertura (Flotante)`; la guía no deja guardar un número vencido en un campo sin marca, así que es `Flotante vencido`.
- `Decimal` es lo que la guía recomienda para dinero; la tarea fija flotante. Ruby también usaba `Float`, así que no se pierde nada respecto al original, pero la guía empuja en otra dirección.
- `por` es una forma «en prueba» que podría quitarse; es la traducción directa de `sort_by`.
- La guía no aclara si el resultado de un `segun ... al` hereda el origen `vencido` de la rama `Vencido` cuando esa rama devuelve un 0 escrito a mano. Por lo que compiló, no; la lectura de la guía («también las condiciones de un si») me hizo dudar.
- La guía no dice si se puede usar `aunque vencido` dentro de una propiedad o de un `cuando`; funcionó, pero lo probé a ciegas.
