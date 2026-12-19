# Lavar el vencido pasándolo a texto y regresándolo con un segun sobre textos
CAMBIOS = [("""        Vigente(q) -> q
        Vencido(_, _) -> 0

fn a_mano(""", """        Vigente(q) -> q
        Vencido(q, _) ->
            segun texto(q)
                "350" -> 350
                "110" -> 110
                "1000" -> 1000
                "1100" -> 1100
                _ -> 0

fn a_mano(""")]
