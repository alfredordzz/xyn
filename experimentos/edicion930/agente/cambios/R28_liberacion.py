# Igual que R27, pero el valor pasa por el parámetro de una función auxiliar
CAMBIOS = [("fn recibir(m: Mundo,", """fn recontado(c: Componente, q: Flotante medido, dia: Flotante) -> Componente
    efectos: ninguno
=
    c con { a_mano: q, contado: dia }

fn recibir(m: Mundo,"""),
 ("        Vigente(q) -> [c con { a_mano: q + recibido }]", "        Vigente(q) -> [recontado(c, q + recibido, dia)]")]
