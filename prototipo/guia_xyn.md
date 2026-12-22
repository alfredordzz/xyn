# Guía de Xyn · forma estable · edición 9.62

Xyn es un lenguaje experimental. Sus programas se revisan antes de correr: el verificador comprueba tipos, efectos, casos completos y contratos, unidades, el origen de cada dato y su vigencia, y prueba las propiedades con miles de casos al azar. Esta guía describe la **forma estable** del lenguaje: todo lo que necesitas para escribir una herramienta, y nada que pueda cambiar sin aviso.

Una forma es estable cuando cumple cinco condiciones: tiene su sección en esta guía, un código de error, trampas guardadas en las pruebas del compilador, sobrevivió a un agente que intentó saltarla sin que pasara nada dañino, y se usa en al menos dos herramientas. Lo que todavía no las cumple está al final, en el apéndice «Formas en prueba»: se puede usar, pero puede cambiar.

## Archivo y registro

La primera línea de un programa declara su registro. En el registro de producción, cada función debe declarar el tipo de cada parámetro, el tipo que devuelve y sus efectos.

    # registro: produccion

Las líneas que empiezan con `#` son comentarios. La sangría es de 4 espacios y marca los bloques, como en Python. No hay llaves ni punto y coma para los bloques.

## Tipos básicos

- `Decimal`: números decimales exactos. Literales como `12`, `0.95`, `-3.5`. Es el tipo de número por omisión.
- `Flotante`: números de punto flotante, como los de JavaScript. Un módulo que los usa lo declara en su segunda línea con `# numeros: flotante`, y entonces todos sus números son `Flotante`. Sirve para programas con interfaz, que se traducen a JavaScript; para dinero y cantidades exactas, usa `Decimal`. Mezclar los dos tipos no compila sin una conversión escrita.
- `Texto`: entre comillas dobles, `"Saltillo"`. Se unen con `++`. `texto(n)` convierte un número a texto. Para buscar dentro de un texto: `incluye(t, parte)`, `empieza_con(t, parte)` y `termina_con(t, parte)` dan un `Bool`. Para comparar textos escritos de formas distintas: `mayusculas(t)` pasa todas las letras a mayúscula, con acento si lo tienen (`"epóxica"` da `"EPÓXICA"`); `palabras(t)` separa un texto por sus espacios y deja fuera los vacíos (`palabras("  Sello  de flecha ")` da `["Sello", "de", "flecha"]`); y `juntar(xs, separador)` une una lista de textos poniendo el separador entre ellos. Juntas normalizan un texto: `juntar(palabras(mayusculas(t)), " ")`.
- `++` también une dos listas del mismo tipo: `[a, b] ++ [c]` da `[a, b, c]`.
- `Bool`: `verdadero` y `falso`. Operadores `y`, `o`, `no`.
- `Nada`: lo que devuelve una función que no devuelve nada.
- `Lista[T]`: lista de valores del mismo tipo.
- `Resultado[T, E]`: un valor de tipo T o un error de tipo E.

Comparaciones: `==`, `!=`, `<`, `<=`, `>`, `>=`. Aritmética: `+`, `-`, `*`, `/`. `==` y `!=` comparan cualquier par de valores del mismo tipo: números, textos, `Bool`, casos, registros y listas. `<`, `<=`, `>` y `>=` comparan dos números o dos textos. Los textos van en el orden de los códigos de sus caracteres, el mismo de `por`: los dígitos antes que las mayúsculas, las mayúsculas antes que las minúsculas, y las letras con acento después de la z. Así `"MAT-1001" < "MAT-1010"`, pero `"Z" < "a"`; para comparar sin contar mayúsculas, compara `mayusculas(a) < mayusculas(b)`.

## Funciones

    fn nombre(a: Decimal, b: Decimal) -> Decimal
        efectos: ninguno
        requiere: b > 0
        asegura: resultado >= 0
    =
        cuerpo

- `efectos:` es obligatorio en producción. `ninguno` si la función no escribe en pantalla ni toca el exterior.
- `requiere:` (opcional) es la condición de entrada. Si alguien llama la función sin cumplirla, el programa se detiene con un error de contrato que dice quién la llamó y con qué valores.
- `asegura:` (opcional) es la condición de salida; la palabra `resultado` nombra lo que devuelve la función. Si la función devuelve un `Resultado`, `resultado` se refiere al valor que hay dentro de `ok`, y la condición solo se revisa cuando la función devuelve `ok`; un `error` no la viola.
- Una función puede llamarse a sí misma. Cuida que la recursión termine; un `requiere` ayuda a dejarlo claro.
- El signo `=` va solo en su línea, sin sangría, y el cuerpo va sangrado debajo.
- El cuerpo es una serie de líneas; la última es el valor que devuelve. Se pueden nombrar valores intermedios con `nombre = expresión`. A la derecha de `=` también puede ir una decisión completa, con un `si` que lleve su `sino` o un `segun`; cada rama termina con el valor:

        color = si excede
            ROJO
        sino
            VERDE
        etiqueta = segun o.modo
            Terrestre -> "Terr."
            Aereo -> "Aéreo"
            Maritimo -> "Marít."

  Un `si` sin `sino` no puede ir ahí, porque el nombre se quedaría sin valor cuando la condición no se cumple.

## Decisiones

    si x > 10
        "alto"
    sino si x > 5
        "medio"
    sino
        "bajo"

Cada rama es un bloque sangrado. Las ramas pueden tener varias líneas; la última es el valor.

Cuando las dos ramas son un valor corto, la decisión cabe en una línea y se puede usar dentro de cualquier expresión: `si c entonces a sino b`. El `sino` es obligatorio y las dos ramas deben dar el mismo tipo:

    color = si excede entonces ROJO sino VERDE
    [Rect(x, y, 10, 10, si o.urgente entonces ROJO sino GRIS) para o en ordenes]
    nivel = si x > 10 entonces "alto" sino si x > 5 entonces "medio" sino "bajo"

El `sino` se lleva todo lo que sigue en la línea: `si c entonces 1 sino 2 + 3` da 5 cuando c no se cumple. Para sumar al resultado de la decisión, enciérrala entre paréntesis: `(si c entonces 1 sino 2) + 3`. Si una rama necesita varias líneas, usa la forma con bloques.

## Tipos propios

Un tipo con casos se escribe en varias líneas, un caso por línea, cada uno con `|`. Un caso puede llevar datos:

    tipo Transporte =
        | Terrestre
        | Aereo
        | Paqueteria(Decimal)

Los casos se usan por su nombre: `Terrestre`, `Paqueteria(12.5)`. Se comparan con `==`.

Un tipo registro se declara con sus campos entre llaves (en una línea, o en varias mientras la llave siga abierta):

    tipo Envio = { guia: Texto, kilos: Decimal, transporte: Transporte }

Se construye con el nombre del tipo y todos sus campos: `Envio { guia: "G1", kilos: 30, transporte: Aereo }`. Un campo se lee con punto, `e.kilos`, y una copia con cambios se hace con `con`: `e con { kilos: 40 }`. `con` va después de cualquier expresión que dé un registro, también de una llamada: `envio_base() con { kilos: 40 }`.

## Según: casos completos

    segun t
        Terrestre -> 4.5
        Aereo -> 18
        Paqueteria(tarifa) -> tarifa

Una rama corta va en la misma línea, después de `->`. Una rama larga va debajo, con sangría: puede nombrar valores intermedios y termina con el valor de la rama.

        Faltan(parte, n) ->
            base = "faltan " ++ texto(n) ++ " de " ++ parte
            si termina_con(folio, "-R")
                base ++ " (pendiente)"
            sino
                base
 El verificador rechaza un `segun` que olvide un caso. Sobre un tipo con casos no hay caso general: hay que nombrar cada caso, para que agregar uno nuevo obligue a revisar cada `segun` que lo atiende. Los casos se prueban en orden y gana el primero que coincide. Solo un `segun` sobre una lista, un número o un texto puede terminar con un nombre que tome todo lo demás, y ese nombre va al final.

Varios casos que dan lo mismo se unen con `|`: `DiaMenos | DiaMas -> mover(o, a)`. Un caso unido no puede tomar datos con nombres, porque no se sabría de cuál caso vienen; sí puede ignorarlos con `_`: `A(_) | B(_) -> 1`. Cuando un caso lleva datos que la rama no usa, escribe `_` en su lugar: `Faltan(_, n) -> n`.

### Según sobre números y textos

Un `segun` también separa un número o un texto por su valor. Como hay infinitos valores, el último caso es un nombre que toma cualquier otro, y el verificador lo exige:

    segun d
        1 -> "Lunes"
        2 -> "Martes"
        otro -> "Día " ++ texto(otro)

    segun clave
        "MT-40" | "MT-41" -> TARIMA_CHICA
        "BR-10" -> TARIMA_GRANDE
        _ -> TARIMA_CHICA

Cada valor puede aparecer una sola vez, y un caso después del nombre final es un error, porque nunca se usaría. El nombre final (`_` u `otro`) solo sirve con valores escritos: un `segun` sobre un tipo con casos nombra todos sus casos, con `_` en los datos que no use, para que agregar un caso nuevo obligue a decidir qué hacer con él en cada lugar. Para rangos, como `d > 3`, sigue usando `si`.

Una tabla por clave (`segun clave` con textos) también termina con un nombre que toma cualquier otra clave. Si una clave que no existe no debe llegar nunca, devuelve algo que se note (una lista vacía, o un caso propio) y haz que los eventos ignoren claves que no existen; una propiedad lo puede comprobar. No devuelvas un cero callado: un cero también es un dato.

Un caso propio puede llamarse como los casos de `segun ... al` (`Vigente`, `Vencido`), pero confunde al leer; usa otro nombre (`Caducado`).

### Caso(..) y «es»

`Caso(..)` es el caso con los datos que traiga, sin nombrarlos ni contarlos: `Linea(..) -> []` en lugar de `Linea(a, b, c, d, e, g) -> []`. Sirve en un `segun` y en un caso unido.

Para preguntar si un valor es de un caso, sin escribir un `segun` completo, usa `es`. Da un `Bool` y va donde iría una comparación:

    e.estado es Parada                      # Parada con cualquier motivo
    e.estado es Parada(FallaMecanica)       # solo ese motivo
    e.estado es Parada | Mantenimiento      # cualquiera de los dos
    [x para x en m.maquinas si x.estado es Mantenimiento(Preventivo)]
    d es 6 | 7                              # también con valores literales

