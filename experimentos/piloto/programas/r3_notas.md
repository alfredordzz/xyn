# Notas: punto de reorden sin `si` como decisión

Resultado: `modulo.xyn`, 203 líneas, 12 funciones, 12 de 12 propiedades pasan. Dos llamadas a `verificar.sh`. Nada fue imposible.

Los únicos `si` del archivo son filtros de recorrido (`[... para ... en ... si ...]`). Ni siquiera los comentarios usan la palabra para describir una decisión.

## Qué cambió por la restricción

Las reglas del módulo tienen tres clases de decisión, y cada una encontró otra forma:

1. **Decidir por un valor exacto (demanda = 0).** Se volvió un `segun` sobre un número, que la guía permite y que el verificador obliga a cerrar con un nombre final. El nombre final, además, le da nombre a la demanda distinta de cero:

       segun m.demanda
           0 -> COBERTURA_SIN_DEMANDA
           demanda -> posicion(m) / demanda

   Con `si` habría sido `si m.demanda == 0 entonces 999 sino posicion(m) / m.demanda`. Aquí no lo extrañé: la versión con `segun` es igual de corta y protege la división, porque la rama de la división solo existe para la demanda distinta de cero.

2. **Decidir por una etiqueta ya calculada (solo se pide en «Pedir ya»).** Un `segun` sobre el texto del estado:

       segun estado_de(m)
           "Pedir ya" ->
               falta = maximo(m) - posicion(m)
               techo(falta / m.lote) * m.lote
           _ -> 0

   Tampoco lo extrañé. Hasta se lee mejor que `si estado_de(m) == "Pedir ya"`, porque pone la etiqueta como caso.

3. **Decidir por rangos (posición ≤ punto de reorden, ≤ punto + 7 días).** Este fue el rodeo de verdad. La guía dice que para rangos «sigue usando `si`», y `segun` no acepta rangos. Lo resolví con una función auxiliar que convierte la cadena `si / sino si / sino` en datos: una lista de opciones, una lista de condiciones a la par, un recorrido filtrado que deja las que se cumplen, y un `segun` sobre la lista para tomar la primera:

       fn primera(opciones: Lista[Texto], condiciones: Lista[Bool], defecto: Texto) -> Texto
           efectos: ninguno
       =
           cumplen = [opcion para opcion, cumple en opciones, condiciones si cumple]
           segun cumplen
               [] -> defecto
               [opcion, ...resto] -> opcion

   y en `estado_de`:

       primera(["Pedir ya", "Vigilar"],
               [p <= r, p <= r + demanda * DIAS_VIGILAR],
               "Bien")

   Lo escrito con `si` hubiera sido `si p <= r entonces "Pedir ya" sino si p <= r + demanda * 7 entonces "Vigilar" sino "Bien"`.

## Qué se volvió un rodeo, y lo que costó

- **Una función más (`primera`)** que no pide la especificación, solo para tener la decisión escalonada. Es genérica para `Texto`; si hiciera falta para números, habría que escribir otra, porque la guía no describe funciones genéricas.
- **Se separa la opción de su condición.** Con `si`, cada condición va junto a su resultado. Con `primera`, la opción está en una lista y su condición en otra, emparejadas solo por la posición. Si alguien agrega una opción y olvida la condición, el recorrido de dos listas «avanza hasta la lista más corta» y la opción sobrante desaparece en silencio; el verificador no lo detecta.
- **Se evalúan todas las condiciones**, no solo hasta la primera verdadera. Aquí no importa (son comparaciones baratas y sin riesgo), pero con una condición que solo tiene sentido si la anterior falló (por ejemplo una división protegida) el patrón sería peligroso. Por eso el caso demanda = 0 lo separé antes con `segun`, y `primera` solo ve demandas distintas de cero.
- **Orden implícito:** que «Vigilar» signifique «no Pedir ya, y dentro de los 7 días» depende de que `primera` tome la primera opción. Con `si / sino si` ese orden está escrito en la sintaxis; aquí está en la semántica de una función auxiliar.

## Qué no extrañé

- En las **propiedades** no hizo falta ninguna decisión: las reglas se dicen como equivalencias de `Bool` y disyunciones de descarte. Por ejemplo, el estado se prueba con
  `(estado_de(m) == "Pedir ya") == (dem != 0 y inv + tra <= dem * (ent + seg))`
  y «solo se pide en Pedir ya» con `estado_de(m) == "Pedir ya" o cantidad_a_pedir(m) == 0`. Es la forma natural de las propiedades, con o sin restricción.
- En el **resumen** y la **revisión** tampoco: contar por estado es un filtro (`largo([f para f en filas si f.estado == "Vigilar"])`) y ordenar es `por cobertura(m), m.clave`.
- La guía advierte que con flotantes «si un divisor puede ser 0, revísalo antes con un `si`». El `segun` sobre el número hace lo mismo sin `si`.

## Un tropiezo que no vino de la restricción

La primera llamada a `verificar.sh` falló en la propiedad del múltiplo del lote: con `lote = 385.99713569062123`, `techo(x) * lote / lote` no daba exactamente un entero en punto flotante. El error estaba en la propiedad, no en el módulo; la cambié a una tolerancia (`abs(lotes - redondear(lotes, 0)) <= 0.000001`). La segunda llamada pasó las 12.

## Números esperados (calculados a mano y fijados en la propiedad de los doce materiales)

- Pedir ya: RF-101 (250 pzs), RF-102 (200), RF-104 (110), RF-107 (108), RF-111 (130). Vigilar: RF-110, RF-112. Bien: RF-103, RF-105, RF-106, RF-108, RF-109.
- Resumen: 5 / 2 / 5, valor total 120,730 pesos.
- Orden por cobertura: RF-104, RF-110, RF-107, RF-112, RF-101, RF-108, RF-102, RF-105, RF-111, RF-103, RF-109, RF-106.
