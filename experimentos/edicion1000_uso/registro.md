# Registro

**22 de diciembre de 2026. Los problemas.** Un agente que no diseña juntó 30 y los repartió con la semilla del criterio (`4c26896`): 20 visibles, con 194 casos (105 graves), y 10 ocultos, con 94 (43 graves). Son 13 fuentes y 21 familias. Quien diseña comprobó los 20 visibles: los 194 casos pasan la referencia y la revisión.

**Lo que no salió como estaba escrito, o hay que recordar**
- El criterio no ponía tope de búsquedas; el encargo pedía unas 40 llamadas y se usaron 48.
- Las fuentes se leyeron a través de un resumen de la página, no del PDF. Lo que se dedujo está anotado en cada `fuente.md`.
- La fuente respalda el primer caso de cada problema. Las reglas de los bordes y los demás casos los escribió el agente.
- El registro de la sesión del agente contiene los ocultos sin cifrar y no se puede borrar. Quien diseña no lo abre.
- Con el índice de los visibles se puede acotar un poco el nombre de cada oculto, porque el reparto va en orden alfabético.
- La llave se le entregó a Alfredo y se borró de la máquina de trabajo.

**Lo que se ve antes de diseñar.** No cambia el criterio.
- Las 20 referencias en Python suman 627 renglones, unos 31 cada una. Son problemas cortos, y en ellos es difícil ahorrar la mitad.
- La guía actual de Xyn pesa más que muchas de esas soluciones juntas. Para ganar, el vocabulario tiene que aprenderse en muy pocas páginas.
- Hay 18 familias en 20 problemas. Una palabra como «balancea una línea» no puede llegar a 3 problemas; lo que se repita será más básico, como llevar un inventario periodo por periodo, redondear a un lote o escoger lo de menor costo.

## El vocabulario

**22 de diciembre de 2026.** De los 20 visibles se apartaron 5 al azar (uno de cada grupo de 4 en orden, semilla `339c3ec`). El vocabulario y el motor se hicieron con los otros 15 y se guardaron en `986fea2` antes de abrir los 5. Una excepción: la referencia del plan maestro, que es uno de los 5, ya se había visto al comprobar los problemas.

**Revisión a la mitad: pasa.** Los 5 se resolvieron sin palabras nuevas y sin cambiar el motor. El criterio pedía 3.

| | Resultado |
|---|---|
| Casos que pasan | 194 de 194, 105 graves |
| Entradas al azar iguales a la referencia | 1,200 de 1,200, y otras 500 después del último arreglo |
| Palabras del dominio que entran | 2: `recorre`, y el grupo `decide`, `sujeto`, `maximiza`, `minimiza` |
| Guía | 2.2 KB, contra 78.6 KB de la guía de Xyn 9.63 |
| Renglones, contra las referencias | 32 % |
| Piezas de código (nombres, signos y números), contra las referencias | 72 % |

**Lo que hay que leer con cuidado**
- Las referencias en Python se escribieron para ser claras, no cortas. En dos problemas se escribió Python apretado: Xyn usó 57 % y 62 % de sus piezas. Escribir menos código no basta para llegar a la mitad; tendría que ahorrar también en pensar y corregir.
- Los 20 programas los escribió quien hizo el motor. Que otro agente los escriba con solo la guía no se ha probado.
- Las dos palabras que entraron no son nuevas: Python las tiene como un ciclo y como bibliotecas de optimización. Lo que se gana es escribirlas con menos y no poder equivocarse en guardar listas o en redondear.
- Después de abrir los 5 se cambió el motor en dos cosas de seguridad, sin tocar el lenguaje: comprueba el plan con cuentas exactas, y una meta sin tope da error. Antes contestaba «no hay plan», que era falso.
- El motor no aísla el programa: no se debe correr código de alguien en quien no se confía.
