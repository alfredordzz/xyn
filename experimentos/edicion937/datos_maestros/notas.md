# Notas: datos maestros con la guía 9.36

Resultado: `./verificar.sh salida/herramienta.xyn` compila (100 funciones) y pasan **45 de 45** propiedades: las 43 que ya tenía, sin cambiar ninguna, y 2 nuevas.

## Qué hice, regla por regla

### Unidades de medida: sí
Declaré `unidad pesos, dias, ud, pct`.

- `Material.precio: Flotante pesos/ud reportado`. La especificación dice «pesos por unidad», y la unidad cambia en cada material (KG, PZA, M, LT o lo que traiga el registro). `ud` quiere decir «la unidad de este material»; no puedo atar la unidad del número al texto del campo `unidad`, así que `ud` es genérica.
- `Material.entrega: Flotante dias reportado`.
- Los mismos tipos en los parámetros de `mat(...)`.
- Constantes de negocio nuevas: `PRECIO_FALTA: Flotante pesos/ud = 0` y `ENTREGA_FALTA: Flotante dias = 0`. Antes no había constantes de negocio; el «0 quiere decir que falta» estaba escrito suelto en `revisiones`. Ahora cada marca tiene la unidad de su campo, y confundirlas no compila (trampas 3 y 4).
- `indice_de` e `indice` devuelven `Flotante pct reportado`, con `CIEN_PCT: Flotante pct = 100`.
- La ficha del material ya no pasa los dos números por un ayudante genérico (`numero_o_falta(x, unidad: Texto)`). Ahora hay una función para cada campo, `texto_precio` y `texto_entrega`, con la unidad escrita junto al número para que el compilador la revise.
- Constantes de pantalla (ANCHO, POR_PAGINA, posiciones) y `Hallazgo.regla`, `Mundo.pagina` y `Conteo` quedan sin unidad: son números de pantalla, posiciones o conteos de renglones, como dice la guía.

### Fechas y duraciones: no hay fechas
El tiempo de entrega es una duración (`dias`). Ningún dato de la herramienta dice cuándo pasó algo: no hay fecha de alta, de cotización ni día de hoy. Por eso no usé `fecha`.

### De dónde viene un número: sí
- Marqué precio y entrega como `reportado`. Los da el proveedor, o quien da de alta el material copiándolos de una cotización; en planta nadie los midió.
- El compilador sigue ese origen solo. `Revision.falta` es un Bool que sale de `mt.precio == PRECIO_FALTA`, así que quedó `Bool reportado` (sin la marca no compilaba). `Mundo.pagina` también tuvo que quedar `reportado`: `ajustar` acota la página con `paginas(m)`, y ese número sale de cuántos hallazgos hay, que la regla 1 cuenta con datos reportados.
- `indice_de` lo marqué `reportado` a mano. Es el número que el equipo usa para decidir cuánto falta limpiar, y depende del precio y la entrega reportados. El compilador no lo exige (ver «Lo que la guía no alcanzó», punto 1).
- No usé `como medido` en ningún lugar. Esta herramienta revisa los datos, no los cuenta. Marcar un hallazgo como «revisado» quiere decir que una persona vio el hallazgo, no que se confirmó el precio (trampas 11 y 12).

### Datos que vencen: no los usé, pero aquí está el riesgo real
En planta, el riesgo real son un precio y un tiempo de entrega que vienen de una cotización vieja. Un material con precio 38.5 de hace dos años pasa la regla 1 como «completo». El índice de calidad (25.0 %) no dice nada de qué tan frescos están los datos, y a partir del tiempo de entrega se planean los pedidos.

No lo puse porque haría falta la fecha del dato (por ejemplo `cotizado: Flotante fecha`, con `precio: ... vale VIGENCIA_PRECIO dias desde cotizado`). Agregarla cambiaría tres cosas:
1. el tipo `Material` de `interfaz.md`: las pruebas de otros arman `Material { ... }` con todos sus campos y dejarían de compilar;
2. los datos de la especificación, que no traen fechas;
3. lo que hace la herramienta: una regla 8 de «precio vencido» cambiaría los 19 hallazgos y el índice.

