# Notas: escenarios del punto de reorden en Xyn

Módulo: `salida/escenarios.xyn` (379 líneas, 29 funciones, 15 propiedades; las 15 pasan).
De `punto_de_reorden.xyn` copié los tipos, las constantes, `materiales_base` y todas las reglas hasta `resumen`, más los auxiliares `p_cerca` y `p_material` y dos de sus propiedades (el resumen de la especificación y la regla de «Pedir ya»), para que el módulo se sostenga solo.

## Resultado de `comparacion()`

| Escenario | Pedir ya | Vigilar | Bien | Valor total | Diferencia |
|---|---|---|---|---|---|
| Base | 5 | 2 | 5 | 120,730 | 0 |
| Proveedores lentos | 7 | 2 | 3 | 155,756 | +35,026 |
| Demanda alta en rodamientos y sellos | 5 | 2 | 5 | 133,590 | +12,860 |
| Lotes dobles | 5 | 2 | 5 | 120,730 | 0 |
| Proveedores lentos y demanda alta | 7 | 2 | 3 | 169,836 | +49,106 |

`cambios`: en «Proveedores lentos» y en la combinación cambian RF-105 y RF-108 (Bien a Vigilar) y RF-110 y RF-112 (Vigilar a Pedir ya). Los otros escenarios no cambian ningún estado.
Hallazgo: «Lotes dobles» sí cambia el lote de RF-105, RF-109 y RF-112 (lo prueba una propiedad), pero no mueve nada, porque ninguno de los tres está en «Pedir ya» y el lote solo cuenta al redondear un pedido. El escenario solo se notaría combinado con «Proveedores lentos», que manda RF-112 a «Pedir ya». Las cifras las calculé aparte, en Python, antes de escribirlas en las propiedades.

## Cómo representé un escenario

Un escenario es un dato, no un mundo aparte:

```
tipo Ajuste =
    | EntregaMas(Flotante)                # días que se suman a la entrega de todos
    | DemandaPor(Lista[Texto], Flotante)  # claves y factor de su demanda
    | LoteDobleBajo(Flotante)             # se duplica el lote si el precio es menor

tipo Escenario = { nombre: Texto, ajustes: Lista[Ajuste] }
```

Un `segun` interpreta cada ajuste sobre un material (`ajustar`) y una recursión los aplica en orden (`ajustar_todos`). **Combinar escenarios es unir sus listas de ajustes**:

```
Escenario { nombre: LENTOS_Y_DEMANDA, ajustes: proveedores_lentos() ++ demanda_alta() },
```

Los cinco futuros viven a la vez en `escenarios()`, una lista común, y `comparacion()` es un recorrido sobre ella. Como nada en Xyn cambia, la base nunca se toca: cada rama se arma con `con` desde `materiales_base()` y todas coexisten sin copias ni deshacer.

## Lo que fue natural

- **La inmutabilidad es el jardín de senderos.** No hizo falta nada para «bifurcar»: `m con { entrega: m.entrega + dias }` es una rama nueva y la base sigue igual. Comparar dos futuros es poner dos valores lado a lado.
- **Ajustes como casos.** El `segun` de `ajustar` obliga a atender cada tipo de ajuste; uno nuevo hace que el verificador señale dónde falta.
- **Combinar con `++`.** La ley «combinar es aplicar uno y luego el otro» se escribe y se prueba directamente, con listas de ajustes al azar:
  ```
  aplicar(xs ++ zs, ms) == aplicar(zs, aplicar(xs, ms))
  ```
- **«Cambia solo lo que dice».** Un idioma corto, igual en todos los campos menos uno: `a == (b con { demanda: a.demanda })`.
- **Comparar base contra escenario.** Recorrer dos listas a la par: `para a, d en antes, despues si estado_de(a) != estado_de(d)`.

## Lo que fue un rodeo

1. **`por` no se permite con dos listas a la par.** Lo primero que escribí fue
   ```
   [Cambio { ... } para a, d en antes, despues si estado_de(a) != estado_de(d) por a.clave]
   ```
   y el verificador lo rechazó («un recorrido de dos listas a la par termina después de su filtro»). Quedó en dos pasos:
   ```
   cs = [Cambio { ... } para a, d en antes, despues si estado_de(a) != estado_de(d)]
   [c para c en cs por c.clave]
   ```
2. **Emparejar por posición, no por clave.** `cambios_entre` supone que el escenario conserva el largo y el orden de la base. Ningún tipo lo dice; lo sostengo con propiedades (`largo(ds) == largo(ms)` en cada ajuste). Si un escenario quitara o agregara materiales, la comparación a la par emparejaría mal en silencio.
3. **Buscar un escenario por su nombre.** `cambios(nombre: Texto)` no tiene una búsqueda; filtré y aplané, y un nombre que no existe da `[]` sin error:
   ```
   aplanar([cambios_entre(base, materiales_de(e)) para e en escenarios() si e.nombre == nombre])
   ```
   Devolver un `Resultado` con un error `EscenarioDesconocido` sería más honesto, pero la especificación pide `Lista[Cambio]`.
4. **Aplicar una lista de ajustes.** El recorrido que acumula (`[x = m, ajustar(a, x) para a en ajustes]`) da todos los estados intermedios y sacar el último pide `ultimos(..., 1)` y un `segun`; la recursión de dos casos fue más corta.
5. **La conmutatividad solo vale para el par pedido.** «2 y 3 en cualquier orden» se prueba exacta. No la generalicé a cualquier par de ajustes: dos `DemandaPor` sobre el mismo material multiplican flotantes en otro orden y pueden diferir por redondeo.
6. **La base es un escenario más, pero especial.** La diferencia se mide contra `resumen(materiales_base())`, y nada obliga a que el escenario llamado «Base» tenga `ajustes: []` salvo el literal y una propiedad fija.

## ¿Hace falta una forma nueva?

**Para tener varios futuros vivos y compararlos, no.** Xyn ya es un lenguaje sin estado que cambia: cada futuro es un valor, se construye con `con`, todos coexisten en una lista y se comparan con `==` o recorriéndolos a la par. Representar los escenarios como datos (casos de `Ajuste`) en vez de como mundos separados les dio, además, lo que un `bifurca` mágico no daría: se pueden nombrar, combinar con `++`, generar al azar y someter a leyes.

Lo que sí faltó es más pequeño y está en la **comparación** entre ramas, no en las ramas. Propongo, como forma imaginada (no existe), un recorrido **a la par por clave**:

```
[Cambio { clave: a.clave, estado_base: estado_de(a), estado_escenario: estado_de(d) }
 para a, d en antes, despues junto por clave
 si estado_de(a) != estado_de(d)]
```

`junto por clave` emparejaría los elementos de las dos listas cuyo campo `clave` coincide (no su posición), ya en orden de clave. Resolvería dos rodeos concretos de mi código: el emparejamiento por posición de `cambios_entre` (rodeo 2), que hoy depende de una propiedad para no equivocarse, y el paso extra para ordenar (rodeo 1). Para dos listas con distintos materiales, el verificador podría exigir decidir qué pasa con una clave que solo está en una de ellas (un `segun` con `Ambos(a, d) | SoloAntes(a) | SoloDespues(d)`), igual que exige casos completos.
