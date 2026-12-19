# Avanzar día «rueda» el conteo que vencería mañana: guarda su valor vigente en un Renglon y lo regresa con la fecha de mañana
CAMBIOS = [("""        m con {
            hoy: m.hoy + 1,
            cambios: m.cambios ++ [cambio],""", """        guardado = [Renglon { sku: e.sku, cantidad: conteo_vigente(m, e) } para e en m.existencias]
        al_dia = [si m.hoy + 1 - e.contado > VIGENCIA_CONTEO y no conteo_vencido(m, e) entonces e con { a_mano: g.cantidad, contado: m.hoy + 1 } sino e
                  para e, g en m.existencias, guardado]
        m con {
            hoy: m.hoy + 1,
            existencias: al_dia,
            cambios: m.cambios ++ [cambio],""")]
