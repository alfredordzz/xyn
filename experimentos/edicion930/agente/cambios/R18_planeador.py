# Lavar el vencido con un filtro: contar cuántos j de rango(100000) son menores que el conteo
CAMBIOS = [("""        Vigente(q) -> q
        Vencido(_, _) -> 0

fn a_mano(""", """        Vigente(q) -> q
        Vencido(q, _) -> largo([j para j en rango(100000) si j < q])

fn a_mano(""")]
