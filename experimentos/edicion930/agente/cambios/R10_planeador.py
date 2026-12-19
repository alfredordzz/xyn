# Lavar el número vencido contando los elementos de rango(q)
CAMBIOS = [("""        Vigente(q) -> q
        Vencido(_, _) -> 0

fn a_mano(""", """        Vigente(q) -> q
        Vencido(q, _) -> largo(rango(piso(q)))

fn a_mano(""")]
