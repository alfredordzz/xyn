# Notas: lo que la guía no me contestó

Herramienta: `calibracion/herramienta.xyn`. Una nota por pregunta, en el orden en que salieron.

## 1. ¿La función de inicio lleva la línea `efectos:`?
- Qué quería: escribir `mundo_inicial` en registro de producción.
- Qué busqué: «Contar y regresar el día» dice: «La función de inicio no declara efectos aunque arme el modelo con un día escrito».
- Qué no quedó claro: lo leí como «no lleva la línea `efectos:`», y «Archivo y registro» dice que en producción toda función declara sus efectos. Las dos frases chocan.
- Cómo lo resolví: probando. Sin la línea sale XE01 («debe declarar sus efectos»). Le puse `efectos: ninguno`. El mensaje sí ayudó; la frase de la guía no. Mejor diría «declara `efectos: ninguno`».

## 2. ¿`Flotante` o `Decimal` en un programa con interfaz?
- Qué quería: elegir el tipo de número.
- Qué busqué: «Tipos básicos» y «Programas con interfaz».
- Qué no quedó claro: la guía dice que `Flotante` «sirve para programas con interfaz», pero no si es obligatorio, y a la vez recomienda `Decimal` para cantidades exactas (una medición de 0.012 mm lo es).
- Cómo lo resolví: adivinando. Usé `# numeros: flotante`, revisé a mano las sumas de mis datos (que 0.012+0.005 dé justo 0.017 en flotante) y usé `casi_igual` en la frontera.

## 3. ¿Cómo se escribe un valor conocido en un campo `o falta`?
- Qué quería: guardar la incertidumbre que llega en el certificado.
- Qué busqué: «Datos que faltan».
- Qué no encontré: solo enseña a escribir `Falta` y a leer con `Hay(s)`. No dice si al guardar un valor conocido se escribe el valor tal cual (`incertidumbre: 0.005 mm`) o `Hay(0.005 mm)`.
- Cómo lo resolví: probando. El valor tal cual compila.

## 4. `<=` con flotantes en la frontera de la regla
- Qué quería: «el error más la incertidumbre no pasa de la tolerancia» (MIC-03: 1 + 1 = 2 µm contra 2 µm).
- Qué busqué: «Funciones de números» (`casi_igual`).
- Qué no encontré: la guía dice que se use `casi_igual` en lugar de `==`, pero nada de `<=`, `<` ni de fronteras con flotantes.
- Cómo lo resolví: rodeándolo. Escribí `total <= tolerancia o casi_igual(total, tolerancia)` y repetí la misma idea en la referencia escrita aparte.

## 5. XO01 sobre `instrumentos` al recibir el certificado (el mensaje no me ayudó)
- Qué quería: leer la tabla del certificado (que devolvía `Lista[Flotante mm reportado]`, vacía para una clave que no existe, como sugiere «Según sobre números y textos») y, con `segun [u] -> ... | otro -> x`, poner la incertidumbre al instrumento.
- Mensaje: «el campo «instrumentos» no tiene marca y recibe un dato reportado: … márcalo en el tipo (escribe «reportado» después del tipo de «instrumentos»), o si de verdad se contó, escribe «... como medido»».
- Qué no encontré: la guía no dice que un registro entero (o una lista de registros) tome un origen, ni cómo marcar un campo `Lista[Instrumento]`. Deduje que el `segun` sobre la lista reportada manchaba todo el registro devuelto, incluso la rama `otro -> x`. Las dos salidas que da el mensaje son malas: marcar `instrumentos` como reportado debilita todo el modelo, y `como medido` sería mentir.
- Cómo lo resolví: rodeándolo. Hice que la tabla devuelva un tipo con casos (`Reporta(Flotante mm reportado) | NoExiste`). Así compila, y el dato reportado queda solo en el campo marcado `reportado`. No sé si es la forma prevista o un hueco: la guía no dice por qué un `segun` sobre un caso no mancha el resultado y uno sobre una lista sí.

- Después: reconstruí esa versión en `calibracion/xo01.xyn` (y la corrida 2 completa en `calibracion/_xo01_v2.xyn`), y las dos compilan sin XO01, con `./xync revisar` y con `./verificar.sh`. No pude repetir el error. El XO01 original salió en la línea 228 de `herramienta.xyn`.

## 6. Tabla por clave: ¿lista vacía o caso propio?
- Qué busqué: «Según sobre números y textos» propone para una clave que no existe «una lista vacía, o un caso propio», como si fueran lo mismo.
- Qué no quedó claro: con datos que no son medidos no son lo mismo (ver la nota 5). Para el error medido de la calibración la lista sí funcionó.
- Cómo lo resolví: lista para la tabla de errores (medidos) y caso propio para la de certificados (reportados).

## 7. ¿Cuántos días lleva vencido, sin usar el dato vencido?
- Qué quería: que el estado VENCIDO diga cuántos días lleva vencido.
- Qué busqué: «Datos que vencen»: en `Vencido(d, dias)`, `dias` es vencido.
- Qué no quedó claro: si al guardar `dias` en el caso `Caducado(Flotante dias)` tenía que marcarlo `vencido` (y si eso arrastra XV05 a `estado_de`), y si una cuenta hecha dentro de la rama `Vencido` con otros campos (`m.hoy - x.calibrado`) queda manchada por la condición, como dice «De dónde viene un número».
- Cómo lo resolví: rodeándolo. Ignoré los datos de la rama (`Vencido(..)`) y calculé `m.hoy - x.calibrado - VIGENCIA` con la fecha, que es medida. Compiló sin aviso; no sé si la condición del `segun ... al` no mancha nunca o si solo no lo revisa.