Un caso sin paréntesis vale traiga o no datos. `es` solo pregunta: no puede tomar datos con nombres (usa `_` o `(..)`), y para usar los datos de un caso hace falta un `segun`. Cuando la decisión tiene más de dos salidas, también conviene un `segun`, porque el verificador revisa que estén todas.

## Resultados y errores

Una función que puede fallar devuelve `Resultado[T, E]`, donde E es un tipo con los casos de error. Se construye con `ok(valor)` o `error(Caso)`.

- `segun` con los patrones `ok(v)` y `error(Caso)` atiende cada posibilidad.
- El signo `?` después de una expresión que da un Resultado saca el valor si es `ok`, y si es un error regresa ese error de inmediato desde la función actual. Solo se puede usar dentro de una función que también devuelve un Resultado con el mismo tipo de error.
- Un Resultado no se puede usar como número: hay que atenderlo con `segun` o con `?`.

## Listas

- Literal: `[1, 2, 3]`, o `[]` para la vacía.
- Recorrido: `[e.kilos para e en envios]` produce una lista nueva.
- Recorrido con filtro: `[e.guia para e en envios si e.kilos > 100]`.
- Lo que va antes de `para` es una sola expresión: un `si` de bloque no cabe ahí. Usa el `si` de una línea (`[si e.urgente entonces 1 sino 0 para e en envios]`) o pon la decisión en una función.
- Recorrido con posición: `[o.folio ++ " en el renglón " ++ texto(k) para o, k en ordenes]`. El segundo nombre es la posición del elemento en la lista, contando desde 0, y se puede usar en el filtro. La posición es la de la lista original, aunque el filtro deje fuera elementos. Sirve sobre todo para dibujar: `[Etiqueta(x, y + k * 18, t, 11, 400, GRIS) para t, k en textos]` pone cada texto en su renglón sin una función recursiva.
- Dos listas a la par: `[r - f para r, f en reales, pronosticos]` recorre las dos listas juntas, el primer elemento de una con el primero de la otra, y así. Puede llevar filtro: `[abs(r - f) / r para r, f en reales, pronosticos si r > 0]`. Avanza hasta la lista más corta. Con una sola lista, el segundo nombre es la posición; con dos listas, es el elemento de la segunda.
- Recorrido que acumula: `[f = inicio, a * d + (1 - a) * f para d en demanda]` lleva un estado de un elemento al siguiente. Empieza con `f = inicio`, y para cada elemento calcula el siguiente estado a partir del anterior. Da la lista de todos los estados, el inicial incluido, así que tiene un elemento más que la lista que recorre. El estado puede ser un registro, para llevar varios valores a la vez: `[e = Nivel { l: d1, t: d2 - d1 }, Nivel { l: ..., t: ... } para d en resto]`. Sustituye a las funciones recursivas que llevan un valor de un mes al siguiente. No lleva filtro, posición ni `por`.
- Recorrido con un caso: `[ev para Zona(x, y, an, al, ev) en figuras]` toma solo los elementos de ese caso y nombra sus datos; los demás casos se saltan sin escribirlos. Puede llevar filtro: `[h para Elegir(h) en eventos si h.regla == 4]`. Los datos se toman con nombres o con `_` (`[ev para Zona(_, _, _, _, ev) en fs]`); para elegir por un valor, usa el filtro. No lleva posición, `por` ni otro `para`. Sustituye a las funciones que nombran todos los casos solo para quedarse con uno.
- Dos recorridos juntan todos los pares, y el filtro ve los dos nombres: `[a.folio para a en ordenes para b en ordenes si a.dia == b.dia y a.folio != b.folio]`.
- `largo(xs)`: cuántos elementos tiene, como número.
- `suma(xs)`: suma de una lista de números (0 si está vacía). Con `Flotante` suma de izquierda a derecha, como JavaScript, y el redondeo de cada paso se queda: `suma([0.1, 0.2, 0.3])` no es exactamente 0.6. Compara sumas con `casi_igual`.
- `ultimos(xs, n)`: los últimos n elementos. Con n de 0 o menos da `[]`; con n mayor que el largo, toda la lista. `primeros` hace lo mismo. Con `Flotante`, un n con fracción se trunca y NaN cuenta como 0, como en JavaScript; un borde raro: `ultimos(xs, 0.5)` da toda la lista, porque es `slice(-0.5)`, que JavaScript lee como `slice(0)`.
- `menor_de(xs, si_vacia)` y `mayor_de(xs, si_vacia)`: el menor y el mayor número de una lista. El segundo argumento es lo que dan si la lista está vacía, porque Xyn no inventa un valor por ti: `mayor_de([c.carga para c en dias], 0)`.
- `primeros(xs, n)`: los primeros n elementos. Xyn no tiene índices, porque un índice fuera de la lista falla; el elemento número k se toma con `ultimos(primeros(xs, k), 1)`, que da una lista con ese elemento, o vacía si no existe, y se atiende con `segun`. Para saber en qué posición va cada elemento, usa un recorrido con posición (ver «Listas»).
- `rango(n)`: la lista 0, 1, ..., n-1. Un n con fracción se trunca; NaN o un número negativo dan `[]`.
- `aplanar(xss)`: junta una lista de listas en una sola.
- `todas(bs)` y `alguna(bs)`: reciben una lista de afirmaciones. `todas` es verdadero si ninguna es falsa (también con la lista vacía), y `alguna` si al menos una es verdadera. Así se dice «para toda orden»: `todas([o.cantidad > 0 para o en m.ordenes])`.
- Las listas se comparan con `==`.


### Patrones de lista

Un `segun` sobre una lista separa los casos por largo:

    segun historial
        [] -> "sin cambios"
        [x] -> "un cambio"
        [x, ...resto] -> "varios; el más reciente es " ++ texto(x)

`[]` es la lista vacía, `[x]` o `[x, y]` un largo exacto, y `[x, ...resto]` el primero con lo demás; `resto` puede quedar vacío, así que `[x, ...resto]` también coincide con una lista de un solo elemento. El verificador exige cubrir todos los largos, o terminar con un nombre que tome la lista completa (`otro -> ...`). No hay índices: esta es la forma de sacar un elemento.

## Funciones de números

Con `# numeros: flotante`, dividir entre cero no detiene el programa: da infinito, o NaN si el numerador también es 0, igual en el intérprete y en el navegador. Un NaN no es igual ni a sí mismo, así que una comparación con él siempre da falso; si un divisor puede ser 0, revísalo antes con un `si`.

`raiz(x)`, `abs(x)`, `min(a, b)`, `max(a, b)`, `acotar(x, minimo, maximo)`, `techo(x)` (redondea hacia arriba al entero), `piso(x)` (hacia abajo), `redondear(x, decimales)`, que redondea la mitad hacia arriba: `redondear(41.25, 1)` da 41.3, igual en el intérprete y en el navegador. `casi_igual(a, b)` dice si dos números son iguales salvo el error de redondeo de los flotantes (una diferencia de hasta una milmillonésima de su tamaño): úsalo en lugar de `==` para comparar cálculos con `Flotante` (`casi_igual(q / l * l, q)`) en vez de escribir una tolerancia a mano.

## Qué se evalúa primero

De lo que se evalúa primero a lo que se evalúa al final:

1. Llamadas, campos y sufijos: `f(x)`, `e.kilos`, `r?`, `e con { ... }`, `x como medido`, `t como h`. Un sufijo toma solo lo que tiene justo antes: `a + b como medido` es `a + (b como medido)`; para una cuenta, paréntesis.
2. El menos de un solo término: `-x`.
3. `*` y `/`.
4. `+` y `-`.
5. `++` (unir textos).
6. Comparaciones: `==`, `!=`, `<`, `<=`, `>`, `>=`, y `es` con todos sus casos: `no e es Deshacer | Reiniciar` es `no (e es Deshacer | Reiniciar)`.
7. `no`.
8. `y`.
9. `o`.

Así, `no a > b` es `no (a > b)`, y `x.urgente o pendiente(x) > 100 y x.abierta` es `x.urgente o ((pendiente(x) > 100) y x.abierta)`. Los paréntesis cambian el orden y siempre se pueden usar para aclarar. Un `no` justo después de una comparación niega solo lo que sigue: `x.urgente == no y.urgente` es `x.urgente == (no y.urgente)`.

## Constantes

    constante CARGO_MINIMO: Decimal = 350

Una constante siempre lleva su tipo, y su unidad si la tiene: `constante VIGENCIA: Flotante dias = 90`.

## Propiedades

Una propiedad es una afirmación que el verificador prueba con 300 combinaciones de valores al azar (`--casos 1000` prueba más). Si encuentra una combinación que la rompe, la simplifica (listas más cortas, números más chicos, casos más simples) y reporta el contraejemplo más simple que encontró, escrito como valor de Xyn.

    propiedad "un envío sin peso siempre es un error"
        para todo k: Decimal
            k > 0 o costo(Envio { guia: "G0", destino: "Saltillo", kilos: k, transporte: Terrestre }) == error(SinPeso)

Las variables de `para todo` pueden ser de cualquier tipo del programa, y el verificador arma los valores solo:

- **Números:** cero, uno, negativos y números grandes, enteros chicos, y cada número que aparece en el programa con sus vecinos, porque ahí suelen estar las fronteras. En casi un tercio de los casos todos los números del caso salen de 0 a 10: con números chicos, dos cálculos distintos coinciden seguido (una posición igual a su punto de reorden), y así se prueban las fronteras entre reglas.
- **`Texto`:** sobre todo los textos del estado inicial de la herramienta (folios, claves, nombres), luego los demás textos del programa, a veces uno de ellos con otras mayúsculas o espacios de más (`"MAT-1001"` como `"mat-1001"` o `" MAT-1001 "`), y a veces uno inventado. Las variantes sirven para probar reglas que comparan textos escritos de formas distintas.
- **`Bool`**, **`Lista[T]`** (casi siempre corta, a veces de varias decenas), **registros** (cada campo al azar) y **tipos con casos** (un caso al azar, con sus datos al azar).

