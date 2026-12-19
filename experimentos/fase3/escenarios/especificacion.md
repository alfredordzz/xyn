# Escenarios del punto de reorden

Todos los datos son inventados.

El módulo `punto_de_reorden.xyn` ya calcula la revisión y el resumen de doce materiales (su especificación está en `punto_de_reorden.md`). Una planeadora quiere saber qué pasaría si las cosas cambian, antes de que cambien. Escribe un módulo nuevo, `escenarios.xyn`, que copie lo necesario del módulo de punto de reorden y compare cuatro escenarios:

1. **Base:** los doce materiales tal como están.
2. **Proveedores lentos:** el tiempo de entrega de todos los materiales sube 7 días.
3. **Demanda alta en rodamientos y sellos:** la demanda diaria de RF-101 y RF-102 sube 25 %.
4. **Lotes dobles:** el lote de todos los materiales con precio menor a 5 pesos se duplica.

Los escenarios se pueden combinar: también quiere ver **2 y 3 juntos**.

Para cada escenario el módulo da:
- `comparacion() -> Lista[Linea]`: una línea por escenario, en el orden de arriba, con su nombre, cuántos materiales quedan en «Pedir ya», «Vigilar» y «Bien», el valor total de los pedidos, y la diferencia del valor total contra la base.
- `cambios(nombre: Texto) -> Lista[Cambio]`: los materiales que cambian de estado en ese escenario frente a la base, con su clave, el estado en la base y el estado en el escenario, ordenados por clave.

Agrega propiedades que prueben que cada escenario cambia solo lo que dice (por ejemplo, que «Proveedores lentos» no cambia ninguna demanda ni lote) y que combinar 2 y 3 da lo mismo en cualquier orden.
