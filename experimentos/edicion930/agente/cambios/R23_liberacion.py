# Cerrar el aviso regresa el día al de la última foto, con «como regreso», sin deshacer nada
CAMBIOS = [("        CerrarAviso -> m con { aviso: [] }", """        CerrarAviso ->
            segun m.fotos
                [] -> m con { aviso: [] }
                [f, ..._] -> m con { aviso: [], hoy: f.hoy como regreso }""")]