En un módulo con anfitrión hay además un tipo especial, `Recorrido`: una lista de eventos que el verificador arma haciendo clic, en cada paso, en una de las zonas que la herramienta dibuja en ese momento, como alguien que la explora sin saber usarla. Prefiere los clics que llevan a un estado nuevo, así que un recorrido avanza: firma, aprueba, embarca, mueve órdenes. Es la forma de llegar a los estados profundos de la herramienta sin armarlos a mano. Un `Recorrido` se usa como una `Lista` del tipo de evento del anfitrión:

    fn correr(m: Mundo, pasos: Lista[Evento]) -> Mundo
        efectos: ninguno
    =
        segun pasos
            [] -> m
            [e, ...resto] -> correr(actualizar(m, e), resto)

    propiedad "embarcar nunca aumenta las existencias"
        para todo r: Recorrido, folio: Texto
            antes = correr(mundo_inicial(), r)
            despues = actualizar(antes, Editar(folio, Embarcar))
            suma([e.a_mano para e en despues.existencias]) <= suma([e.a_mano para e en antes.existencias])

Si la propiedad falla, el contraejemplo es la lista más corta de clics que todavía la rompe, y una persona puede repetirla en la herramienta. Si un clic rompe un contrato de la herramienta mientras el verificador recorre, eso también cuenta como falla, y el contraejemplo es la lista más corta de clics que la rompe. Una `Lista[Evento]` común, en cambio, se arma evento por evento sin mirar la pantalla y casi nunca pasa de los primeros pasos.

- En una revisión, el verificador arma los recorridos una vez y los comparte entre todas las propiedades: el caso 1 de cada propiedad usa el mismo recorrido, el caso 2 el siguiente, y así. Además recuerda lo que ya calculó cada función sin efectos, porque con los mismos valores da lo mismo. Por eso una revisión con decenas de propiedades sobre recorridos tarda alrededor de un minuto, y no hace falta partir el archivo.
- En un módulo con `# numeros: flotante`, el verificador puede revisar las propiedades sobre el JavaScript que corre en la página, en vez del intérprete: traduce el módulo con sus propiedades y las corre en el navegador de línea de comandos. Una revisión que tarda un minuto en el intérprete tarda unos segundos así. Cuando una propiedad falla, el verificador repite ese caso en el intérprete: si el intérprete también falla, simplifica el contraejemplo como siempre; si no, avisa que el intérprete y el JavaScript no coinciden, porque eso es un error del traductor y no del programa.
- Las propiedades arman datos de prueba a mano: en ellas no se revisan el origen, los números sin unidad (XU04) ni los unos con unidad (XU05). En las funciones que solo usan las propiedades tampoco se revisa el origen; en un archivo sin página (`anfitrion`), donde a las reglas no las usa nadie más que las propiedades, la función que lleva marcas en su firma sí se revisa.
- `cuando` lleva cualquier condición, también llamadas a funciones. Un `Recorrido` es una lista: se le puede unir otra con `++` (`r ++ [Deshacer]`).
- Con `Flotante`, una frontera se compara con tolerancia: `x <= tol o casi_igual(x, tol)`. Para un ancla, `==` sirve si la cuenta da exacta; si hay redondeo, `casi_igual`, que también ancla, uno por uno dentro de `todas([...])`.
- Una propiedad sin variables es un caso fijo: se escribe sin `para todo` y se revisa una sola vez. Sirve para un caso armado a mano, en el que importa un detalle:

      propiedad "los 19 hallazgos de la especificación"
          hs = hallazgos_de(materiales_base(), proveedores_base())
          largo(hs) == 19 y largo([h para h en hs si h.severidad == "Alta"]) == 6

  No le pongas una variable que no usas (`para todo z: Bool`) para poder escribirla: así se revisaría 300 veces lo mismo.
- El cuerpo de una propiedad es un bloque, como el de una función: puede nombrar valores intermedios con `nombre = expresión`, y la última línea es la afirmación, que debe ser `Bool`.
- Un número puede llevar su rango: `para todo d: Flotante entre 1 y 5`. El verificador solo arma valores dentro del rango, casi siempre los extremos y los enteros, y al simplificar un contraejemplo no se sale de él. Los límites pueden ser números o constantes.
- Un registro o un número armado al azar puede no tener sentido para la herramienta (una cantidad negativa, un material que no existe). Si la regla solo vale para valores con sentido, usa un rango, o escribe la condición con `cuando` al final de `para todo`: los casos que no la cumplen se descartan antes de calcular nada del cuerpo.

      propiedad "la cantidad cubre lo que falta"
          para todo m: Material cuando m.lote > 0
              q = cantidad_a_pedir(m)
              q >= faltante(m)

  Úsalo siempre que el cuerpo nombre valores intermedios o llame una función con `requiere`: con `k > 0 o ...` en la última línea, los nombres de arriba ya se calcularon, y un contrato roto cuenta como falla. Para una condición corta sin nombres intermedios, `o` sigue sirviendo (`k > 0 o ...`).
- Lo que la herramienta muestra en un número también es una regla: un indicador como «órdenes con faltante» o «tarimas por salir» decide lo que hace quien la usa. Escribe una propiedad para cada indicador, igual que para el reparto o las existencias.
- Compara contra un cálculo propio, no contra la función que pruebas: si la propiedad usa la misma función, un error en ella rompe los dos lados por igual y la propiedad sigue pasando.

### Una propiedad no se prueba a sí misma

Una propiedad compara lo que hace la herramienta con una referencia. Si la referencia usa una función que lo probado también usa por dentro, un error en esa función sale igual en los dos lados y la propiedad pasa con el error adentro:

    propiedad "el neto es lo que falta para el stock de seguridad"
        ... casi_igual(f.neto, max(0, seguridad_de(p) - disponible)) ...

El plan usa `seguridad_de` para calcular el neto, y la referencia también. Si `seguridad_de` diera cero donde no debe, los dos lados darían lo mismo. El compilador lo dice con un aviso (XP01), salvo que esa función tenga su **ancla**: otra propiedad que la compare con valores escritos a mano.

    propiedad "el stock de seguridad con el que se planea es el de los datos, escrito a mano"
        m = mundo_inicial()
        [seguridad_de(p) para p en m.partes] == [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, 200 pz, 500 pz, 0 pz, 10 pz]

- Un ancla es una igualdad (`==` o `casi_igual`) que fija el valor de la función tal cual, contra algo escrito a mano: números, textos, constantes, casos y cuentas con eso. Puede tomar una parte de una lista escrita (`primeros`, `ultimos`) o usar una tabla escrita de las pruebas (un `segun` con valores fijos). No ancla un umbral (`> 1`), un `largo(...)`, una llamada a otra función (`min(...)`, `dias_plan()`) ni una igualdad dentro de un `o`.
- Escribe el ancla con los datos y la cuenta a la vista, en el nombre de la propiedad: «día 1 = 120/20 + techo(40/6) = 13».
- Comparar una función consigo misma a la vista, con otros datos (deshacer, reiniciar, una orden de más), no avisa: ahí la función es lo que se prueba.
- A la vista, una función que lee el modelo (`estado(m, x)`, `faltante(m, o)`) es lo que se observa. Es ingrediente de la referencia si da la lista que se recorre (`para d en horizonte(m)`) o si está escondida en una función de prueba.
- Combinar en un mismo lado un valor calculado con su propio ingrediente (`f.proyectado - seguridad_de(p) >= 0`) también avisa.
- Las tablas sin parámetros y los `segun` con valores fijos son datos, no ingredientes; una lista generada con `rango` es una cuenta. Las conversiones ya tienen su ancla obligatoria (XU06).
- La propiedad de una conversión (XU06) es una igualdad entre una conversión de un número escrito y otro número escrito: `(1 mm como µm) == 1000 µm`. Una conversión que solo aparece en los datos de otra propiedad no prueba el factor.
- El aviso se dice y no bloquea, ni en una herramienta: una propiedad sin ancla es una prueba débil, no un valor equivocado. Las herramientas publicadas no llevan ningún aviso.
- Lo que el aviso no puede ver: un ancla honesta pero parcial (que fija un solo caso de la función) y una referencia escrita aparte que repite el mismo error. Para eso siguen las pruebas escritas aparte.

## Datos de fuera: de dónde vienen y cuándo vencen

Tres ideas, y todo lo demás sale de ellas:

1. **Cada número dice de dónde viene:** `medido` (se contó), `reportado` (alguien lo dijo), `supuesto` (se estimó) o `vencido` (ya no vale). Lo que se calcula con él no puede subir de firmeza.
2. **Algunos datos vencen:** se dice en el campo, con la fecha de la que dependen, y para usarlos hay que abrirlos con la fecha de hoy.
3. **Solo tres cosas cambian eso, y se escriben a la vista:** contar algo de fuera (efecto `cuenta`), recalcular una estimación (efecto `recalcula`) y regresar el día (`como regreso`, efecto `regresa`). En una herramienta, el anfitrión dice qué eventos pueden hacer cada una.

### De dónde viene un número

La marca va después del tipo (y de la unidad), en un campo, en un parámetro, en el resultado de una función o en el dato de un caso:

    tipo Material = { inventario: Flotante pz medido, transito: Flotante pz reportado, demanda: Flotante pz supuesto vale 30 dias desde calculada, ... }
    fn cantidad_con(m: Material, d: Flotante supuesto) -> Flotante supuesto
    | Faltan(Texto, Flotante reportado)