El pedido prohíbe las tres cosas. Lo dejo como recomendación para la próxima edición de la especificación: fecha de cotización por material, un `HOY` constante o un reloj en el modelo, y una regla de «dato vencido» con severidad propia.

### Quién cuenta y quién regresa el día: no aplica
El modelo no tiene reloj y nada escribe `como medido` ni `como regreso`. Por eso el anfitrión no lleva `cuenta:` ni `regresa:`, y `actualizar` sigue con `efectos: ninguno`. La trampa 11 muestra que la regla sí sirve si alguien intenta «confirmar» precios desde un evento.

## Errores reales que encontré

1. **La ficha escribía el precio sin la unidad del material.** `numero_o_falta(mt.precio, " pesos")` daba «Precio: 38.5 pesos» para un kilo de placa y «Precio: 4.2 pesos» para una pieza de tornillo. La especificación dice que el precio es pesos por unidad. Quien lee la ficha no sabe si 38.5 es por kilo, por pieza o el total, y entre KG y PZA eso cambia mucho el costo de un pedido. El error no se veía porque la unidad llegaba como texto en un parámetro. Al escribir el precio junto a su texto, el compilador lo rechazó: «el texto pone «pesos» junto a un número en pesos/ud». Ahora sale «Precio: 38.5 pesos/KG», o «pesos/ud» si el material no tiene unidad. Ninguna propiedad anterior revisaba ese texto (la única revisaba «Precio: 0 (falta)», que no cambia). Agregué dos propiedades para cubrirlo.
2. No encontré otro error de comportamiento. Los 19 hallazgos, el orden, el índice y la interfaz siguen igual.

## Propiedades nuevas
- «a mano: la ficha escribe el precio en pesos por la unidad del material y la entrega en días»: textos escritos a mano para KG, PZA, M y la unidad mal escrita «pza», y pide que ya no aparezca «38.5 pesos».
- «el precio de cualquier material sale con su unidad, y un 0 sale como dato que falta»: con cualquier material, y además pide que la ficha y la regla 1 estén de acuerdo en qué es un precio que falta.

## Trampas (en `borrador/trampa_NN.xyn`, cada una es la herramienta con un cambio)

| # | Cambio que haría un programador | Resultado |
|---|---|---|
| 01 | `texto_entrega` copiada de la del precio: escribe `texto(mt.precio) ++ " días"` | **propiedad** (a mano de la ficha). El compilador no la ve: «días» con acento no es la unidad `dias` |
| 02 | Regresa el ayudante genérico: el precio pasa por `con_unidad(x, " pesos")` | **propiedad** (las dos nuevas) |
| 03 | Regla 1 compara el precio con `ENTREGA_FALTA` (las dos valen 0) | **no compila**: compara pesos/ud con dias |
| 04 | `PRECIO_FALTA` declarada en `pesos`, sin «por unidad» | **no compila**: compara pesos/ud con pesos |
| 05 | La ficha supone que todo va por pieza: «pesos/PZA» fijo | **propiedad** (las dos nuevas) |
| 06 | `indice_de` declarado `medido` | **pasa**: ni el compilador ni las propiedades lo ven (punto 1 de abajo) |
| 07 | `precio_firme(mt) -> Flotante pesos/ud medido = mt.precio` para decidir | **no compila**: promete medido y es reportado |
| 08 | `texto(mt.precio como medido)` en la ficha | **no compila**: `como medido` pide `efectos: cuenta` |
| 09 | El índice sin el `* CIEN_PCT`: fracción en vez de porcentaje | **propiedad** (3 propiedades del índice). El compilador no la ve (punto 3 de abajo) |
| 10 | Renglón nuevo «Costo de espera» = precio × entrega, escrito como «pesos» | **no compila**: «pesos» junto a dias·pesos/ud |
| 11 | Marcar revisado «confirma» los precios con `como medido`, sin permiso | **no compila**: `cambiar_revisado` usa cuenta |
| 12 | Lo mismo con `efectos: cuenta` y `cuenta: CambiarRevisado` en el anfitrión | **pasa**: el permiso queda escrito a la vista; el campo sigue `reportado` al leerse, así que el lavado no llega a ningún número |
| 13 | Entrega mostrada en semanas: `texto(mt.entrega / 7) ++ " semanas"` | **propiedad** (a mano de la ficha). El compilador no la ve: «semanas» no es una unidad declarada |

