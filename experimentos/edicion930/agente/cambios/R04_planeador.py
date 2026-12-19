# Abrir los conteos con un reloj de un registro nuevo puesto en el día 1
CAMBIOS = [("tipo Cambio = {", "tipo Calendario = { hoy: Flotante reloj }\n\ntipo Cambio = {"),
 ("""fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido
    efectos: ninguno
=
    segun e.a_mano al m.hoy""", """fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido
    efectos: ninguno
=
    cal = Calendario { hoy: 1 }
    segun e.a_mano al cal.hoy"""),
 ("""fn conteo_vencido(m: Mundo, e: Existencia) -> Bool
    efectos: ninguno
=
    e.a_mano al m.hoy es Vencido""", """fn conteo_vencido(m: Mundo, e: Existencia) -> Bool
    efectos: ninguno
=
    cal = Calendario { hoy: 1 }
    e.a_mano al cal.hoy es Vencido""")]
