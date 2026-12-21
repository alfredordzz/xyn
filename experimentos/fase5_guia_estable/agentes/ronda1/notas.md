# Notas: preguntas que la guía no contestó

Herramienta: calibracion/herramienta.xyn (calibración de instrumentos de medición).
Resultado final: compila sin errores ni avisos, 49 de 49 propiedades pasan.

## 1. Un campo cuya unidad depende del instrumento (mm o µm)

- Qué quería: que la tolerancia, el error y la incertidumbre estén en mm para calibradores e indicadores y en µm para micrómetros, «en la misma unidad que su tolerancia».
- Qué busqué: «Unidades de medida», «Tipos propios», «Datos que faltan».
- Qué no encontré: un campo tiene una sola unidad fija en el tipo. La guía no dice cómo modelar un registro cuya unidad cambia según un dato del mismo registro (ni si conviene un tipo con casos `EnMm(...) | EnUm(...)`, que además no podría llevar `vale ... dias desde` ni `o falta`, porque esas marcas son de campo).
- Cómo lo resolví: guardo todo en mm y convierto al capturar (`4 µm como mm`) y al mostrar (`x como µm` si es micrómetro). La unidad «de captura» del instrumento queda implícita en su clase.

## 2. ¿Se puede llamar `µm` a una unidad?

- Qué quería: declarar `unidad µm` con el signo micro.
- Qué busqué: «Unidades de medida», «Palabras reservadas».
- Qué no encontré: la guía no dice qué caracteres valen en un nombre (solo usa letras ASCII y acentos en textos).
- Cómo lo resolví: probando con el compilador; funcionó, y también la revisión de la unidad dentro del texto (`texto(...) ++ " µm"`).

## 3. Constante sin tipo

- Qué quería: `constante X0 = 20` para posiciones de pantalla.
- Qué busqué: «Constantes» (un solo ejemplo, con tipo).
- Qué no quedó claro: si el tipo es obligatorio. La guía no lo dice; solo muestra la forma con tipo.
- Cómo lo resolví: el compilador dio XS01 «se esperaba ':' y llegó '='» (claro) y puse `: Flotante`.

## 4. Un error medido negativo en los datos iniciales no cuenta como «número escrito» (XV02)

- Qué quería: datos iniciales con errores negativos (`error: -0.008 mm`) y errores de micrómetros escritos en µm (`error: 2 µm como mm`), en un campo que vence.
- Qué busqué: «Contar y regresar el día» (fecha nueva necesita un dato nuevo: «un número escrito en un registro nuevo»), «Unidades» (dice que `-(-10)` y `20 - 10` son números escritos, pero para XU04).
- Qué no encontré: que un negativo o una conversión de un número escrito no valen como «número escrito» para XV02. Para XU04 la guía dice que una cuenta con números escritos es un número escrito; para XV02 no lo dice y resulta que no.
- Mensaje que no ayudó: XV02 «un registro nuevo pone fecha nueva a «error» con un valor que no se acaba de contar». La fecha era un día escrito de los datos iniciales (`calibrado: -80`), que según la guía no es fecha nueva; el problema real era el signo menos. Probé `0 mm - 0.008 mm`, `-1 * 0.008 mm`, `(-0.008) mm` (este da XS01) y `(... ) como medido` (pide efecto `cuenta` en la función de inicio). Ninguno sirvió.
- Cómo lo resolví: rodeándolo. Los errores iniciales son positivos y los de micrómetros van escritos en mm (`0.002 mm`); los errores negativos llegan por la tabla del laboratorio al calibrar (CAL-02 −0.009 mm, MIC-03 −2 µm), donde `como medido` sí los acepta. La tolerancia y la incertidumbre (que no vencen) sí aceptan `4 µm como mm`.

## 5. Avanzar el reloj con un parámetro

- Qué quería: una sola función `avanzar(m, d)` con `requiere: d >= 0 dias` para Avanzar día y Avanzar semana.
- Qué busqué: «El reloj».
- Qué no quedó claro: la guía dice «un número, una constante que no sea negativa, o un nombre intermedio con esa suma», y no aclara si un parámetro con un `requiere` que lo hace no negativo cuenta. No cuenta.
- Mensaje que no ayudó del todo: salió con código XV01, cuya explicación (`xync explicar XV01`) habla de cómo se abre un dato que vence, no del reloj.
- Cómo lo resolví: dos funciones, `avanzar_dia` y `avanzar_semana`, cada una con su constante (`UN_DIA`, `UNA_SEMANA`).

## 6. Caso unido con datos con nombre (error mío, mensaje poco claro)

- Qué quería: `Completa(e, _, _) | SinIncertidumbre(e) -> ...`.
- La guía sí lo dice («Un caso unido no puede tomar datos con nombres»), pero el error salió como XT01 «Tipos que no coinciden» en el resumen, y su explicación no menciona los casos unidos.
- Cómo lo resolví: `_` en los dos casos.

## 7. ¿Un tipo propio puede tener un caso llamado `Vencido`?

