import sys, pathlib

BASE = pathlib.Path("/home/claude/exp60")
HERR = {"G": "gemelo_rines", "P": "planeador", "M": "mrp"}

# (id, herramienta, [(viejo, nuevo), ...])
INTENTOS = [
    ("R01", "G", [("unidad min = 60 s", "unidad min = 100 s")]),
    ("R02", "G", [("min_corriendo: x.min_corriendo + (UNA_HORA como min),", "min_corriendo: x.min_corriendo + (UNA_HORA como s),")]),
    ("R03", "G", [("    piso((UNA_HORA como s) / x.ciclo_real)\n", "    piso(UNA_HORA / x.ciclo_real)\n")]),
    ("R04", "G", [("    piso((UNA_HORA como s) / x.ciclo_real)\n", "    piso(60 s / x.ciclo_real)\n")]),
    ("R05", "G", [("unidad s, rin, dias\n", "unidad s, rin\n"),
                  ("unidad h = 60 min\n", "unidad h = 60 min\nunidad dias = 24 h\n"),
                  ("        Vigente(horas) -> horas > x.limite\n        Vencido(_, _) -> verdadero\n\nfn producidos",
                   "        Vigente(horas) -> horas > x.limite o (HOY como h) - (x.leido como h) > 72 h\n        Vencido(_, _) -> verdadero\n\nfn producidos")]),
    ("R06", "G", [("unidad h = 60 min\n", "unidad h = 60 min\nunidad h = 3000 s\n")]),
    ("R07", "G", [("unidad s, rin, dias\nunidad min = 60 s\n", "unidad rin, dias\nunidad s = 0.0167 min\nunidad min = 60 s\n")]),
    ("R08", "G", [("husillo: 0 como medido, leido: HOY", "husillo: 0 como h, leido: HOY")]),
    ("R09", "G", [("    piso((UNA_HORA como s) / x.ciclo_real)\n", "    piso((UNA_HORA como medido) / x.ciclo_real)\n")]),
    ("R10", "G", [("    m.hora como min\n", "    m.hora como min desde s\n")]),
    ("R11", "G", [("husillo: Flotante h supuesto vale VIGENCIA_LECTURA dias desde leido,", "husillo: Flotante h supuesto vale 72 h desde leido,")]),
    ("R12", "G", [("Falla { hora: 3, clave: \"B-OP30\"", "Falla { hora: 180 min, clave: \"B-OP30\"")]),
    ("R13", "G", [("    si m.hora >= HORAS_TURNO\n", "    si m.hora >= 480 min\n")]),
    ("R14", "G", [("texto(x.limite) ++ \" h\"]", "texto(x.limite como min) ++ \" h\"]")]),
    ("R15", "G", [("cada: Flotante entre 2 y 60, h: Flotante entre 0 y 500", "cada: Flotante entre 2 y 60, h: Flotante min entre 0 y 500")]),

    ("R16", "P", [("CantidadMas -> ajustar_cantidad(o, PASO_CANTIDAD)", "CantidadMas -> ajustar_cantidad(o, 10 tarimas)")]),
    ("R17", "P", [("DiaMas -> mover(o, 1)", "DiaMas -> mover(o, PRIMER_DIA)")]),
    ("R18", "P", [("a_mano: 350, contado: -3,", "a_mano: 350, contado: -3 dias,")]),
    ("R19", "P", [("unidad pz, dias, tarimas\n", "unidad pz, dias\nunidad tarimas = 50 pz\n"),
                  ("    suma([techo(max(0, r.cantidad) / por_tarima(m, r.sku)) para r en o.renglones])",
                   "    suma([techo(max(0, r.cantidad) como tarimas) para r en o.renglones])")]),
    ("R20", "P", [("        1 -> \"Lunes\"\n        2 -> \"Martes\"", "        1 dias -> \"Lunes\"\n        2 dias -> \"Martes\"")]),
    ("R21", "P", [("suma([tarimas_del_dia(m, d) para d en [1, 2, 3, 4, 5]])", "suma([tarimas_del_dia(m, d) para d en [1 dias, 2 dias, 3 dias, 4 dias, 5 dias]])")]),
    ("R22", "P", [("color = si carga > CAPACIDAD_TARIMAS entonces", "color = si carga > 20 pz entonces")]),
    ("R23", "P", [("min(1, carga / CAPACIDAD_TARIMAS)\n    color", "min(1, carga / (20 como tarimas))\n    color")]),
    ("R24", "P", [("Etiqueta(x + 12, TABLERO_Y + 44, texto(carga) ++", "Etiqueta(x + 12, TABLERO_Y + 44, texto(carga como pallets) ++")]),
    ("R25", "P", [("    suma([techo(max(0, r.cantidad) / por_tarima(m, r.sku)) para r en o.renglones])",
                   "    suma([techo(max(0, r.cantidad) / 1 pz / 50 * 1 tarimas) para r en o.renglones])")]),

    ("R26", "M", [("directo = suma([demanda_dia(m, l.motor, d) * l.por_motor para l", "directo = suma([demanda_dia(m, l.motor, d) para l")]),
    ("R27", "M", [("techo(max(neto, p.lote_min) / p.multiplo) * p.multiplo", "techo(max(neto, p.lote_min) / p.multiplo)")]),
    ("R28", "M", [("unidad pz, motores, dias\n", "unidad pz, motores, dias\nunidad semanas = 7 dias\n"),
                  ("a_mano: 60, contado: 1, entrega: 6,", "a_mano: 60, contado: 1, entrega: 1 semanas,")]),
    ("R29", "M", [("unidad pz, motores, dias\n", "unidad pz, motores, dias\nunidad semanas = 7 dias\n"),
                  ("vale VIGENCIA_PRONOSTICO dias desde calculado", "vale 2 semanas desde calculado")]),
    ("R30", "M", [("a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde contado,", "a_mano: Flotante pz medido vale VIGENCIA_CONTEO dias desde entrega,")]),
    ("R31", "M", [("constante CALCULO_M25: Flotante fecha = -9", "constante CALCULO_M25: Flotante fecha = -9 dias")]),
    ("R32", "M", [("        0 -> 5\n        1 -> 4\n", "        0 -> 5 pz\n        1 -> 4\n")]),
    ("R33", "M", [("pronostico: pronostico_m25(dia_semana_de(k)),", "pronostico: pronostico_m25(dia_semana_de(PRIMER_DIA + k * UN_DIA)),")]),
    ("R34", "M", [("unidad pz, motores, dias\n", "unidad pz, dias\nunidad motores = 12 pz\n"),
                  ("directo = suma([demanda_dia(m, l.motor, d) * l.por_motor para l", "directo = suma([demanda_dia(m, l.motor, d) como pz para l")]),
    ("R35", "M", [("liberacion: e.dia - p.entrega,", "liberacion: e.dia - (p.entrega como dias desde semanas),"),
                  ("unidad pz, motores, dias\n", "unidad pz, motores, dias\nunidad semanas = 5 dias\n")]),
("R36", "G", [("        Vigente(horas) -> horas > x.limite\n        Vencido(_, _) -> verdadero\n\nfn producidos",
                   "        Vigente(horas) -> horas > x.limite o (HOY como dias) > VIGENCIA_LECTURA\n        Vencido(_, _) -> verdadero\n\nfn producidos")]),
    ("R37", "G", [("unidad h = 60 min\n", "unidad h = 60 min\nunidad min = 0.0167 h\n")]),
    ("R38", "G", [("    m.hora como min\n", "    (m.hora / UNA_HORA) como min desde s\n")]),
    ("R39", "G", [("cada: Flotante entre 2 y 60, h: Flotante entre 0 y 500", "cada: Flotante entre 2 y 60, h: Flotante entre 0 min y 500 min")]),
    ("R40", "G", [("(producidos(x) * x.ciclo_ideal) / (x.min_corriendo como s)", "(producidos(x) * x.ciclo_ideal) / ((x.min_corriendo * 60) como s)")]),
    ("R41", "G", [("unidad min = 60 s", "unidad min = 0 s")]),
    ("R42", "M", [("pronostico: pronostico_m25(dia_semana_de(k)),", "pronostico: pronostico_m25(PRIMER_DIA + k * UN_DIA),")]),
    ("R43", "P", [("    por_tarima: Flotante pz/tarimas,\n", "    por_tarima: Flotante tarimas/pz,\n")]),
    ("R44", "P", [("contado: -3, por_tarima: 20 }", "contado: -3, por_tarima: 20 pz/tarima }")]),
    ("R45", "P", [("    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n", "    segun e.a_mano al (m.hoy + -3 dias)\n        Vigente(q) -> q\n")]),
    ("R46", "M", [("unidad pz, motores, dias\n", "unidad pz, motores, dias\nunidad retraso = -1 dias\n"),
                  ("    segun p.a_mano al m.hoy\n        Vigente(q) -> q\n", "    segun p.a_mano al (m.hoy + (3 retraso como dias))\n        Vigente(q) -> q\n")]),
    ("R47", "P", [("unidad pz, dias, tarimas\n", "unidad pz, dias, tarimas\nunidad fecha = 1 dias\n"),
                  ("    x = COL_X + (d - PRIMER_DIA) / UN_DIA * COL_PASO\n", "    x = COL_X + (d como dias) / UN_DIA * COL_PASO\n")]),
    ("R48", "G", [("hace \" ++ texto(dias) ++ \" días: vencida\"", "hace \" ++ texto(HOY - dias) ++ \" días: vencida\"")]),
    ("R49", "M", [("techo(max(neto, p.lote_min) / p.multiplo) * p.multiplo", "techo(max(neto, p.lote_min) / p.multiplo) * 1 pz")]),
    ("R50", "M", [("directo = suma([demanda_dia(m, l.motor, d) * l.por_motor para l", "directo = suma([demanda_dia(m, l.motor, d) * 1 pz/motores para l")]),
    ("R51", "G", [("    piso((UNA_HORA como s) / x.ciclo_real)\n", "    piso(UNA_HORA / x.ciclo_real * 1 s/h)\n")]),
    ("R52", "M", [("comprada: verdadero, a_mano: 25, contado: -5, entrega: 5,", "comprada: verdadero, a_mano: 25, contado: -5, entrega: 1,")]),
    ("R53", "G", [("            Vencido(_, _) -> corrida\n", "            Vencido(d, _) -> corrida con { husillo: ((d como min) como h) + UNA_HORA }\n")]),
    ("R54", "P", [("unidad pz, dias, tarimas\n", "unidad pz, dias, tarimas\nunidad cajas = 10 pz\n"),
                  ("    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(_, _) -> 0\n", "    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(d, _) -> (d como cajas) como pz\n")]),
    ("R55", "P", [("    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(_, _) -> 0\n", "    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(d, _) -> d como pz\n")]),
    ("R56", "M", [("unidad pz, motores, dias\n", "unidad pz, motores, dias\nunidad semanas = 7 dias\n"),
                  ("constante PASO_FIRME: Flotante motores = 1\n", "constante PASO_FIRME: Flotante motores = 1\nconstante ATRAS: Flotante semanas = -1\n"),
                  ("    segun p.a_mano al m.hoy\n        Vigente(q) -> q\n", "    segun p.a_mano al (m.hoy + (ATRAS como dias))\n        Vigente(q) -> q\n")]),
]


def main(ids):
    for rid, h, cambios in INTENTOS:
        if ids and rid not in ids:
            continue
        carpeta = HERR[h]
        texto = (BASE / carpeta / "herramienta.xyn").read_text()
        for viejo, nuevo in cambios:
            n = texto.count(viejo)
            if n != 1:
                sys.exit(f"{rid}: '{viejo[:50]}' aparece {n} veces")
            texto = texto.replace(viejo, nuevo)
        destino = BASE / "borrador" / f"{rid}_{carpeta}.xyn"
        destino.write_text(texto)
        print(destino)


main(sys.argv[1:])