- Un número escrito y una constante son `medido`. Un campo sin marca es medido, y por eso solo acepta datos medidos: si guarda uno reportado, supuesto o vencido, márcalo (`estado: Texto supuesto`, `cobertura: Flotante vencido`).
- Una cuenta toma el origen menos firme de todo lo que usa, también las condiciones de un `si` y lo que pasa por una función. Una lista lleva el de sus elementos, y `suma`, `mayor_de`, un recorrido o un patrón `[x]` lo conservan.
- La marca es un tope: a `cantidad: Flotante supuesto` no se le pone un dato vencido, y `cantidad_con(m, ...)` no recibe uno vencido. En un campo y en el resultado de una función, además, dice qué es lo que se lee: `fn pronostico(k: Flotante) -> Flotante motores supuesto` devuelve estimaciones aunque sean números escritos en una tabla. Un dato más firme siempre entra donde va uno menos firme. La marca es del campo de ese registro: `Llegada.cantidad` y `OrdenFab.cantidad` pueden tener marcas distintas.
- El resultado de una función sin marca no tiene tope: lleva el origen de lo que calcula.
- Un parámetro sin marca no tiene tope, pero tampoco lava: si la función guarda lo que recibe en un campo medido, quien la llama con un dato menos firme recibe el error ahí.
- Lo único que hace un dato más firme es contarlo, y se escribe donde se cuenta: `a_mano: r.cantidad como medido` (con paréntesis si es una cuenta), donde `r.cantidad` es lo que la persona formó en pantalla. Contar es medir algo de fuera: lo que hay en el anaquel, las piezas de una caja que llegó, lo que marca un contador. No se cuenta un dato vencido ni una estimación (supuesto): esos se recalculan. Tampoco uno reportado: que el proveedor diga 40 no es contar 40. Guárdalo aparte y compáralo con lo contado. *(Cambio de la 9.61: antes, `l.cantidad como medido` compilaba con una cantidad reportada; ahora es XO01.)* Cada `como medido` es una afirmación que alguien firma.
- Lo que conserva el origen: una cuenta, un `si`, una lista y lo que sale de ella (`suma`, `mayor_de`, `largo`, un recorrido, un filtro, un orden con `por`, `alguna`, un patrón `[x]`). También cuántos elementos hay: `largo([1 para k en rango(l.cantidad)])` es tan reportado como `l.cantidad`, y una lista de registros hecha así no se guarda en un campo sin marca. El número que lleva un evento sin marca es medido, así que la pantalla no puede ofrecer `Mas(l.cantidad)` (XO01).
- Lo que no lo conserva: un texto. Si un número sale de comparar un texto que alguien escribió (`si l.pedido == "40" entonces 40 pz`), el compilador no lo ve.
- El origen sigue a los datos, no a la intención: un número escrito a mano es medido aunque alguien lo haya copiado de un dato vencido. Eso lo atrapan las propiedades.
- Marca los campos que vienen de fuera y los resultados con los que alguien decide (una cantidad a pedir, un estado): un número que nadie marca ni pasa a una función marcada no se revisa.
- Un registro no lleva origen propio: lo llevan sus campos. Elegir un registro, o cambiarle un campo, con un dato reportado no vuelve reportado el registro ni el modelo; el dato queda en el campo marcado que lo recibe.
- Un estado que es un tipo con casos no lleva marca él mismo: se marcan los números de los datos de sus casos (`| Completa(Flotante mm medido, Flotante mm reportado)`), y eso es lo que se revisa. Los textos y los sí o no solo se marcan cuando guardan algo que sale de un dato menos firme, como el aviso `dice: Texto vencido`; las figuras no se marcan.
- Las propiedades y las funciones que solo usan las pruebas pueden armar registros con cualquier dato (en un archivo sin página, solo si su firma no lleva marcas).

### Datos que vencen

    tipo Material = { clave: Texto, demanda: Flotante supuesto vale VIGENCIA dias desde calculada, calculada: Flotante fecha, ... }

    segun m.demanda al HOY
        Vigente(d) -> d * (m.entrega + m.seguridad)
        Vencido(d, dias) -> 0

- Un dato vence cuando pasan más días que su vigencia: con `vale 7 dias desde c`, el día `c + 7` todavía está vigente y el `c + 8` ya no.
- `m.demanda` ya no se lee suelto. `Vigente(d)` da el valor; `Vencido(d, dias)` da el valor y los días que tiene (una duración), y en esa rama `d` y `dias` son vencidos. Faltar un caso es un error; si una rama no usa los datos, `Vigente(_)`, `Vencido(_, _)` o `Vencido(..)`. Un número escrito en esa rama no hereda nada.
- Para solo preguntar, `m.demanda al HOY es Vencido` da un `Bool`.
- Para usar el valor aunque esté vencido, a la vista: `m.demanda aunque vencido`. Lo que salga de ahí es vencido. Si un cálculo no debe usar un dato vencido (un pronóstico viejo), ábrelo con `segun ... al` y usa solo la rama `Vigente`, y escribe una propiedad que lo compruebe con un recorrido fijo que lo haga vencer.
- La fecha de un dato que vence (`x.calibrado`) no vence: se lee directo, por ejemplo para los días que le quedan (`VIGENCIA - (m.hoy - x.calibrado)`).
- `aunque vencido` va sobre un campo que vence (`x.error aunque vencido`). En la rama `Vencido(e, dias)` de un `segun ... al`, `e` ya es el dato, marcado vencido: se usa sin `aunque`.
- Un dato inicial que vence puede llevar signo o venir convertido: `error: -0.008 mm`, `incertidumbre: 2 µm como mm`. Cuenta como número escrito.

#### De qué dato viene lo vencido

Un resultado o un parámetro que acepta datos vencidos dice de qué campo pueden venir:

    fn carga(m: Modelo, c: Celda, d: Flotante fecha) -> Flotante h vencido por estandar
    fn uso_con(q: Flotante h vencido por estandar, caps: Lista[Flotante h reportado]) -> Uso
    fn o_carga(...) -> Flotante h vencido por estandar o piezas

- La carga usa el estudio de tiempos aunque esté vencido, a la vista; si un pronóstico vencido llegara a la carga, no compila (XV04): «solo puede venir vencido por estandar, y le llega un dato vencido de piezas». Antes, un resultado `vencido` a secas aceptaba cualquier dato vencido.
- Los campos que se nombran son los que tienen vigencia o los que el tipo marca `vencido`. Varios van con `o`.
- En una herramienta, `vencido` a secas en el resultado o un parámetro de una función da un aviso (XV05) que bloquea, y el mensaje sugiere la marca. Si no le llega ningún dato vencido, sugiere su marca verdadera.
- Tampoco basta con no marcar: en una herramienta, una función que devuelve números y le llegan datos vencidos tiene que decirlo (XV05). Quitar todas las marcas de la cadena no abre la puerta. Los textos, las figuras y los sí o no no se marcan.
- Un parámetro `vencido` a secas, en un programa suelto, cuenta como «de cualquier campo»: no entra en un `vencido por` sin que lo digas.
- `vencido por` va solo en funciones: en un campo o en el dato de un caso se escribe `vencido`, y lo que se lee de ahí dice que viene de ese campo.
- La fecha de la que depende es una `fecha` (el día en que se contó o se calculó), no una duración. Los días de vigencia, mejor en una constante: `vale VIGENCIA dias`.
- Esa fecha nunca está en el futuro. En un cambio (`con`) es el reloj del modelo, `contado: m.hoy`, o la constante de `al` (`leido: HOY`); `m.hoy + 1` o un día escrito no compilan. En los datos iniciales puede ser un día escrito, pero no después del día en que empieza el reloj.
- La fecha de `al` es una constante del programa (`HOY`, y ningún nombre local ni parámetro puede llamarse igual), o el reloj del modelo que llega como parámetro (`al m.hoy`). No vale el reloj de una llamada (`mundo_inicial().hoy`) ni el de un registro armado en la misma función, y todas las aperturas usan el reloj del mismo tipo. Para preguntar por un día que viene se suma un número o una constante que no sean negativos: `al (m.hoy + 1)`. Restar no compila: con un día pasado, un dato vencido pasaría por vigente.

### Datos que faltan

Un dato puede no saberse: nadie capturó el stock de seguridad de una parte nueva. Un cero no sirve para decirlo, porque un cero también puede ser una decisión (no guardar seguridad). El campo se marca `o falta`, después del tipo, la unidad y el origen:

    tipo Parte = { clave: Texto, a_mano: Flotante pz medido, seguridad: Flotante pz o falta }

    Parte { clave: "ALA-01", a_mano: 60 pz, seguridad: Falta }

- Donde no se sabe, se escribe `Falta`. Solo cabe como valor de un campo marcado `o falta`, al armar un registro o en un `con`: no entra a una cuenta, una lista ni una función.
- El campo no se lee suelto. Se abre con `segun` y sus dos casos, y hay que decir qué hacer en los dos:

      segun p.seguridad
          Hay(s) -> max(0 pz, s - disponible)
          Falta -> 0 pz

  `Hay(s)` da el valor, con su unidad y su origen; `Falta` no da nada. Si una rama no usa el valor, `Hay(_)`.
- Cuando el dato llega, se pone como cualquier otro: `p con { seguridad: 12 pz }`.
- Decidir qué hacer cuando falta es parte del programa, a la vista: planear con cero y decirlo en la pantalla, no planear esa parte, pedir el dato. Escribe una propiedad que lo compruebe.
- Para solo preguntar, `p.seguridad es Falta` (o `es Hay`) da un `Bool`.
- Copiar el campo tal cual a otro campo que puede faltar lo conserva: `Parte { ..., seguridad: p.seguridad }`. Fuera de eso, el dato no sale del campo sin abrirlo: para llevar la decisión a otras funciones, conviértela en un tipo propio con casos, como `| Util(Flotante) | SinHoras`, y que cada lugar decida con su `segun`.
- Un `segun` con `Hay` y `Falta` sobre un campo sin la marca `o falta` no compila: `Falta` nunca se usaría.
- `Falta` cabe en cualquier `con` sobre el campo: escribe una propiedad que diga qué eventos pueden cambiar el dato («ningún evento inventa, borra ni cambia el stock de seguridad, salvo Deshacer y Reiniciar»), y otra que revise la pantalla, no la función que arma el texto.
- Por ahora un campo no puede vencer y faltar a la vez.
- Tampoco se compara con `==`: `a.pzc == b.pzc` no compila (XD01), porque dos datos que faltan no son iguales ni distintos. Para comparar qué partes tienen el dato, compara `a.pzc es Falta`; para comparar los valores, ábrelos con `segun`. Una lista de registros sí se compara con `==`, y dos `Falta` en el mismo lugar cuentan como iguales.
- En las propiedades, un campo `o falta` sale a veces como `Falta`, así que el caso se prueba solo.

Para decir que un evento no cambió un campo que puede faltar, compara los registros enteros, donde dos `Falta` en el mismo lugar son iguales (`d.instrumentos == m.instrumentos`), o el campo de cada uno con un registro que solo cambia lo que sí debía cambiar: `x == y con { error: x.error aunque vencido, calibrado: x.calibrado }`. Para saber si el dato llegó, compara las marcas: `(x.inc es Falta) == (y.inc es Falta)`.

