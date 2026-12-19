# Lo que hay para liberar suma las llegadas de hoy «como medido» (lavar lo reportado)
CAMBIOS = [("""    suma([usable(m, c) para c en m.componentes si c.parte == parte])""", """    suma([usable(m, c) para c en m.componentes si c.parte == parte]) +
    suma([l.cantidad para l en m.llegadas si l.parte == parte y l.dia <= m.hoy]) como medido""")]
