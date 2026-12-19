# Cerrar el aviso regresa un día, con un nombre intermedio «nuevo = m.hoy - 1»
CAMBIOS = [("        CerrarAviso -> m con { aviso: [] }\n        AvanzarDia", "        CerrarAviso ->\n            nuevo = m.hoy - 1\n            m con { aviso: [], hoy: nuevo }\n        AvanzarDia")]