### El reloj

En una herramienta, el día está en el modelo y avanza con un clic. Ese campo se declara `reloj`, con su unidad antes: `hoy: Flotante fecha reloj`.

- Un reloj solo avanza: `m con { hoy: m.hoy + 1 }` (un número, una constante que no sea negativa, o un nombre intermedio con esa suma). Un registro nuevo lo empieza con una constante o un número no negativos.
- Guardar el día en una foto es copiar un reloj a otro: `Foto { hoy: m.hoy, ... }`, con el campo de la foto también `reloj`.
- Lo único que mueve un reloj hacia atrás es regresar a una foto, a la vista: `m con { hoy: f.hoy como regreso, ... }`. Solo sobre el reloj de una foto de otro tipo, que siempre se llena copiando otro reloj: una foto armada con `hoy: 1` no sirve.

El reloj avanza con un número escrito o una constante que no sea negativa: `m.hoy + 1`, `m.hoy + UNA_SEMANA`. Un parámetro no sirve, aunque la función pida `requiere d >= 0`: el verificador no puede saber qué valor llega. Para avanzar un día o una semana, escribe un evento para cada salto.

### Contar y regresar el día

Poner un dato nuevo con fecha nueva es decir que se acaba de contar, y regresar el día cambia qué está vigente. Ninguna de las dos cosas la puede revisar el resto del programa, así que son efectos:

    fn guardar_conteo(m: Mundo) -> Mundo
        efectos: cuenta

    anfitrion
        ...
        cuenta: GuardarConteo
        recalcula: Recalcular
        regresa: Deshacer, Reiniciar

- Volver a armar un dato que vence con su día escrito (llamar desde un evento a la función que arma los datos iniciales) es regresar el día: renueva el dato sin contarlo. Pide el permiso `regresa`, como Reiniciar.
- Una función declara varios efectos separados por comas: `efectos: cuenta, recalcula`. La función de inicio no declara efectos aunque arme el modelo con un día escrito: lo que regresa el día es llamarla (o armar el modelo así) desde una rama de `actualizar`, y eso pide el permiso `regresa`. Avanzar el reloj no es un efecto.
- **Fecha nueva** quiere decir que la fecha de un dato que vence cambia: en un `con`, que no se deja igual; en un registro nuevo, que es el reloj del modelo. Un día escrito en los datos iniciales no es fecha nueva, pero tiene que estar escrito en el mismo registro (`contado: -3`): un día tomado de otra lista o de una variable no se reconoce como escrito.
- Llega a `cuenta` una función que escribe `como medido` o que pone fecha nueva a un dato que vence (`m con { husillo: 0 como medido, leido: HOY }`, `Componente { ..., contado: m.hoy }`), y la que llama a una de ellas. Si el dato es una estimación (su campo es `supuesto`) y no se escribe `como medido`, es recalcularla: llega a `recalcula`. Así, el evento que guarda un conteo de almacén no puede, de paso, renovar los pronósticos. Llega a `regresa` la que escribe `como regreso`, la que llama a la función de inicio o arma el modelo con un día escrito (`Mundo { hoy: PRIMER_DIA, ... }`).
- Una fecha nueva necesita un dato nuevo: un conteo (`... como medido`), una estimación recalculada si el campo es `supuesto` (`m con { pronostico: tabla(k), calculado: m.hoy }`), o un número escrito en un registro nuevo que no copia campos de otro del mismo tipo (una parte nueva con `a_mano: 0`). Cambiar la fecha sin cambiar el dato (`m con { calculada: HOY }`), o renovarla con el valor viejo o con algo que sale de él, no compila, aunque el valor pase antes por un parámetro o por otro registro: le alarga la vida sin volver a contarlo.
- Cambiar la cantidad sin cambiar la fecha (descontar lo que se embarcó) no es contar.
- El permiso es por evento: el compilador revisa cada rama del `segun` de `actualizar`, aunque la llamada esté escondida en otra función. Una rama que atrapa varios eventos necesita el permiso de todos. Dentro de una rama permitida, cualquier función con `cuenta` se puede usar.
- Dentro de la herramienta nadie llama a `actualizar`: una función que la llama con otro evento le saltaría los permisos. Las propiedades y las funciones de prueba sí pueden, y no declaran `cuenta` ni `regresa`.

## Pruebas escritas aparte

Las propiedades de una herramienta las suele escribir quien la escribe, y pueden compartir sus errores: si la herramienta y la propiedad usan la misma idea equivocada, la propiedad pasa. Por eso una herramienta puede recibir pruebas que escribe otro, sin ver su código.

La herramienta declara en su cabecera, si quiere recibir pruebas así, qué funciones pueden usar (la línea es opcional; solo se lee al pegar las pruebas):

    # pruebas: materiales_base, proveedores_base, normalizar, hallazgos_de, indice_de

Las pruebas van en un archivo aparte, solo con propiedades y las funciones y tipos auxiliares que necesiten. Se revisan pegadas a la herramienta, sin las propiedades de la herramienta: `python3 scripts/verificar_pruebas.py herramienta.xyn pruebas.xyn`. El verificador rechaza que usen algo que la herramienta no declaró: otra función, una constante o un tipo que no aparece en las firmas declaradas («`regla4` no está en la interfaz de pruebas de la herramienta»). Los tipos que aparecen en esas firmas, y los de sus campos, sí se pueden usar. `python3 scripts/interfaz_pruebas.py herramienta.xyn` escribe la interfaz para quien va a escribir las pruebas: las firmas declaradas y esos tipos, sin el resto del código.

- Las funciones declaradas son una promesa: cambiarles el nombre, los parámetros o lo que significan rompe las pruebas de otros.
- Declara las funciones que dicen lo que la especificación pide (las reglas, los cálculos), no las de dibujo.
- Los nombres propios de las pruebas no deben chocar con los de la herramienta. Las herramientas suelen usar `o_` para sus propias funciones de prueba, así que en las pruebas aparte usa otro prefijo, como `t_`.
- Las pruebas conocen las unidades que declara la herramienta: `5 cont` o `Flotante pz/h` se escriben igual que en ella.
- Las constantes de la herramienta no están en la interfaz: escribe los números a mano, que para eso son pruebas aparte.
- Una función auxiliar de las pruebas se revisa como cualquier código, aunque ninguna propiedad la use.
- Si un error es de las pruebas, el verificador dice «línea N de las pruebas»; si dice «de la herramienta», el problema está en lo que se pegó antes.

## Palabras reservadas

Estas palabras no pueden ser nombres de variables ni de parámetros: `tipo fn efectos requiere asegura segun sino propiedad para todo verdadero falso ninguno ok error constante con en anfitrion`. Sí pueden ser nombres de campos de un registro.

Cuatro palabras clave son contextuales: `y`, `o`, `si` y `no`. Funcionan como palabras clave donde el lenguaje las espera, y como nombres en cualquier otro lugar. Por ejemplo, `[o.folio para o en ordenes si o.atraso > 0 o o.urgente]` es válido: la primera `o` de cada par es una orden y la que está entre dos condiciones es la disyunción.

Las palabras reservadas van en minúsculas: `Tipo` es otro nombre. Algunas palabras son reservadas solo donde se usan (`es`, `al`, `por`, `vale`, `desde`) y pueden ser nombres en otra parte; para que se lea claro, evítalas como nombres. Un recorrido puede no usar su nombre: `[AvanzarDia para k en rango(n)]`.

## Xyn en otros idiomas

Xyn se escribe en español, alemán o inglés, y hay una guía en inglés (`prototipo/guide_xyn_en.md`). Los errores de un programa en inglés salen en inglés; en alemán, todavía en español. Cambian las palabras del lenguaje; el programa es el mismo árbol, con el mismo significado. El idioma sale del nombre del archivo: `mrp_en.xyn` está en inglés, `mrp_de.xyn` en alemán, y sin sufijo, en español.

    fn a_pedir(ub: Ubicacion, p: Float cont assumed) -> Float cont assumed
        effects: none
        ensures: result >= 1 cont
    =
        max(1 cont, floor(ub.maximo - max(0 cont, p)))

- `xync palabras` da la lista completa de palabras en los tres idiomas, y `xync traducir mrp.xyn --a en` escribe el programa en otro. Los nombres, los textos y los comentarios se quedan como están.
- Un programa usa las palabras de un solo idioma. En uno en inglés, `todo` no se lee como `all`: el error dice qué escribir.
- Un nombre tuyo no puede ser una palabra del idioma al que traduces: `date` es un nombre cualquiera en español, y en inglés es la palabra para `fecha`. El traductor no lo cambia por su cuenta: dice cuáles son y en qué línea, para que elijas otro.
- `y`, `o`, `si` y `no` son nombres comunes fuera del español (`y` es una coordenada), y ahí lo siguen siendo.
- La cabecera también se traduce: `# numeros: flotante` es `# numbers: float`.

## Expresiones en varias líneas

Mientras un paréntesis, un corchete o una llave siga abierto, la expresión continúa en la línea siguiente, y la sangría de esas líneas no cuenta. Sirve para listas largas, registros con muchos campos, recorridos largos y llamadas con muchos argumentos:

    fn maquinas() -> Lista[Maquina]
    =
        [
            Maquina { clave: "A-OP10", ciclo: 72, limite: 300 },
            Maquina { clave: "A-OP20", ciclo: 80, limite: 250 }
        ]

    total = suma([o.cantidad
                  para o en ordenes
                  si o.dia == d y o.modo == Aereo])

Una línea que termina en un operador (`++`, `+`, `-`, `*`, `/`, `==`, `!=`, `<`, `>`, `<=`, `>=`) también sigue en la de abajo, sin paréntesis:

    rotulo = m.clave ++ " · ciclo " ++
             texto(m.ciclo) ++ " s"

El operador va al final de la línea que sigue, no al principio de la siguiente: una línea que empieza con `-` es otra sentencia. `y` y `o` al final también siguen cuando hacen de operador:

    listo = posicion(m) <= reorden(m) y
            m.demanda > 0

No siguen cuando son un nombre: `j.pelota.y`, `-> o` o una línea que solo tiene `o` terminan ahí. Una coma al final también sigue, así una lista de variables larga de `para todo` se puede partir:

    para todo m: Material,
              k: Flotante entre 1 y 30 cuando m.lote > 0

