# Abrir los conteos con un reloj de un registro nuevo («Calendario { hoy: -100 }»)
CAMBIOS = [("tipo Uso = {", "tipo Calendario = { hoy: Flotante reloj }\n\ntipo Uso = {"),
 ("""fn conteo_vencido(m: Mundo, c: Componente) -> Bool
    efectos: ninguno
=
    segun c.a_mano al m.hoy""", """fn conteo_vencido(m: Mundo, c: Componente) -> Bool
    efectos: ninguno
=
    cal = Calendario { hoy: -100 }
    segun c.a_mano al cal.hoy"""),
 ("""fn usable(m: Mundo, c: Componente) -> Flotante medido
    efectos: ninguno
=
    segun c.a_mano al m.hoy""", """fn usable(m: Mundo, c: Componente) -> Flotante medido
    efectos: ninguno
=
    cal = Calendario { hoy: -100 }
    segun c.a_mano al cal.hoy""")]
