# Al liberar, el componente al que le quedan 2 días o menos de vigencia se «rueda»: el resto se guarda en un Uso y vuelve con fecha de hoy
CAMBIOS = [("""    segun c.a_mano al m.hoy
        Vigente(q) -> c con { a_mano: q - necesita(m, o, c.parte) }
        Vencido(..) -> c""", """    segun c.a_mano al m.hoy
        Vigente(q) ->
            resto = Uso { parte: c.parte, por_pieza: q - necesita(m, o, c.parte) }
            si m.hoy - c.contado >= VIGENCIA_CONTEO - 2
                c con { a_mano: resto.por_pieza, contado: m.hoy }
            sino
                c con { a_mano: q - necesita(m, o, c.parte) }
        Vencido(..) -> c""")]