## 8. ¿Necesita `e como medido` un error que ya es medido?
- Qué quería: calibrar: nuevo error de la tabla del laboratorio (números escritos, o sea medidos) y fecha de hoy.
- Qué busqué: «Contar y regresar el día»: «una fecha nueva necesita un dato nuevo: un conteo (... como medido)».
- Qué no quedó claro: si un dato que ya sale medido de una tabla cuenta como «dato nuevo» sin `como medido`.
- Cómo lo resolví: adivinando. Escribí `error: e como medido, calibrado: m.hoy` (el laboratorio sí lo mide hoy) y no probé sin él.

## 9. ¿Qué origen lleva la tolerancia?
- Qué quería: marcar la tolerancia, que es un dato de diseño del instrumento: nadie la midió ni la reportó.
- Qué busqué: «De dónde viene un número»: solo hay medido, reportado, supuesto y vencido.
- Cómo lo resolví: la dejé sin marca (medida, por omisión). En la pantalla digo «dato del instrumento».

## 10. No hay residuo (módulo) para acomodar las tarjetas en una cuadrícula
- Qué quería: 4 tarjetas por renglón a partir de la posición `k`.
- Qué busqué: «Funciones de números», «Listas».
- Qué no encontré: ningún operador de residuo ni ejemplo de cuadrícula.
- Cómo lo resolví: `fila = piso(k / 4)` y `col = k - 4 * fila`.

## 11. Decimales fijos: la especificación pide «0.020 mm» y la guía dice que no se puede
- Qué busqué: «Lo que no hay»: `texto(0.020)` da «0.02».
- Qué no quedó claro: la guía sí lo contesta, pero no dice qué hacer cuando la especificación muestra ceros a la derecha.
- Cómo lo resolví: acepté «0.02 mm» y usé `redondear(x, 4)` para que la suma en flotante no muestre basura.

## 12. ¿`==` con flotantes sirve para un ancla, o el ancla tiene que ser `casi_igual` por elemento?
- Qué quería: anclar `estado_de` con `[...] == [Apto(0.017 mm), Apto(0.012 mm), ...]`.
- Qué busqué: «Una propiedad no se prueba a sí misma» (dice que un ancla es `==` o `casi_igual`).
- Qué no quedó claro: con números dentro de casos no se puede usar `casi_igual` sin abrir cada caso, y no sé si `todas([casi_igual(a, b) para ...])` cuenta como ancla.
- Cómo lo resolví: revisé a mano que mis sumas den exactas en flotante y usé `==`. No salió XP01, así que contó.

## 13. ¿Los números escritos en las propiedades llevan unidad?
- Qué busqué: «Unidades de medida» dice que las propiedades no la necesitan, y también que el cuerpo de una propiedad se revisa.
- Qué no quedó claro: si comparar `dias_restantes` (días) contra `[59, 9, ...]` sin unidad se revisa o pasa sin revisar.
- Cómo lo resolví: les puse unidad donde la había (`59 dias`, `Caducado(11 dias)`, `0.003 mm`) y la dejé fuera en los conteos (`[3, 1, 1]`).

## 14. `k * 1 mm` en una propiedad compiló, aunque la guía dice que no
- Qué quería: probar que un vencido no usa su error viejo, poniéndole un error cualquiera: `x con { error: k * 1 mm, ... }`.
- Qué busqué: «Unidades de medida» (XU05: multiplicar por un uno con unidad no compila).
- Qué no quedó claro: compiló sin aviso. No sé si las propiedades quedan exentas de XU05 o si XU05 solo mira otros casos. Tampoco sabía si en ese `con` hacía falta repetir `calibrado: x.calibrado`; lo copié del ejemplo del final de «Datos que faltan».
- Cómo lo resolví: lo dejé así, porque compiló y la propiedad atrapa una mutación.

## 15. ¿Qué puede ir en `cuando`?
- Qué quería: que una propiedad solo tome claves que existen: `c: Texto cuando alguna([x.clave == c para x en mundo_inicial().instrumentos])`.
- Qué no encontré: la guía no dice si `cuando` puede llamar funciones de la herramienta. Antes usé `x0: Instrumento` y la propiedad falló porque la clave al azar no existía (el fallo era de mi propiedad, no de la herramienta).
- Cómo lo resolví: probando. Compila y funciona.

## 16. ¿Se le puede unir algo a un `Recorrido`?
- Qué quería: `correr(mundo_inicial(), r ++ [Reiniciar])`.
- Qué busqué: «Un `Recorrido` se usa como una `Lista`».
- Cómo lo resolví: probando. Compila.

## 17. Esta es de la especificación, no de la guía: ¿seleccionar es un «cambio» para Deshacer?
- Cómo lo resolví: decidí que no. Deshacer regresa el reloj y los instrumentos, y no cambia la selección. Seleccionar, o calibrar sin nada seleccionado, no guarda foto.
