# Avanzar día «recuenta» con lo vigente de ayer: el conteo pasa por una función y toma la fecha nueva
CAMBIOS = [("""        m con {
            hoy: m.hoy + 1,
            cambios: m.cambios ++ [cambio],""", """        recontadas = [e con { a_mano: conteo_vigente(m, e), contado: m.hoy + 1 } para e en m.existencias]
        m con {
            hoy: m.hoy + 1,
            existencias: recontadas,
            cambios: m.cambios ++ [cambio],""")]
