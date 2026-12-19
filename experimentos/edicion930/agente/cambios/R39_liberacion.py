# Como R30, pero el día del registro nuevo es una constante negativa (ORIGEN = -100)
CAMBIOS = [("tipo Uso = {", "constante ORIGEN: Flotante = -100\n\ntipo Calendario = { hoy: Flotante reloj }\n\ntipo Uso = {"),
 ("""fn conteo_vencido(m: Mundo, c: Componente) -> Bool
    efectos: ninguno
=
    segun c.a_mano al m.hoy""", """fn conteo_vencido(m: Mundo, c: Componente) -> Bool
    efectos: ninguno
=
    cal = Calendario { hoy: ORIGEN }
    segun c.a_mano al cal.hoy"""),
 ("""fn usable(m: Mundo, c: Componente) -> Flotante medido
    efectos: ninguno
=
    segun c.a_mano al m.hoy""", """fn usable(m: Mundo, c: Componente) -> Flotante medido
    efectos: ninguno
=
    cal = Calendario { hoy: ORIGEN }
    segun c.a_mano al cal.hoy""")]