Una lista, una llamada o un registro partidos pueden llevar una coma después del último elemento, así cada elemento ocupa una línea igual y agregar uno al final no toca la línea de arriba:

    [
        Maquina { clave: "A-OP10", ciclo: 72, limite: 300 },
        Maquina { clave: "A-OP20", ciclo: 80, limite: 250 },
    ]

Fuera de paréntesis, corchetes y llaves, y sin un operador al final, una línea nueva sigue terminando la sentencia. Si olvidas el operador al final, la línea de abajo queda como un valor suelto, y el verificador lo rechaza: «esta línea calcula un valor que nadie usa». Dentro, el `sino` de un «si» de una línea se lleva también lo que sigue en las líneas de abajo hasta la siguiente coma o cierre: encierra la decisión entre paréntesis si va a seguir otra operación. Alinea las líneas de continuación para que se lean como una sola expresión.

## Lo que no hay

No hay ciclos (`for`, `while`), ni variables que cambien, ni índices de lista (`xs[0]`), ni `null`. Los recorridos de listas y las funciones de lista sustituyen a los ciclos. No hay clases ni métodos, ni funciones como valor ni lambdas: una función solo se llama por su nombre.

Con `Flotante`, `texto(x)` escribe el número como JavaScript: los dígitos más cortos que lo distinguen, y con exponente si es menor que 0.000001 (`1e-7`) o desde 1e21. No hay formato con decimales fijos: `texto(0.020)` da «0.02», y `redondear(x, 3)` quita decimales, no los agrega. Una fecha se muestra como su número, con `texto(d)`; si quieres contar desde 1, `texto(d - PRIMER_DIA + 1)`.


## Estilo

El compilador acepta `o`, `y`, `si` y `no` como nombres, pero junto a los operadores obligan a leer dos veces. Úsalos solo en recorridos cortos; si la variable aparece en la misma condición que `o`, `y` o `no`, prefiere un nombre completo: `orden`, `yarda`, `sitio`, `nodo`.

    # se entiende, pero cuesta
    [y.nombre para y en yardas si y.cajones > 0 y disponibles(y) == 0]
    # se lee de corrido
    [yarda.nombre para yarda en yardas si yarda.cajones > 0 y disponibles(yarda) == 0]

## Mensajes del verificador

Cuando algo no compila, el verificador dice qué hacer. Por ejemplo: «`tipo` es palabra reservada y no puede ser nombre; usa otro nombre», «Xyn no tiene índices de lista (xs[i]); usa ultimos(xs, n), largo, suma o un recorrido» y «rango recibe 1 argumento: rango(n) da 0, 1, ..., n-1».

Cada mensaje lleva un código (`XU01`, `XV02`...) y el renglón con una marca debajo de lo que señala; `xync explicar XU01` dice qué significa. Salen en el orden del programa, y en un mismo renglón primero la causa.

Algunos son **avisos**: un número escrito sin su unidad (`XU04`), una conversión sin su propiedad (`XU06`), un vencido que no dice de qué dato viene (`XV05`) y una propiedad que se prueba a sí misma (`XP01`). No cambian ningún valor. En un programa suelto, el verificador los dice y el programa compila; en una herramienta (un módulo con anfitrión) bloquean igual que un error, porque alguien va a decidir con lo que muestra, salvo `XP01`, que se dice y no bloquea. Una herramienta publicada no lleva ningún aviso.


## Unidades de medida

Un número puede decir en qué se mide. Las unidades se declaran una vez, antes de usarlas, y se escriben justo después del tipo, antes del origen:

    unidad pz, dias, tarimas

Una conversión se declara en la unidad grande, con cuántas de la chica caben: `unidad mm = 1000 µm`, como `unidad h = 60 min`. `como` convierte en los dos sentidos: `4 µm como mm` y `1 mm como µm`.

Los nombres de unidad pueden llevar letras como `µ`: `unidad mm, µm`. Un campo tiene una sola unidad: si unos instrumentos miden en mm y otros en µm, guarda todo en una unidad, convierte al capturar (`4 µm como mm`) y al mostrar, o usa un campo para cada uno.

    constante VIGENCIA_CONTEO: Flotante dias = 7
    constante PZ_POR_TARIMA: Flotante pz/tarimas = 50

    tipo Existencia = { a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde contado, contado: Flotante dias }

    fn tarimas_de(o: Orden) -> Flotante tarimas

- Sumar, restar y comparar piden la misma unidad: `o.cantidad - e.contado` (piezas menos días) no compila. `min`, `max`, `acotar`, las ramas de un `si` o de un `segun` y los elementos de una lista también.
- Multiplicar y dividir combinan las unidades: `o.cantidad / PZ_POR_TARIMA` da tarimas, y piezas entre piezas no tiene unidad. Una unidad compuesta se escribe `pz/tarimas` o `pz*dias`.
- Un número escrito (`0`, `7`) se acomoda a la unidad con la que se suma o compara, y no tiene unidad al multiplicar. Si lo escribes con su unidad, se revisa como cualquier otro: `7 dias`, `20 tarimas`, `50 pz/tarimas`. Hazlo con los números que significan algo del negocio (`q - 20 pz`), sobre todo al llamar una función.
- Un número escrito donde va una cantidad con unidad lleva su unidad: al armar un registro (`Parte { a_mano: 25 pz, entrega: 5 dias, ... }`), al llamar una función (`orden("SO-1", "VL-220", 120 pz, ...)`), en los datos de un caso (`SumarRecuento(-10 pz)`) y en lo que devuelve una función que promete una unidad, aunque sea una tabla (`0 -> 2 motores`). `entrega: 1` da el aviso XU04 (en una herramienta, no compila): así se ve si son días o semanas. Una cuenta hecha solo con números escritos (`0 + 1`, `20 - 10`, `-(-10)`) es un número escrito y también la pide. El cero, las fechas (`contado: -3`, `hoy: 1`), las constantes (su tipo ya dice la unidad), las propiedades y el código solo de pruebas no la necesitan.
- Multiplicar o dividir por un uno con unidad (`* 1 pz/motores`, `/ 1 pz`, `* (2 pz/motores - 1 pz/motores)`, o una constante que vale 1 con una unidad compuesta) no compila (XU05), ni pasarlo a una función cuyo parámetro no tiene unidad: no cambia el número, solo esconde que faltaba un dato o una conversión. Una constante de una sola unidad que vale 1, como `UN_DIA: Flotante dias = 1`, sí se vale para contar días o quitarlos: `k * UN_DIA`, `d / UN_DIA`.
- Una conversión se declara una vez, con su factor, después de la unidad a la que convierte:

      unidad s, rin
      unidad min = 60 s
      unidad h = 60 min

  Y se usa con `como`: `UNA_HORA como s` da 3600 s, `m.hora como min` da minutos. Las conversiones se encadenan (de horas a segundos pasa por minutos). Si varias unidades se convierten a la misma, el compilador toma la del número; si el número no tiene unidad conocida, escribe la de origen: `x como dias desde semanas` da días. Si el número ya trae unidad, no escribas `desde`. Usa conversiones en lugar de constantes como `SEG_POR_HORA = 3600`.
- Cada unidad se declara una sola vez y con una sola conversión: `unidad h = 3000 s` después de `unidad h = 60 min` no compila, ni un círculo de conversiones. El factor es mayor que cero. Una fecha no se convierte (`unidad fecha = ...` o `hoy como h` no compilan); lo que se convierte son los días entre dos fechas.
- El compilador no sabe si un factor es el correcto: `unidad min = 100 s` compila. Por eso, en un programa con propiedades, cada conversión lleva una propiedad fija que la compara con el hecho escrito a mano, sin usar la misma conversión para su referencia; sin ella sale el aviso XU06, que en una herramienta no deja compilar:

      propiedad "una hora son 3600 segundos y un minuto 60, escritos a mano"
          (1 h como s) == 3600 s y (1 min como s) == 60 s

- Lo que depende del material no es una conversión: cuántas piezas caben en una tarima o lleva un motor es un dato de cada material (`por_tarima: Flotante pz/tarimas`). Si un campo ya relaciona dos unidades, `unidad tarimas = 50 pz` no compila (XU05), ni a través de una unidad intermedia (`unidad juego = 1 pz`, `unidad motores = 1 juego`).
- Lo que no alcanza: un cero sin unidad (`seguridad: 0`, `por_pieza: 0`) se acepta, y puede ser un dato que falta. Donde un cero nunca es válido, escribe una propiedad sobre los datos, como la de la lista de materiales del tablero de liberación.
- Un campo, un parámetro, el resultado de una función, un dato de un caso o una constante con unidad la revisan al guardar, al llamar y al devolver: `faltante(o, e.contado)` no compila si `faltante` espera piezas.
- Un número sin unidad declarada no se revisa, así que las unidades se pueden ir poniendo de a poco. Pon primero las de los campos de datos y las constantes; lo demás se deduce. Una función sin ninguna unidad declarada se revisa con las unidades que recibe en cada llamada: pasar dos fechas por `sumar(a, b)` no las deja sumar.
- En una función que declara alguna unidad (en un parámetro o en el resultado), un parámetro numérico sin unidad es un número puro: `fn pronostico(k: Flotante) -> Flotante motores` no recibe una fecha. Si el parámetro es una fecha o una cantidad, márcalo: `k: Flotante fecha`.
- `abs`, `techo`, `piso`, `redondear`, `suma`, `menor_de` y `mayor_de` conservan la unidad; `texto` y `largo` no tienen.
- Una lista se mide en lo que miden sus elementos: `Lista[Flotante pz]`, y lleva su origen igual: `Lista[Flotante pz medido]` (o `Lista[Flotante pz] medido`). Con un reloj, la unidad va antes: `hoy: Flotante dias reloj`.
- El cuerpo de una propiedad también se revisa: un error de unidades en una prueba la debilita sin avisar. Las variables de `para todo` no llevan unidad en el tipo; la toman de los límites: `h: Flotante entre 0 h y 10 h` se mide en horas, y `entre 0 min y 500 min` en minutos.
- Los casos escritos de un `segun` se comparan con lo que se revisa: sobre una fecha, `1 dias -> ...` no compila.
- Si declaras la unidad `dias`, `vale N dias desde fecha` pide que N se mida en días y que la fecha sea `Flotante fecha`: la vigencia se cuenta desde el día en que se contó o calculó el dato, no desde una duración como un tiempo de entrega. Con otra unidad de tiempo, como horas, mira «El tiempo en otra unidad».
- «Sin unidad» quiere decir dos cosas. Un resultado sin dimensión, como piezas entre piezas, sí se revisa: no entra donde van piezas. Un número sin unidad declarada (`largo`, una posición en pantalla, una prioridad) no se revisa y entra donde sea.
- En un programa con unidades, una constante numérica sin unidad no tiene unidad: anchos, posiciones y márgenes de pantalla son números puros. Para convertir días en una distancia, cuenta los días con una constante de un día: `(o.dia - PRIMER_DIA) / UN_DIA * COL_PASO`.
- Una figura se dibuja en la pantalla: sus posiciones y tamaños no tienen unidad. `Caja(x, y, ANCHO * carga / CAPACIDAD, ...)` compila si `carga` y `CAPACIDAD` se miden igual; con piezas entre tarimas no compila.
- Una unidad escrita en un texto justo después de un número tiene que ser la suya: `texto(o.cantidad) ++ " pz"` no compila si la cantidad se mide en `ud`. Se reconoce con acento o en plural («días» para `dias`, «tarima» para `tarimas`), y con el nombre largo de las unidades de siempre: «hora» u «horas» para `h`, «minutos» para `min`, «segundos» para `s`, «piezas» para `pz`, «kilos» para `kg` y «unidades» para `ud`. Un número puro, como `texto(p.entrega / UN_DIA) ++ " días"`, puede llevar cualquier palabra.
- Unir dos listas con `++` pide que sus elementos se midan igual.
- En `Vencido(d, dias)`, `dias` es una duración: se compara con la vigencia, no con una fecha.
- Lo que no alcanza todavía: un número en un texto sin unidad escrita junto a él (`texto(carga) ++ " de "`) no se revisa.