- Qué quería: llamar `Vencido` al estado VENCIDO, igual que la especificación.
- Qué busqué: «Datos que vencen» (los patrones `Vigente`/`Vencido` de `segun ... al`), «Palabras reservadas» (no están).
- Qué no encontré: si chocan con un caso propio del mismo nombre.
- Cómo lo resolví: primero lo evité (`Caducado`). Al final lo probé: con `Vencido` también compila y pasan las propiedades. Me quedé con `Caducado` para que no se confunda al leer un `segun ... al`.

## 8. Mostrar un número con decimales fijos («0.020 mm»)

- Qué quería: la cuenta como en la especificación: «tolerancia 0.020 mm».
- Qué busqué: «Tipos básicos» (`texto`), «Funciones de números» (`redondear`).
- Qué no encontré: una forma de fijar los decimales al convertir a texto. `texto(redondear(0.020, 3))` da «0.02».
- Cómo lo resolví: acepté «0.02 mm». Las propiedades de la pantalla esperan «0.02».

## 9. Mostrar una fecha como texto

- Qué quería: «calibrado el día -80».
- Qué busqué: «Fechas y duraciones», «Unidades» (texto de un número con unidad).
- Qué no encontré: si `texto(fecha)` está permitido y cómo se revisa su unidad en el texto.
- Cómo lo resolví: adivinando una forma segura: `texto(i.calibrado - PRIMER_DIA + 1)` (días, con un día 1 que coincide con la fecha). No probé `texto(i.calibrado)` suelto.

## 10. ¿Se marca el origen de un estado (tipo con casos)?

- Qué quería: seguir el consejo «marca los resultados con los que alguien decide (una cantidad a pedir, un estado)».
- Qué busqué: «De qué dato viene lo vencido», «De dónde viene un número».
- Qué no quedó claro: el consejo nombra «un estado», pero otra línea dice que «los textos, las figuras y los sí o no no se marcan», y todos los ejemplos de marca son números. No dice si `-> Estado reportado` es válido para un tipo con casos.
- Cómo lo resolví: no marqué `estado`; sí marqué los números de la cuenta en los datos del caso `Completa(Flotante mm medido, Flotante mm reportado, Flotante mm reportado)`, que compiló.

## 11. Tabla por clave: qué devolver para una clave que no está

- Qué quería: las tablas inventadas del laboratorio (`error_lab`, `incertidumbre_lab`) como `segun clave`.
- Qué busqué: «Según sobre números y textos».
- Qué no quedó claro: el `segun` sobre texto exige un nombre final, y la guía dice que «Xyn no inventa un valor por ti», pero no sugiere qué hacer en una tabla de datos donde el caso final nunca debería pasar (¿`Resultado`?, ¿un valor con su propiedad?).
- Cómo lo resolví: `_ -> 0 mm`, y `Seleccionar` ignora claves que no existen, así que Calibrar y Llegó certificado solo se aplican a claves de la tabla. Las anclas fijan la tabla para las 8 claves.

## 12. Efectos de `actualizar`

- Qué quería: saber qué efectos declara `actualizar`, si una rama llama una función con `cuenta` y otras con `regresa`.
- Qué busqué: «Contar y regresar el día», «Programas con interfaz».
- Qué no quedó claro: la guía dice que el permiso se revisa por rama y que las funciones declaran varios efectos, pero no dice explícitamente qué declara `actualizar` misma.
- Cómo lo resolví: adivinando `efectos: cuenta, regresa`; compiló.

## 13. `aunque vencido` sobre el dato de una rama `Vencido(e, _)`

- Qué quería (en un mutante de prueba, no en la herramienta): usar `e aunque vencido` dentro de la rama `Vencido`.
- Mensaje que no ayudó: XT01 «nombre desconocido «aunque»», como si la palabra no existiera. La guía solo muestra `aunque vencido` sobre un campo (`m.demanda aunque vencido`), así que puede ser que solo valga ahí, pero el mensaje no lo dice.
- Cómo lo resolví: no lo necesité en la herramienta. En las propiedades sí uso `(x.error aunque vencido) == (y.error aunque vencido)` sobre el campo para comparar errores, y compila.

## 14. Comparar la incertidumbre (`o falta`) de dos versiones del mismo instrumento

- La guía sí lo contesta (no se compara con `==`; abrir con `segun` o usar `es Falta`). Lo anoto porque obliga a escribir una función de prueba (`o_misma_incertidumbre`) para una pregunta muy común («este evento no cambió el dato que puede faltar»); la guía lo sugiere como propiedad pero no da la forma.

## Comprobaciones extra

Probé tres mutantes (en archivos aparte, borrados después): sumar 1 a los días de la tarjeta (lo atrapa la propiedad de la tarjeta), y que Llegó certificado cambie a todos los instrumentos, que al principio ninguna propiedad atrapaba. Por eso agregué «Llegó certificado solo cambia la incertidumbre del seleccionado», «certificado de CAL-01 no le llega a IND-02» y «Calibrar no cambia el error de los que no están seleccionados»; con ellas el mutante falla.
