# Notas de la carpeta a6 (programa.py a Xyn)

## Protecciones encontradas en programa.py y cómo las llevé a Xyn

1. **Demanda que vence (clase `Demanda` con `abrir(hoy)` y `aunque_vencido()`).** En Python el valor está en `_valor`, con guion bajo, y solo se saca con `abrir`, que devuelve `Vigente` o `Caducado` según `hoy - calculada <= 30`. Es una protección por convención: nada impide leer `m.demanda._valor`. En Xyn la llevé al campo `demanda: Flotante supuesto vale 30 dias desde calculada`, que el compilador obliga a abrir con `segun m.demanda al HOY` (ramas `Vigente` y `Vencido`) o a leer a la vista con `aunque vencido`. Aquí Xyn protege más que Python: no hay forma de colar la lectura suelta. El límite de 30 días coincide (`edad <= VIGENCIA` en Python; en Xyn vence cuando la diferencia «pasa de 30»). La constante `VIGENCIA` desaparece porque la vigencia va en el tipo.
2. **Tipos de número `Supuesto` y `Vencido` (subclases de `float`).** En Python son etiquetas débiles: `Supuesto(8) * 15` ya es un `float` común, y las anotaciones `d: Supuesto` no se revisan. En Xyn usé los orígenes: `demanda` es `supuesto`, `inventario` es `medido`, `transito` es `reportado`, y los parámetros `d: Flotante supuesto` de `reorden_con`, `estado_con` y `cantidad_con` ponen tope, así que no se les puede pasar una demanda vencida. `cobertura` devuelve `Flotante vencido` porque usa `aunque vencido`, igual que en Python, y el campo `Fila.cobertura` quedó como `Flotante vencido` (la guía dice que un campo sin marca no acepta un número vencido). `Fila.cantidad` y `Fila.valor` quedaron como `supuesto`.
3. **Dato vencido no genera pedido.** `estado_de` da «Revisar dato» y `cantidad_a_pedir` da 0 en la rama `Vencido`, igual que el `isinstance(a, Vigente)` de Python. Además una propiedad lo afirma para cualquier material.
4. **Cobertura sin demanda.** `SIN_DEMANDA = 999` si la demanda es 0, para no dividir entre cero. Lo conservé con un `si`, como recomienda la guía para `Flotante`.
5. **Registros inmutables (`frozen=True`).** En Xyn no hay variables que cambien, así que la protección es gratis.
6. **Tipos de número.** Python usa `float`; elegí `# numeros: flotante` como pide la tarea. La guía recomienda `Decimal` para dinero y cantidades exactas; `valor` es dinero, pero la tarea fija flotante, así que comparo el total con `casi_igual`.
7. **Orden de `revision`.** `sorted(key=(cobertura, clave))` pasó a `por cobertura(m), m.clave`, que también es estable.

## Propiedades (5, pasan las 5)

- un dato vencido no pide nada y pide revisar;
- lo que se pide deja la posición en o por encima del punto de reorden (cálculo propio, no `reorden_con`);
- la revisión sale ordenada por cobertura (con tolerancia a NaN);
- la revisión conserva todos los materiales;
- los indicadores de la base: 1 pedir, 2 vigilar, 5 bien, 4 revisar y valor total 23000, iguales a la salida de `programa.py`.

## Dónde me estorbó la guía

- La tarea pide `cobertura (Flotante)` en `Fila`, pero la guía no deja guardar un número vencido en un campo sin marca. Tuve que escribir `Flotante vencido`; es un `Flotante`, pero con marca.
- La guía recomienda `Decimal` para dinero y la tarea exige flotante; hay tensión entre las dos.
- No queda claro si el `segun ... al HOY` contamina el origen del resultado como lo hacen las condiciones de un `si` («también las condiciones de un si»). Compiló con `cantidad_a_pedir -> Flotante supuesto`, así que parece que no, pero la guía no lo dice.
- `por` está marcado como «forma en prueba; se quitará si las herramientas no la usan», y es la forma natural de traducir `sorted`. Sin ella habría que escribir un ordenamiento recursivo.
- No hay forma de pedir «lista ordenada» directamente en una propiedad; usé el recorrido a la par con `ultimos(cs, largo(cs) - 1)`, que es poco legible.
- Los NaN: la guía avisa que una comparación con NaN da falso, así que la propiedad de orden necesita `a != a`, un truco poco obvio.