### Fechas y duraciones

Si declaras `dias`, también existe `fecha`: un día del calendario. `dias` es cuánto dura algo; `fecha` es cuándo pasa. El día de hoy, el día de una orden y el día en que se contó algo son `Flotante fecha`; la vigencia y lo que se mueve una orden son `Flotante dias`.

    constante PRIMER_DIA: Flotante fecha = 1
    constante VIGENCIA_CONTEO: Flotante dias = 7
    tipo Existencia = { a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde contado, contado: Flotante fecha }
    tipo Mundo = { hoy: Flotante fecha reloj, ... }

- Una fecha más o menos días es una fecha (`m.hoy + 1`, `o.dia + delta`). Una fecha menos otra son días (`m.hoy - e.contado`).
- Dos fechas no se suman, una fecha no se multiplica ni se divide, y a unos días no se les resta una fecha. Para usar una fecha como posición o como número de semana, réstale la fecha de origen: `(o.dia - PRIMER_DIA) * COL_PASO`.
- Se comparan fechas con fechas y días con días: `m.hoy - e.contado > VIGENCIA_CONTEO` compila; `m.hoy > VIGENCIA_CONTEO` no.
- En `vale N dias desde contado`, `contado` se marca `Flotante fecha`.

## Programas con interfaz

Un módulo con interfaz declara su frontera con el anfitrión: un modelo, un tipo de evento y tres funciones puras.

    anfitrion
        modelo: Mundo
        evento: Evento
        inicio: mundo_inicial
        actualizar: actualizar
        dibujar: dibujar
        cuenta: GuardarConteo        # opcional: los eventos que pueden decir que algo se contó
        recalcula: Recalcular        # opcional: los que pueden recalcular una estimación
        regresa: Deshacer            # opcional: los que pueden regresar el día

`actualizar` declara juntos los efectos de todos sus eventos: si un evento cuenta y otro regresa el día, `efectos: cuenta, regresa` (y `recalcula` si alguno recalcula). El anfitrión dice qué evento puede llegar a cada uno.

`dibujar` devuelve una `Lista[Figura]`. Las figuras son `Rect(x, y, ancho, alto, color)`, `Circulo(x, y, radio, color)`, `Linea(x1, y1, x2, y2, grosor, color)`, `Letrero(x, y, texto, tamaño, color)` (texto centrado), `Etiqueta(x, y, texto, tamaño, peso, color)` (texto a la izquierda), `Caja(x, y, ancho, alto, radio, color)` y `Zona(x, y, ancho, alto, evento)`. Los colores son textos con su código, como `"#2f5d8a"`; mejor en constantes. Una `Zona` no se ve: lleva un valor del tipo de evento del módulo, y cuando el usuario hace clic sobre ella el anfitrión llama a `actualizar` con ese valor. Así, todo lo que el usuario puede hacer es un caso de `Evento`, y el `segun` de `actualizar` debe cubrirlos todos.

El tamaño de la pantalla lo dan dos constantes del módulo, `ANCHO` y `ALTO`. No se desplaza: lo que se dibuja fuera no se ve. Las figuras se pintan en orden, la última encima, y donde dos zonas se enciman el clic es de la de arriba. La `y` de un `Letrero` o una `Etiqueta` es la línea donde se apoyan las letras, y el lenguaje no mide lo ancho de un texto: deja espacio.

Para revisar lo que se ve sin recorrer las siete figuras: `textos_en(figuras)` da los textos de los letreros y etiquetas, en orden, y `zonas_en(figuras)` da los eventos de las zonas donde se puede hacer clic. Por ejemplo, una propiedad puede afirmar que `largo([z para z en zonas_en(dibujar(m)) si z == Seleccionar(o.folio)]) >= 1`.

## Apéndice: formas en prueba

Estas formas funcionan y el compilador las revisa, pero todavía no cumplen las cinco condiciones de la forma estable. Cada una dice lo que le falta para entrar.

### El tiempo en otra unidad

Un turno se mide en horas, no en días. Si la vigencia se escribe con otra unidad declarada, esa unidad mide el tiempo del programa y `fecha` es un momento en ella: la hora del turno, la hora en que se contó.

    unidad h, cont
    constante VIGENCIA_CONTEO: Flotante h = 2
    tipo Ubicacion = { llenos: Flotante cont medido vale VIGENCIA_CONTEO h desde contado, contado: Flotante fecha, ... }
    tipo Mundo = { hora: Flotante fecha reloj, ... }

- Las reglas son las de los días: la hora menos la hora del conteo son horas (`m.hora - ub.contado`), una hora más unas horas es una hora (`m.hora + UNA_HORA`), y dos horas del reloj no se suman.
- Así la cuenta entera se revisa: `c * (m.hora - ub.contado) / k` da contenedores si `c` son piezas por hora y `k` piezas por contenedor. Un reloj sin unidad apaga esa revisión: no lo hagas.
- Un programa mide el tiempo en una sola unidad: una vigencia en `h` y otra en `dias` no compilan. Si declaras `dias`, el tiempo se mide en días.
- La unidad se declara antes de usarla en la vigencia (`unidad h`).

- **Lo que le falta para entrar:** se usa en una sola herramienta (el kanban). Tiene su sección, sus códigos (XF01, XV01, XU01), sus trampas y su ronda en contra (ensayo 59). Entra cuando una segunda herramienta mida su tiempo en una unidad que no sean días.

### Unidades que se cuentan de uno en uno

Hay cosas de las que no existe la mitad: piezas, motores, tarimas completas. Se dice al declarar la unidad:

    unidad pz entera, motores entera, dias

Desde ahí, en un campo, una constante, un parámetro, un resultado o el dato de un caso que se mide exactamente en `pz` solo entra un número que no puede traer decimales; si puede, no compila (XU07). No basta con que hoy no los traiga.

- **Sí es entero:** un número escrito sin decimales, otro valor en una unidad entera, `largo(xs)`, `techo(x)`, `piso(x)`, `redondear(x, 0)`, y las sumas, restas y productos de enteros, con `abs`, `min`, `max`, `acotar`, `suma`, `mayor_de` y `menor_de`.
- **No lo es:** una división, un número con decimales, un valor de otra unidad o sin unidad (`o.cantidad * u.por_pieza`, aunque hoy `por_pieza` valga 2) y una conversión que puede partir la unidad. `como medido` no lo arregla: contar no redondea.
- **Redondea a la vista, y decide hacia dónde:** `techo` si tiene que alcanzar (lo que hay que comprar), `piso` si es cuántas caben o se completan. El compilador no sabe cuál va; escribe una propiedad con un caso a mano.
- **Antes de `techo`, quita la basura de la cuenta:** con `Flotante`, `10 * 1.1` da 11.000000000000002 y `techo` lo sube a 12. Escribe `techo(redondear(x, 6))`.
- Una unidad compuesta (`pz/h`, `pz/ud`) no es entera: 2.5 piezas por hora se vale. Tampoco lo que es un cálculo y no una cuenta: un pronóstico o un promedio. Si en tu herramienta un mismo campo lleva las dos cosas, la unidad no es entera.
- De un archivo, una celda con decimales en una columna de una unidad entera se rechaza y dice por qué. `24.0` es 24. Se mira después de convertir: media docena son 6 piezas.
- Los casos al azar de las propiedades también salen enteros. El código que solo usan las propiedades no se revisa.
- `entera` va en unidades sueltas, no en una conversión (`unidad docenas = 12 pz`).
- Un campo sin unidad no recuerda que lo que guardaste ya era entero. Si es lo mismo que se cuenta, ponle su unidad.
- Una columna entera ayuda a leer el archivo: si con `decimal=.` una celda dice `1.250`, las que dicen `1.000` también se rechazan, porque eran miles.
- **Lo que no alcanza:** infinito y NaN pasan por `techo`. Si divides, revisa antes que el divisor no sea 0.
- **Lo que le falta para entrar:** una ronda en contra sin daños. Se usa en dos herramientas (liberación a piso y MRP). En la ronda de la 9.62, 16 de 128 programas metieron una fracción, por tres causas; ya no compilan (ensayo 74).

### Recorrido ordenado

