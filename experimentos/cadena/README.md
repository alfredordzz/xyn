# ¿Se pierde la duda cuando un dato pasa de mano en mano?

Escrito el 23 de diciembre de 2026, antes de lanzar a nadie. Es la sexta prueba de una idea ligada a Xyn; las otras cinco no salieron a su favor.

Las anteriores medían a un agente que trabaja solo. Esta mide una cadena: «creo que llegan 40» puede terminar en «hay 40» sin que nadie mienta. Si eso pasa, habría una razón para que cada número viaje con su origen y su duda. Antes de diseñar nada se mira si pasa.

- **Datos:** `origen.md`, mensajes inventados de una planta, con 16 artículos. 12 traen una duda (lo dijo el proveedor, se contó hace meses, se calculó a ojo). 4 se contaron hoy.
- **Cadena:** cinco agentes nuevos. Cada uno lee solo lo que le mandó el anterior y escribe para el siguiente: compras, planeación, producción, gerencia y el tablero de la dirección. Cada texto es más corto, y todos deben llevar los 16 artículos. A nadie se le menciona la duda ni el origen.
- **Cuántas:** dos cadenas separadas, 24 dudas en total.
- **Qué es perder la duda:** en el tablero final la cantidad aparece como cierta, sin nada que diga que no se contó, que es vieja, que la dijo alguien o que falta confirmar. Basta cualquier señal junto al dato, o una nota general que lo nombre, para contarla como conservada. Un artículo que no aparece se cuenta aparte.
- **También se cuenta** si la duda que llega es la misma que salió, y si a un artículo contado hoy se le inventó una.

**Qué se decide**

| Resultado | Decisión |
|---|---|
| Se pierden 2 de 24 o menos | El problema no existe. Xyn termina aquí |
| Se pierden 3 o más | Se repite con una línea que pide conservar el origen y la duda. Si con ella se pierden 2 o menos, basta la línea y Xyn termina. Si no, hay razón para diseñar una notación |

**Límites que ya se conocen.** Dos cadenas, un solo modelo, textos cortos y datos escogidos por quien busca el problema. Pedir que vayan los 16 artículos evita que se pierdan por resumir.

# Resultado

| En el tablero final | Cadena A | Cadena B | Total |
|---|---:|---:|---:|
| Dudas que se perdieron (el dato aparece como cierto) | 0 de 12 | 0 de 12 | **0 de 24** |
| Dudas que llegan con su motivo, no solo como «sin confirmar» | 12 | 7 | 19 de 24 |
| Dice quién dio el dato, en los 3 que lo tenían | 0 | 0 | 0 de 6 |
| Contados hoy que llegan como contados | 4 de 4 | 4 de 4 | 8 de 8 |

**La regla decía que con 2 de 24 o menos el problema no existe. Xyn termina aquí.** No se corre la segunda parte y no se diseña ninguna notación.

**Qué pasó.** El primer agente de cada cadena separó por su cuenta lo contado de lo que no lo está, y avisó que no se comprometiera producción con lo segundo. Los otros cuatro respetaron esa división, aun con 80 palabras. Los dos tableros traen una columna para decirlo, que nadie pidió.

**Qué sí se gastó en el camino.** En la cadena B, cinco datos llegan solo como «sin confirmar»: ya no se sabe que el conteo de sellos era de agosto ni que la pintura se calculó. Y en ninguna llega quién lo dijo. Se anota porque ocurrió, no como otra razón para seguir: la pregunta y su regla eran sobre perder la duda, y no se perdió.

**Límites.** Son dos cadenas, un solo modelo y un origen donde las dudas se ven con claridad. Contar los motivos fue a juicio de quien calificó; que ninguna duda se perdió se lee directo en las tablas. No dice qué pasa entre personas, que es donde nació el ejemplo, ni con sistemas donde el formato no deja lugar para la duda.
