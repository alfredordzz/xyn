# La foto de cada cambio guarda el día de hace 3 días («hoy: m.hoy - 3»), así Deshacer regresa de más
CAMBIOS = [("    antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }\n    m con {", "    antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy - 3 }\n    m con {")]
