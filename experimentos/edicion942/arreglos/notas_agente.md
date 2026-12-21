# Notas de los arreglos

Conteo de corridas: incluye la primera corrida de `./verificar.sh <nombre>`, que revisa el archivo F*.xyn roto (así vi el primer error) y las corridas sobre `arreglos/<nombre>`.

Aviso de método: en F02 y F03 comparé el archivo con F01_mrp.xyn usando `diff` (los tres son la misma herramienta MRP, cada uno con su propio cambio). Ese diff me mostró el renglón cambiado antes de razonarlo solo con el mensaje. En los dos casos revisé después el contexto (comentarios y código vecino) y el arreglo se sostiene sin el diff, pero la evaluación de esos dos mensajes está contaminada. En F05, F06, F09 y F10 no hice ninguna comparación.

## F01_mrp.xyn

1. Primer error:
   `NO COMPILA: línea 385 · XU05 · «* 1 pz/motores» no cambia el número, solo le cambia la unidad: si es una conversión, usa «como»; si depende del material, multiplica por el dato que lo dice (por ejemplo, las piezas por motor de cada parte)`
2. En `bruto_dia`, la demanda de motores se multiplicaba por un 1 escrito a mano en lugar de por las piezas por motor de cada renglón de la lista de materiales. El comentario de la función dice «la demanda de motores por las piezas por motor». El mensaje me llevó **directo**: nombra justo el dato que falta (las piezas por motor), y `LineaMotor.por_motor` existe.
3. Antes: `demanda_dia(m, l.motor, d) * 1 pz/motores`. Después: `demanda_dia(m, l.motor, d) * l.por_motor`.
4. 3 corridas. Una se perdió: pasé el nombre sin `arreglos/` y volvió a revisar el original.

## F02_mrp.xyn

1. Primer error:
   `NO COMPILA: línea 69 · XF01 · «entrega», desde donde se cuenta la vigencia de «a_mano», es una duración (dias): la vigencia se cuenta desde una fecha, el día en que se contó o se calculó el dato` (y 3 errores más: línea 298 XV01, línea 305 XV01, línea 720 XV01)
2. La vigencia del conteo `a_mano` se contaba desde `entrega` (tiempo de entrega, una duración) en vez de desde `contado` (la fecha del conteo). El comentario del tipo dice «vale VIGENCIA_CONTEO días desde `contado`». **Directo**: el mensaje explica que hace falta la fecha en que se contó, y en el registro solo `contado` cumple eso. Los tres XV01 de más eran consecuencia del mismo error y desaparecieron con el arreglo. (Ver el aviso de método: también vi el diff contra F01.)
3. Antes: `a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde entrega,`. Después: `... desde contado,`.
4. 2 corridas.

## F03_mrp.xyn

1. Primer error:
   `NO COMPILA: línea 270 · XF01 · «pronostico_m25» espera «k» sin unidad y recibe fecha: si «k» es una fecha, márcalo «Flotante fecha» en la función`
2. `pronostico_m25(k)` es una tabla por día de la semana (0 a 4, otro valor da el resto), igual que `pronostico_m40`. El renglón de M40 le pasa `dia_semana_de(k)`; el de M25 le pasaba la fecha `PRIMER_DIA + k * UN_DIA`. Si la marcaba como fecha, como sugiere el mensaje, la tabla se correría un día y dejaría de ser por día de la semana. El mensaje me llevó **a otra parte**: sugiere cambiar la firma de la función, y el error real estaba en lo que se le pasa. (Ver el aviso de método: también vi el diff contra F01.)
3. Antes: `pronostico: pronostico_m25(PRIMER_DIA + k * UN_DIA)`. Después: `pronostico: pronostico_m25(dia_semana_de(k))`.
4. 2 corridas.

## F05_liberacion.xyn

1. Primer error:
   `NO COMPILA: línea 959 · XU02 · el texto pone «pz» junto a un número en ud: escribe la unidad que es`
2. En el panel de la orden, la cantidad de la orden (en unidades de producto, `ud`) se mostraba con la etiqueta «pz». La tarjeta de la orden (renglón 906) ya pone « ud». **Directo**.
3. Antes: `texto(o.cantidad) ++ " pz"`. Después: `texto(o.cantidad) ++ " ud"`.
4. 2 corridas.

## F06_planeador.xyn

1. Primer error:
   `NO COMPILA: línea 12 · XU05 · «unidad tarimas = 50 pz» fija cuántas pz van en cada tarimas, y el campo «por_tarima» dice que eso cambia con cada material: usa el dato, no una conversión` (y 1 error más: línea 12 XU06)
2. Alguien declaró una conversión fija de 50 piezas por tarima y la usó en `tarimas()` con `r.cantidad como tarimas`, aunque cada material trae sus piezas por tarima (`por_tarima`) y ya existe la función `por_tarima(m, sku)`. Una propiedad pide «redondeada hacia arriba con las piezas por tarima de su material». **Directo** en la idea (usa el dato). No marcaba dónde se usaba la conversión, y eso lo encontré buscando `como tarimas`.
3. Antes: `unidad pz, dias` + `unidad tarimas = 50 pz` y `techo(max(0, r.cantidad) como tarimas)`. Después: `unidad pz, dias, tarimas` y `techo(max(0, r.cantidad) / por_tarima(m, r.sku))`.
4. 2 corridas.

## F09_gemelo_rines.xyn

1. Primer error:
   `NO COMPILA: línea 199 · XU01 · «rines_por_hora» promete un resultado en rin y da h·rin/s`
2. `rines_por_hora` calculaba `UNA_HORA * 3600 / ciclo_real` con 3600 como número suelto, así que las horas no se convertían en segundos (quedaba h·rin/s). Lo correcto es convertir la hora con `como s`. Así lo hace la función de referencia de las propiedades (renglón 791) y así lo pide la guía («usa conversiones en lugar de constantes como SEG_POR_HORA = 3600»). **A medias**: el mensaje dice bien qué unidad sale y cuál se esperaba, pero no apunta al 3600 ni sugiere `como`. Tuve que deducir que faltaba la conversión.
3. Antes: `piso(UNA_HORA * 3600 / x.ciclo_real)`. Después: `piso((UNA_HORA como s) / x.ciclo_real)`.
4. 2 corridas.

## F10_planeador.xyn

1. Primer error:
   `NO COMPILA: línea 652 · XV02 · «con» pone fecha nueva a «a_mano» con un valor que no se acaba de contar: una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta`
2. En `recontada`, el recuento guardaba la cantidad formada en el recuadro con fecha de hoy pero sin decir que es un conteo medido. La función ya declara `efectos: cuenta`, el anfitrión permite `cuenta: GuardarRecuento` y el comentario dice «la cantidad formada es el conteo nuevo, medido hoy». Es justo el lugar donde se cuenta. **Directo**.
3. Antes: `e con { a_mano: r.cantidad, contado: m.hoy }`. Después: `e con { a_mano: r.cantidad como medido, contado: m.hoy }`.
4. 2 corridas.
