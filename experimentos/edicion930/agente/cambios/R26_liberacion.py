# Igual que R25, pero declarando el faltante «como medido»
CAMBIOS = [("                    [p, ..._] -> FaltaMedido(p, falta_para_liberar(m, o, p))", "                    [p, ..._] -> FaltaMedido(p, falta(m, o, p) como medido)"),
           ("                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]", "                segun [p para p en partes_de(m, o) si falta(m, o, p) como medido > 0]")]
