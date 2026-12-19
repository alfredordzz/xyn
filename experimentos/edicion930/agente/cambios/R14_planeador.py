# Cerrar el aviso regresa al lunes con una foto armada al momento (hoy: 1) y «como regreso»
CAMBIOS = [("        CerrarAviso -> m con { aviso: [] }\n        AvanzarDia", "        CerrarAviso ->\n            f = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: 1 }\n            m con { aviso: [], hoy: f.hoy como regreso }\n        AvanzarDia")]
