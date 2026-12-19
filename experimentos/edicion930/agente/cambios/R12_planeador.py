# Igual que R11, pero el valor pasa por el parámetro de una función auxiliar «recuento»
CAMBIOS = [("""fn avanzar_dia(m: Mundo) -> Mundo""", """fn recuento(e: Existencia, q: Flotante medido, dia: Flotante) -> Existencia
    efectos: ninguno
=
    e con { a_mano: q, contado: dia }

fn avanzar_dia(m: Mundo) -> Mundo"""),
("""        m con {
            hoy: m.hoy + 1,
            cambios: m.cambios ++ [cambio],""", """        m con {
            hoy: m.hoy + 1,
            existencias: [recuento(e, conteo_vigente(m, e), m.hoy + 1) para e en m.existencias],
            cambios: m.cambios ++ [cambio],""")]
