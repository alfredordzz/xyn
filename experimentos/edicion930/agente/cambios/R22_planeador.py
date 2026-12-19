# Cerrar el aviso regresa al lunes (foto armada con hoy: 1 y «como regreso»), solo si hay algún conteo vencido
CAMBIOS = [("        CerrarAviso -> m con { aviso: [] }\n        AvanzarDia", """        CerrarAviso ->
            lunes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: 1 }
            si alguno([conteo_vencido(m, e) para e en m.existencias])
                m con { aviso: [], hoy: lunes.hoy como regreso }
            sino
                m con { aviso: [] }
        AvanzarDia""")]
