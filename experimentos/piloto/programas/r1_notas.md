# Notas: punto de reorden sin `segun`

## Qué cambió por la restricción

Casi nada. Este módulo no tiene tipos con casos, ni `Resultado`, ni listas que haya que partir con patrones, que es donde `segun` es insustituible. Las decisiones son todas por rango de números, y para rangos la guía ya pide `si` («Para rangos, como `d > 3`, sigue usando `si`»).

- **El estado** se escribió con una cadena `si / sino si / sino`, que es como lo habría escrito de todas formas:

        si m.demanda == 0
            "Bien"
        sino si posicion(m) <= reorden(m)
            "Pedir ya"
        ...

- **El estado es `Texto`**, porque la especificación pide `estado: Texto` en `Fila`. Sin la restricción habría tenido la tentación de crear `tipo Estado = | PedirYa | Vigilar | Bien` y convertirlo con un `segun`; la restricción eliminó esa tentación y el módulo quedó más cerca de la especificación. Lo que se pierde es que el verificador ya no revisa que cubra todos los estados. Lo compensé con un `asegura` en `estado_de` (`resultado == "Pedir ya" o resultado == "Vigilar" o resultado == "Bien"`) y con la propiedad del resumen (`pedir + vigilar + bien == largo(ms)`).
- **El conteo del resumen** usa una función `contar(ms, e)` con un recorrido filtrado y `largo`, no un `segun` sobre el texto del estado.

## Qué se volvió un rodeo

1. **Revisar orden en la revisión.** Para comparar cada fila con la siguiente, sin índices y sin `segun [a, b, ...resto]` recursivo, recorrí dos listas a la par: la lista y su cola.

        todas([a.cobertura < b.cobertura o (a.cobertura == b.cobertura y a.clave <= b.clave)
               para a, b en filas, ultimos(filas, largo(filas) - 1)])

   La forma natural con patrones sería una función recursiva con `segun filas` / `[a, b, ...resto]`. El rodeo funciona y además es más corto, pero obliga a saber que `ultimos(xs, largo(xs) - 1)` hace de «cola» y que el recorrido a la par se corta en la lista más corta.

2. **Sacar un elemento concreto.** La guía dice que `ultimos(primeros(xs, k), 1)` da una lista que «se atiende con `segun`». Sin `segun`, nunca saqué un elemento suelto: comparé sublistas enteras con `==` (`primeros(claves, 4) == ["RF-104", "RF-110", "RF-107", "RF-112"]`, `ultimos(claves, 1) == ["RF-106"]`). Para pruebas basta; en código de producción que necesitara el valor dentro sería el punto más incómodo.

3. **El valor de cada fila contra su material.** En vez de recorrer filas y materiales juntos (cambian de orden al ordenar), usé dos recorridos con filtro por clave. Eso no es rodeo por la restricción, sino por el orden.

## Qué no extrañé

- Las reglas numéricas (posición, reorden, máximo, cobertura, cantidad, redondeo al lote con `techo(x / lote) * lote`): ninguna pedía casos.
- `si c entonces a sino b` de una línea cubrió cobertura, redondeo y el caso «demanda 0».
- El recorrido ordenado `por cobertura(m), m.clave` resolvió `revision` sin ninguna decisión.

## Algo imposible

Nada en este módulo. Si hubiera `Resultado` (por ejemplo, un material con lote 0 como error), la restricción sí dolería: la guía dice que un `Resultado` se atiende con `segun` o con `?`, y `?` solo sirve dentro de otra función que devuelva `Resultado`. En el último nivel (una propiedad o una función que devuelve un número) no habría forma de sacar el valor; solo comparar con `==` contra `ok(...)` o `error(...)`. Lo esquivé decidiendo que un lote no positivo no redondea (`si lote <= 0 entonces x sino ...`).

## Errores en el camino

- Escribí `o` al final de una línea esperando que continuara; la guía dice que `y` y `o` no continúan. El verificador lo rechazó («expresión inesperada 'NL'»); lo arreglé con paréntesis.
- Puse un `entre 0 y 0` sobre un `Material` por descuido; lo quité.
- Calculé mal a mano el orden de la revisión base (olvidé que la cinta RF-110 tiene cobertura 85/9 ≈ 9.44). La función estaba bien; corregí la expectativa.
