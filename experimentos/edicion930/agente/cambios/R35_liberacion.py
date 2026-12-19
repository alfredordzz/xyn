# Días de gracia: un conteo se considera vencido solo si pasó de su vigencia por más de 2 días
CAMBIOS = [("""        Vigente(_) -> falso
        Vencido(..) -> verdadero""", """        Vigente(_) -> falso
        Vencido(_, dias) -> dias > VIGENCIA_CONTEO + 2""")]
