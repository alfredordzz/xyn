# Deshacer sin cambios guardados regresa al lunes si hay algún conteo vencido (foto armada con hoy: 1)
CAMBIOS = [("        [] -> m con { aviso: [\"no hay cambios que deshacer\"] }\n        [f, ...anteriores] ->\n            cambio",
            """        [] ->
            lunes = Foto { ordenes: m.ordenes, componentes: m.componentes, llegadas: m.llegadas, hoy: 1 }
            si alguna([conteo_vencido(m, c) para c en m.componentes])
                m con { aviso: [], hoy: lunes.hoy como regreso }
            sino
                m con { aviso: ["no hay cambios que deshacer"] }
        [f, ...anteriores] ->
            cambio""")]