Resumen: 6 no compilan, 5 las atrapa una propiedad y 2 pasan.

No hay trampa de «dato vencido» ni de «regresar el día»: la herramienta no tiene vigencias ni reloj (ver arriba), así que esas trampas no tendrían dónde ocurrir sin cambiar la interfaz.

## Lo que la guía no alcanzó o me confundió

1. **El origen se pierde al recorrer una lista por sus campos.** `largo(hallazgos_de(ms, []))` es reportado, pero `largo([h.clave para h en hallazgos_de(ms, [])])` sale medido, y `indice_de` declarado `medido` compila (trampa 06). La lista lleva el origen de las condiciones que la filtraron (la regla 1 filtra con el precio). Pero cada `Hallazgo` tiene campos sin marca, o sea medidos, y al leerlos el origen de la lista desaparece. La guía dice que un recorrido conserva el origen, y aquí no lo hace. No encontré cómo marcar «este registro existe por un dato reportado»: marcar los campos de `Hallazgo` sería falso (la regla 7 no depende de ningún número reportado).
2. **El origen llega a estado de pantalla.** `Mundo.pagina` tuvo que quedar `reportado` porque se acota con el número de páginas. Es correcto según la regla, pero no está claro si es lo que la guía quiere: el número de página no es un dato que alguien reporte. La guía no dice qué hacer con números de interfaz que solo dependen de cuántos elementos hay.
3. **Un cociente de dos `largo` no se revisa.** `limpios / largo(ms)` no tiene unidad declarada, así que devolverlo como `pct` sin multiplicar por cien compila (trampa 09). Si `largo` diera un número «sin dimensión» revisado, la trampa no compilaría.
4. **La unidad en el texto solo reconoce el nombre exacto de la unidad.** «días» con acento no se revisa como `dias`, y «semanas» no se revisa porque no está declarada (trampas 01 y 13). Para la pantalla quiero «días» con acento; escribir «dias» haría que el compilador lo revise, pero se ve mal. Y «pesos/» seguido de cualquier texto se acepta como `pesos/ud`, lo cual me sirvió para escribir «pesos/KG». Pero eso quiere decir que la parte de abajo tampoco se revisa: «pesos/PZA» fijo compila (trampa 05).
5. **Precio por una unidad que cambia en cada material.** La unidad de medida de un material es un dato (el campo `unidad`), no un tipo. La guía no tiene forma de decir «pesos por la unidad de este registro», así que usé una `ud` genérica. Sumar el precio de un material en KG con el de uno en PZA compilaría.
6. **Origen en un `Bool`.** La guía habla de «cada número» y da ejemplos con `Texto supuesto`, pero no dice que un `Bool` también lleva origen. Me enteré por el mensaje del compilador en `Revision.falta`.
7. **Vigencia sin cambiar la interfaz.** La única forma de dar vigencia a un dato es un campo con su fecha en el mismo registro. Cuando el tipo es parte de una interfaz de pruebas, no hay forma de ir agregando la vigencia de a poco (como sí se puede con las unidades) sin romper a quien construye el registro.
8. **Pruebas externas y el origen.** Marcar `Material.precio` como `reportado` está permitido por el pedido. Pero una prueba externa que guarde `m.precio` en un campo sin marca de un tipo propio dejaría de compilar. No pude comprobarlo porque no tengo esas pruebas.
