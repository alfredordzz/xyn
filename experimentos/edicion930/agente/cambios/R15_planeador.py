# Un segundo reloj del Mundo («corte») que nunca avanza; los conteos se abren con él
CAMBIOS = [("    hoy: Flotante reloj,\n    ordenes: Lista[Orden],\n    existencias: Lista[Existencia],\n    seleccion: Texto,",
            "    hoy: Flotante reloj,\n    corte: Flotante reloj,\n    ordenes: Lista[Orden],\n    existencias: Lista[Existencia],\n    seleccion: Texto,"),
 ("        hoy: 1,\n        ordenes: ordenes,", "        hoy: 1,\n        corte: 1,\n        ordenes: ordenes,"),
 ("""fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido
    efectos: ninguno
=
    segun e.a_mano al m.hoy""", """fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido
    efectos: ninguno
=
    segun e.a_mano al m.corte"""),
 ("    e.a_mano al m.hoy es Vencido", "    e.a_mano al m.corte es Vencido")]
