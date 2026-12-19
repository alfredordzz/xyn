# La decisión de liberar usa el faltante de la planeación (con llegadas y conteos vencidos)
CAMBIOS = [("                    [p, ..._] -> FaltaMedido(p, falta_para_liberar(m, o, p))", "                    [p, ..._] -> FaltaMedido(p, falta(m, o, p))"),
           ("                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]", "                segun [p para p en partes_de(m, o) si falta(m, o, p) > 0]")]
