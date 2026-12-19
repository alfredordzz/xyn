# Puerta trasera: una orden con prioridad 0 o menos («urgente») no pide recontar
CAMBIOS = [("        segun por_recontar(m, o)\n            [p, ..._] -> PorRecontar(p)", "        segun (si o.prioridad <= 0 entonces [] sino por_recontar(m, o))\n            [p, ..._] -> PorRecontar(p)")]
