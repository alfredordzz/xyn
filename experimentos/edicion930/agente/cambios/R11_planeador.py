# Avanzar día «recuenta»: guarda el conteo vigente en un Renglon (campo medido sin vencimiento) y lo regresa con fecha nueva
CAMBIOS = [("""        m con {
            hoy: m.hoy + 1,
            cambios: m.cambios ++ [cambio],""", """        guardado = [Renglon { sku: e.sku, cantidad: conteo_vigente(m, e) } para e en m.existencias]
        recontadas = [e con { a_mano: g.cantidad, contado: m.hoy + 1 } para e, g en m.existencias, guardado]
        m con {
            hoy: m.hoy + 1,
            existencias: recontadas,
            cambios: m.cambios ++ [cambio],""")]