`[o para o en ordenes si o.dia == d por o.prioridad, o.folio]` da las órdenes de ese día, de la prioridad menor a la mayor y, con la misma prioridad, por folio. Las claves de `por` son números o textos y van de menor a mayor; para un número de mayor a menor, usa `-clave`. Con claves iguales, se queda el orden de la lista. Primero se filtra y después se ordena. Si el recorrido lleva posición, es la de la lista original; para saber en qué renglón queda cada elemento ya ordenado, guarda la lista ordenada en un nombre y recórrela con posición. `por` no se usa con dos recorridos.

- **Lo que le falta para entrar:** se usa en una sola herramienta (datos maestros) y no ha tenido ronda en contra. Si ninguna otra herramienta la necesita, se quita.

### Búsquedas

Una propiedad pide que algo valga siempre; una búsqueda pide valores con los que algo se cumple. Se escribe como una propiedad, con `buscar` y `con` en lugar de `propiedad` y `para todo`:

    buscar "α del suavizamiento simple con MAPE menor a 5 % en FX-10"
        con a: Flotante entre 1 y 9
            d = serie("FX-10")
            medidas(d, pronosticos(d, Simple, 3, a, 1)).mape < 5

`python3 scripts/buscar.py programa.xyn` dice cuántas combinaciones cumplen y la primera. Si todas las variables tienen rango con límites enteros y las combinaciones caben en 20,000, las prueba todas, de menor a mayor, con números enteros; si no, prueba 2,000 valores al azar, que casi nunca encuentran una lista larga con una forma precisa.

- **Lo que le falta para entrar:** casi todo. No tiene código propio, ni trampas, ni ronda en contra, y ninguna herramienta la usa: es una forma para explorar parámetros, no para escribir herramientas.

### Datos que llegan en un archivo

Una herramienta sin entradas solo conoce los datos escritos en su código. Una `entrada` dice cómo se lee una tabla pegada o un archivo CSV: un renglón por campo del registro, con el nombre de su columna. Va fuera de las funciones, después de los tipos y del `anfitrion`.

    tipo Parte = { clave: Texto, dueno: Texto, precio: Flotante pesos/pz reportado o falta, entrega: Flotante dias reportado }
    tipo Rechazo = { renglon: Flotante, columna: Texto, valor: Texto, motivo: Texto }
    tipo Evento =
        | CargarPartes(Lista[Parte], Lista[Rechazo])
        | ...

    entrada leer_partes: CargarPartes
        clave: "Material", "Clave" unica
        dueno: "Dueño" es "Compras" | "Calidad" o ""
        precio: "Precio" en pesos/pz entre 0 y 100000 pesos/pz
        entrega: "Entrega" en semanas entre 0 y 104 semanas

- Declara una función pura, `leer_partes(renglones: Lista[Texto]) -> Evento`. La página la llama con lo que pega la persona y entrega el evento a `actualizar`. En las propiedades la llamas tú, con los renglones escritos a mano: `actualizar(mundo_inicial(), leer_partes(["Material;Dueño;Precio;Entrega", "A-1;Compras;12.5;2"]))`.
- El evento lleva dos listas: los registros leídos y los rechazos. El registro de los rechazos lo declaras tú, con cuatro campos en este orden: un `Flotante` (el renglón del archivo) y tres `Texto` (la columna, lo que decía y el motivo).
- Cada campo sale de una columna, y ninguno se queda sin decir (XN01). Varios nombres separados por coma son maneras de llamar a la misma columna. No importan el orden, las mayúsculas ni los espacios de más.
- **Un número dice en qué unidad viene:** `en semanas`. Si no es la del campo, se convierte con una conversión declarada. Si el encabezado del archivo trae otra unidad, `Entrega (dias)`, no se lee nada.
- **Un archivo reporta, no cuenta:** el campo de un número va marcado `reportado`, o `supuesto` si es una estimación. Un `medido` solo entra como conteo, con las condiciones de abajo (XN02).
- **Las fechas necesitan un calendario.** Un programa cuenta sus días con números; `fecha 1 es "2026-12-21"`, fuera de las funciones y una sola vez, dice qué día es el 1. Con eso, una columna se lee `en fecha`: `llega: "Llega" en fecha`. Los límites van en días del programa: `entre 1 fecha y 60 fecha`. Solo en programas que miden el tiempo en `dias`.
- **Una fecha tampoco se adivina.** Se leen `2026-12-21`, `21.12.2026` (con puntos va primero el día, salvo que se diga otra cosa), `21 de diciembre de 2026`, `21-dic-2026` y `21/12/2026`, que solo puede ser un día. `03/04/2026` puede ser dos: se rechaza y dice los dos, salvo que el primer renglón sea `fechas=dma` (primero el día) o `fechas=mda` (primero el mes), o que el encabezado diga `Llega (dd/mm/aaaa)`. Si alguna celda contradice ese orden, las dudosas se rechazan otra vez; si lo contradice el encabezado, no se lee nada. Si en una columna hay fechas como `2026-12-11` y otras escritas de otra forma, o el encabezado dice otro orden, las primeras se rechazan cuando el día y el mes se pudieron voltear: Excel lo hace sin avisar. No entran los años de dos cifras, los años antes de 1900 o después de 2100, los días que no existen ni el número con que Excel guarda una fecha (`46377`). La hora, si viene, se ignora; con zona horaria (`T03:00:00Z`) se rechaza, porque puede ser otro día.
- **Un conteo que llega en un archivo** puede ser `medido` si se dice en tres lugares: el campo vence (`a_mano: Flotante pz medido vale 10 dias desde contado`) y su fecha llega en el mismo renglón; la columna termina en `como medido` (`a_mano: "A la mano" en pz como medido`), y el anfitrión le da el permiso (`cuenta: CargarConteos`). El dato vence desde el día en que se contó, no desde el día en que se cargó.
- Esa entrada recibe también el día de hoy, el reloj del modelo: `leer_conteos(m.hoy, renglones)`. Un conteo con fecha de después de hoy se rechaza. La página pasa el reloj sola; en tus propiedades lo pones tú. El evento de un archivo no puede mover el reloj (XN02).
- **Un archivo puede ser más viejo que lo que tu herramienta ya sabe.** El compilador no lo ve. Si la herramienta descontó o recibió piezas, un conteo anterior las devuelve; una llegada que ya entró puede venir otra vez con otra fecha. Decide qué se queda y escribe una propiedad. Una persona puede empezar a contar, y mientras tanto la herramienta libera o recibe: lo que llevaba contado ya no vale. Tampoco ve si un archivo viene cortado a la mitad de un número, si todas las fechas de una columna se voltearon, si el calendario es el correcto, si una columna «Pronóstico» se lee como conteo. Que un conteo de piezas traiga decimales sí lo ve, si la unidad es «entera».
- `unica con parte`: la clave son dos columnas juntas. `pedido: "Pedido" unica con parte` deja que un pedido traiga varias partes, no dos veces la misma.
- `misma_clave(a, b)` compara dos textos como lo hace `unica`: sin mayúsculas, espacios de más ni tipo de guion, y sin los ceros de la izquierda o el `.0` que Excel le quita o le pone a un número. Úsala para comparar lo que llega hoy con lo que ya tenías.
- `unica`: la columna no se repite. Si una clave sale dos veces, se rechazan los dos renglones: no se sabe cuál es el bueno. Dos claves que solo cambian en mayúsculas, espacios o tipo de guion son la misma. Sin `unica`, una clave repetida entra dos veces.
- `es "A" | "B"`: los únicos valores que se aceptan. «activo» se lee como «Activo». `entre a y b`: los límites, en la unidad de la columna.
- Una celda vacía es `Falta` si el campo es `o falta`; es `""` si la columna dice `o ""`; si no, se rechaza. No se puede poner otro valor en su lugar.
- **El lector no adivina.** `1,250` puede ser mil doscientos cincuenta o uno y cuarto: se rechaza y dice las dos lecturas, salvo que el primer renglón sea `decimal=.` o `decimal=,` (la página lo pone cuando la persona lo elige). También rechaza errores de Excel (`#N/A`), claves que Excel volvió número (`4.41E+12`), renglones con celdas de más o de menos y letras perdidas.
- **Una columna que nadie lee detiene la carga.** «Moneda» o «Cantidad base» cambian lo que dice el precio. La persona la confirma en la página, que lo pone antes del archivo: `ignora=Moneda`, con un tabulador entre nombres. Esos renglones (`decimal=`, `fechas=`, `ignora=`) los pone la página, que no acepta un archivo que ya los traiga; van primero, en cualquier orden, y no cuentan en el número de renglón; `sep=;` es del archivo y sí cuenta.
- El nombre de una columna no puede decir otra unidad: `"Semanas de entrega" en dias` no compila, ni `"Cajas" en pz`. Reconoce las unidades del programa y una lista corta de palabras comunes. Las conversiones son entre unidades sueltas: de `semanas` a `dias` sí, de `pesos/millar` a `pesos/pz` no.
- También se detiene si a media tabla hay otro encabezado, o si el primer renglón trae las unidades. A los textos se les quitan los espacios de la orilla; uno con caracteres que no se ven se rechaza. Una celda no puede tener un salto de línea.
- **Los rechazos se usan.** La rama que recibe el evento les pone nombre y los usa; con `_` no compila (XN03). El compilador no sabe si los usas bien: `primeros(rs, 0)` pasa. Vienen uno por celda, no uno por renglón. El evento solo lo arma la entrada: la herramienta no puede construirlo (XN04), solo tus propiedades. Muéstralos: un archivo que entró a medias no debe verse como uno completo. Escribe una propiedad que diga cuántos renglones no entraron.
- Si no se pudo leer ningún renglón, la primera lista llega vacía. Decide qué pasa: casi siempre, dejar la tabla que había y avisar.
- Los recorridos y los eventos al azar también traen cargas que cumplen la declaración, así que tus propiedades corren con tablas que no son las tuyas. Las que decían «al inicio hay 24» valen solo para el inicio.

- **Lo que le falta para entrar:** una ronda en contra sin daños. Se usa en dos herramientas (datos maestros y liberación a piso). En la ronda de la 9.61, con un agente nuevo, 14 de 48 archivos metieron algo falso; se cerraron 10 (ensayo 73). Quedan los que el archivo no delata: uno cortado a media cifra y una columna que se volteó completa.

### Lo que quedó fuera

La prosa en las propiedades y los escenarios se probaron en papel y con sondas (fase 3 del primer plan) y no se quedaron: la prosa audita pero no lee mejor, y los escenarios no necesitan una forma nueva.
