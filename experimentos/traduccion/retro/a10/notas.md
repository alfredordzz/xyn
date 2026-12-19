# Notas de la carpeta a10 (programa.js a Xyn)

## Protecciones de programa.js

1. **Campo privado `#valor` en `Demanda`.** En JavaScript esta sí es una protección real del lenguaje: desde fuera de la clase no hay forma de leer `#valor`. Solo salen `abrir(hoy)` (que devuelve `{ caso: "Vigente" }` o `{ caso: "Vencido", dias }` según `edad <= 30`) y `aunqueVencido()`.
   - **En Xyn:** `demanda: Flotante supuesto vale 30 dias desde calculada`. La lectura suelta no compila; se abre con `segun m.demanda al HOY` (que exige `Vigente` y `Vencido`) o se lee con `aunque vencido`. En JS, quien llama compara `a.caso === "Vigente"` y la rama falsa acepta cualquier cosa (hasta un error de escritura en `caso`); en Xyn el `segun` revisa los dos casos.
2. **`Object.freeze` en `Demanda` y en cada material, y `"use strict"`.** En modo estricto, escribir en un objeto congelado lanza un error al correr. En Xyn no hay variables que cambien; además, `m con { calculada: HOY }` sin demanda nueva no compila, algo que JS no puede impedir (se puede crear otra `Demanda` con la fecha de hoy y el valor viejo).
3. **Lo que JS no tiene: tipos de número y orígenes.** JS no distingue un número vencido de uno supuesto: `aunqueVencido()` da un `number` como cualquier otro, y nada impide pasarlo a `cantidadCon`. Siguiendo la guía («marca los campos que vienen de fuera y los resultados que alguien va a usar para decidir»), agregué `inventario medido`, `transito reportado`, `demanda supuesto`, `d: Flotante supuesto` en las funciones de reorden (tope), `cobertura -> Flotante vencido` y en `Fila` la cobertura `vencido` y la cantidad y el valor `supuesto`. Es una protección nueva, no una traducida.
4. **Números.** JS solo tiene flotantes; coincide con `# numeros: flotante`.
5. **División entre cero.** El `d === 0 ? SIN_DEMANDA : ...` pasa a un `si`.

## Propiedades (5, pasan las 5)

- nada vencido se pide (sobre listas al azar, después de `revision`);
- «Revisar dato» aparece justo cuando la demanda pasa de 30 días (cuenta propia con `HOY - calculada`);
- la cantidad nunca es negativa con datos con sentido;
- «Bien» si la posición pasa del reorden más siete días de demanda (regla escrita a mano);
- caso fijo de la base: 1/2/5/4, valor total 23000 y las dos primeras claves RF-104 y RF-110, como imprime `programa.js`.

## Dónde estorbó la guía

- Partí un `si ... entonces ... sino` de una línea en varias líneas con sangría y no compiló («un si de una línea necesita sino»). La guía dice que una línea que termina en operador sigue abajo, pero `sino` no es operador; tuve que juntarlo en una línea muy larga o usar bloques. La guía no lo advierte.
- La tarea pide `cobertura (Flotante)`, y la guía obliga a `Flotante vencido` porque guarda un número calculado con la demanda vencida.
- `por` es una forma «en prueba» y es la traducción natural de `sort`; además la guía no dice cómo ordena `por` un NaN, y JS tampoco lo resuelve (el comparador con NaN deja el orden indefinido). Con `SIN_DEMANDA` no hay NaN en la cobertura salvo con `inventario + transito` infinito, así que no lo atendí.
- La guía recomienda `Decimal` para dinero y la tarea fija flotante.
- No queda claro en la guía si el `0` de la rama `Vencido` hereda el origen vencido; compiló como `supuesto`.
