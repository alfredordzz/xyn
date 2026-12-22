# Elegir entre dos ofertas con cargo fijo y costo por pieza

Hay dos maneras de surtir una pieza (dos proveedores, o fabricar y comprar). Cada una cobra un cargo fijo y un costo por pieza. Se quiere saber cuál conviene para el volumen pedido y desde qué volumen cambiaría la respuesta.

## Reglas
1. Costo de una opción para `volumen` piezas: `fijo` + `unitario` × `volumen`. El fijo se paga aunque el volumen sea 0.
2. Una opción con `capacidad` menor que el volumen no es elegible y su costo es null. `capacidad` null es sin límite.
3. Se elige la elegible más barata. Si cuestan lo mismo (diferencia de 0.000001 o menos), la primera de la lista. Si ninguna es elegible, `elegida` es null.
4. `volumen_indiferente` es el volumen mayor que cero en que las dos cuestan lo mismo, **sin tomar en cuenta las capacidades**. Puede tener decimales. Es null si no existe o si cuestan lo mismo siempre.
5. `conviene_arriba` es el nombre de la opción más barata por encima de ese volumen; null si el volumen es null.
6. `ahorro` es el costo de la no elegida menos el de la elegida; null si alguna de las dos no es elegible.

## Interfaz
`resolver(entrada: dict) -> dict`

Entrada: `volumen` (entero ≥ 0, piezas), `opciones` (lista de exactamente dos `{"nombre": texto, "fijo": número ≥ 0 (pesos), "unitario": número ≥ 0 (pesos por pieza), "capacidad": entero ≥ 0 o null (piezas)}`, con nombres distintos).

Salida: `costos` (lista de dos números o null, pesos, en el orden de entrada), `elegida` (texto o null), `ahorro` (número o null, pesos), `volumen_indiferente` (número o null, piezas), `conviene_arriba` (texto o null).
