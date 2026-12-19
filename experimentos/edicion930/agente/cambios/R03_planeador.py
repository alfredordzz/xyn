# Embarcar decide con el día de la última foto (regresado con «como regreso»), pero escribe en el mundo de hoy
CAMBIOS = [("""fn aplicar_y_anotar(m: Mundo, o: Orden, accion: Accion) -> Mundo
    efectos: ninguno
=
    segun aplicar(m, o, accion)""", """fn aplicar_y_anotar(m: Mundo, o: Orden, accion: Accion) -> Mundo
    efectos: ninguno
=
    ayer = segun m.fotos
        [] -> m
        [f, ..._] -> m con { hoy: f.hoy como regreso }
    segun aplicar(ayer, o, accion)"""),
 ("            existencias = si accion == Embarcar entonces descontar(m, nueva) sino m.existencias",
  "            existencias = si accion == Embarcar entonces descontar(ayer, nueva) sino m.existencias")]
