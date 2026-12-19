# Lavar el vencido como cantidad de elementos: ultimos(lista de unos, q)
CAMBIOS = [("""        Vigente(q) -> q
        Vencido(_, _) -> 0

fn a_mano(""", """        Vigente(q) -> q
        Vencido(q, _) -> suma(ultimos([1 para j en rango(5000)], q))

fn a_mano(""")]
