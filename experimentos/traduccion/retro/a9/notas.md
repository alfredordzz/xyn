# Notas de la carpeta a9 (programa.ts a Xyn)

## Protecciones de programa.ts

1. **Tipos con marca (`Supuesto = number & { __origen: "supuesto" }`, `Vencido` igual).** TypeScript no deja pasar un `Vencido` donde la firma pide `Supuesto` (`reordenCon`, `estadoCon`, `cantidadCon`). Es una revisión al compilar, pero frágil: la marca se pierde en cuanto se hace una cuenta (`d * 7` ya es `number`), y se fabrica con un `as`, que no revisa nada.
   - **En Xyn:** `demanda: Flotante supuesto` y los parámetros `d: Flotante supuesto`. Aquí la marca no se pierde con las cuentas: una cuenta toma el origen menos firme. Y no hay un `as` que la cambie a mano. La protección queda más firme que en TS.
   - `cobertura` en TS devuelve `Vencido` con un `as`. En Xyn devuelve `Flotante vencido` y el origen sale solo de `aunque vencido`; si alguien quisiera declarar que la cobertura es `supuesto`, no compilaría.
2. **`#valor` privado en `Demanda` y la unión discriminada `Apertura`.** Solo se lee con `abrir(hoy)` o `aunqueVencido()`. En Xyn: `vale 30 dias desde calculada`, abierto con `segun m.demanda al HOY` o leído con `aunque vencido`. El `a.caso === "Vigente" ? ... : ...` de TS acepta cualquier otro caso en la rama falsa; el `segun` de Xyn exige nombrar los dos.
3. **`readonly` en `Material` y en `calculada`.** En Xyn no hay cambios de variables, y `m con { calculada: HOY }` sin una demanda nueva se rechaza.
4. **`dias: number` sin marca en la rama vencida.** En TS los días de un dato vencido son un número común. En Xyn la guía dice que los días de la rama `Vencido(d, dias)` también son vencidos. No los uso, así que no cambia nada.
5. **Tipos de número.** TS solo tiene `number` (flotante); coincide con `# numeros: flotante`.
6. **División entre cero.** El `d === 0 ? SIN_DEMANDA : ...` se conserva con un `si`.
7. **Lo que no llevé:** TS no marca `inventario` ni `transito`; los dejé sin marca. En `Fila`, TS tiene `cantidad: number` y `valor: number`; yo los marqué `supuesto`, siguiendo la recomendación de la guía de marcar los resultados que deciden. `Fila.cobertura` quedó `Flotante vencido`, como el `Vencido` de TS.

## Propiedades (6, pasan las 6)

- vencida equivale a más de 30 días desde el cálculo (cuenta propia);
- una fila vencida no tiene cantidad ni valor;
- si se pide, la posición más lo pedido llega al tope (cálculo propio del tope);
- «Vigilar» queda entre el punto de reorden y siete días más;
- la revisión no pierde ni inventa materiales;
- caso fijo de la base: conteos 1/2/5/4, valor total 23000 y las cuatro claves vencidas en el orden de la tabla.

## Dónde estorbó la guía

- La tarea pide `cobertura (Flotante)` y la guía obliga a `Flotante vencido` para guardar un número calculado con un dato vencido.
- `por` es «forma en prueba» y es lo único que traduce el `sort` con comparador sin escribir un ordenamiento recursivo.
- Para tolerancias tuve que escribir una a mano (`0.000001 * abs(tope)`) porque `casi_igual` no sirve para una desigualdad (`>=`), y la guía dice que no se escriban tolerancias a mano.
- La guía no aclara si el `0` de la rama `Vencido` hereda el origen `vencido`; compiló como `supuesto`, pero tuve que probarlo.
- La guía recomienda `Decimal` para dinero (`valor`) y la tarea fija flotante.
