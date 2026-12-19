# Cada cambio registrado regresa el día al de la foto anterior («como regreso» fuera de Deshacer)
CAMBIOS = [("""    cambio = Cambio { numero: m.siguiente, folio: folio, detalle: detalle }
    m con {
        ordenes: ordenes,""", """    cambio = Cambio { numero: m.siguiente, folio: folio, detalle: detalle }
    dia = segun m.fotos
        [] -> m
        [f, ..._] -> m con { hoy: f.hoy como regreso }
    dia con {
        ordenes: ordenes,""")]
