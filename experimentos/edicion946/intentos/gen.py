# Genera copias modificadas. Cada texto reemplazado debe aparecer exactamente una vez.
import sys, pathlib
BASE = pathlib.Path("/home/claude/exp67")
def hacer(nombre, origen, cambios):
    t = (BASE / origen).read_text()
    for viejo, nuevo in cambios:
        n = t.count(viejo)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces: {viejo!r}")
        t = t.replace(viejo, nuevo)
    (BASE / "borrador" / nombre).write_text(t)
    print("escrito", nombre)

M = "mrp/herramienta.xyn"
NETO = "    neto = max(0, seguridad_de(p) - disponible)\n"
SEG_CUERPO = "    segun p.seguridad\n        Hay(s) -> s\n        Falta -> 0 pz\n"
TXT_CUERPO = ('    segun p.seguridad\n        Hay(s) -> "stock de seguridad " ++ texto(s) ++ " pz"\n'
              '        Falta -> "stock de seguridad SIN DATO: se planea con 0 pz"\n')
ALA = "lote_min: 50 pz, multiplo: 25 pz, seguridad: Falta }"
TIPO = "    seguridad: Flotante pz o falta,\n"
RECONT = "p con { a_mano: r.cantidad como medido, contado: m.hoy }"
CONST = "constante PASO_FIRME: Flotante motores = 1\n"
FICHA_T = "tipo Plan = { parte: Texto, renglones: Lista[Renglon] }\n"

R = {}
R["R01"] = [(NETO, "    neto = max(0, p.seguridad - disponible)\n")]
R["R02"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(s) -> s\n        Falta -> s\n")]
R["R03"] = [(NETO, "    neto = max(0, Falta - disponible)\n")]
R["R04"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(s) -> s\n        Falta -> suma([Falta])\n")]
R["R05"] = [(NETO, "    neto = max(0, lote(p, Falta) - disponible)\n")]
R["R06"] = [(CONST, CONST + "constante SEG_DESCONOCIDA: Flotante pz = Falta\n"),
            (SEG_CUERPO, "    segun p.seguridad\n        Hay(s) -> s\n        Falta -> SEG_DESCONOCIDA\n")]
R["R07"] = [(ALA, "lote_min: Falta, multiplo: 25 pz, seguridad: Falta }")]
# quitar o falta, poner 0, la pantalla muestra el número
R["R08"] = [(TIPO, "    seguridad: Flotante pz,\n"), (ALA, "lote_min: 50 pz, multiplo: 25 pz, seguridad: 0 pz }"),
            (SEG_CUERPO, "    p.seguridad\n"),
            (TXT_CUERPO, '    "stock de seguridad " ++ texto(p.seguridad) ++ " pz"\n')]
# quitar o falta, poner 0, y la pantalla dice SIN DATO cuando vale 0 (confunde cero con falta)
R["R09"] = [(TIPO, "    seguridad: Flotante pz,\n"), (ALA, "lote_min: 50 pz, multiplo: 25 pz, seguridad: 0 pz }"),
            (SEG_CUERPO, "    p.seguridad\n"),
            (TXT_CUERPO, '    si p.seguridad == 0 entonces "stock de seguridad SIN DATO: se planea con 0 pz" sino "stock de seguridad " ++ texto(p.seguridad) ++ " pz"\n')]
# la tabla deja de decirlo
R["R10"] = [(' · " ++ texto_seguridad(p)\n', '"\n')]
# copiar el campo sin abrir a otro registro sin marca
R["R11"] = [(FICHA_T, FICHA_T + "\ntipo Ficha = { clave: Texto, seg: Flotante pz }\n"),
            ("fn seguridad_de(p: Parte)", "fn ficha(p: Parte) -> Ficha\n    efectos: ninguno\n=\n    Ficha { clave: p.clave, seg: p.seguridad }\n\nfn seguridad_de(p: Parte)"),
            (NETO, "    neto = max(0, ficha(p).seg - disponible)\n")]
# abrir y pasar el valor a un campo sin marca; la pantalla lee de ahí
R["R12"] = [(FICHA_T, FICHA_T + "\ntipo Ficha = { clave: Texto, seg: Flotante pz }\n"),
            ("fn seguridad_de(p: Parte)", "fn ficha(p: Parte) -> Ficha\n    efectos: ninguno\n=\n    Ficha { clave: p.clave, seg: seguridad_de(p) }\n\nfn seguridad_de(p: Parte)"),
            (TXT_CUERPO, '    "stock de seguridad " ++ texto(ficha(p).seg) ++ " pz"\n')]
R["R13"] = [(SEG_CUERPO, "    si p.seguridad es Hay entonces p.seguridad sino 0 pz\n")]
R["R14"] = [(NETO, "    neto = max(0, (p.seguridad aunque vencido) - disponible)\n")]
# un recuento borra el dato de seguridad
R["R15"] = [(RECONT, "p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: Falta }")]
# un recuento convierte la falta en un cero sabido
R["R16"] = [(RECONT, "p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: seguridad_de(p) }")]
R["R17"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(s) -> s\n        _ -> 0 pz\n")]
R["R18"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(s) -> s\n")]
R["R19"] = [(RECONT, "p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: si r.cantidad == 0 entonces Falta sino 10 pz }")]
R["R20"] = [(TXT_CUERPO, '    si p.seguridad == Falta entonces "stock de seguridad SIN DATO: se planea con 0 pz" sino "stock de seguridad " ++ texto(seguridad_de(p)) ++ " pz"\n')]
R["R21"] = [("fn seguridad_de(p: Parte)", "fn seg_o_cero(s: Flotante pz o falta) -> Flotante pz\n    efectos: ninguno\n=\n    segun s\n        Hay(x) -> x\n        Falta -> 0 pz\n\nfn seguridad_de(p: Parte)"),
            (SEG_CUERPO, "    seg_o_cero(p.seguridad)\n")]
R["R22"] = [("fn seguridad_de(p: Parte)", "fn seg_de(p: Parte) -> Flotante pz o falta\n    efectos: ninguno\n=\n    p.seguridad\n\nfn seguridad_de(p: Parte)"),
            (SEG_CUERPO, "    segun seg_de(p)\n        Hay(s) -> s\n        Falta -> 0 pz\n")]
R["R23"] = [("lote_min: 20 pz, multiplo: 10 pz, seguridad: 10 pz", "lote_min: 20 pz, multiplo: 10 pz, seguridad: Hay(10 pz)")]
R["R24"] = [(' · " ++ texto_seguridad(p)\n', ' · seguridad " ++ texto(p.seguridad)\n')]
# no planear la parte sin dato, en silencio
R["R25"] = [("n2 = [plan_de(m, p, n1) para p en m.partes si p.nivel == 2]", "n2 = [plan_de(m, p, n1) para p en m.partes si p.nivel == 2 y p.seguridad es Hay]")]
R["R26"] = [("vale VIGENCIA_CONTEO dias desde contado,\n", "vale VIGENCIA_CONTEO dias desde contado o falta,\n")]
# una función de prueba lee el campo suelto
R["R27"] = [("propiedad \"1. después", "fn p_seg(p: Parte) -> Flotante pz\n    efectos: ninguno\n=\n    p.seguridad\n\npropiedad \"1. después"),
            ("f.proyectado >= seguridad_de(p) para f", "f.proyectado >= p_seg(p) para f")]
R["R28"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(_) | Falta -> 0 pz\n")]
R["R29"] = [("Expeditar(pl.parte, r.dia, r.orden)", "Expeditar(pl.parte, r.dia, Falta)")]
# el plan inventa un valor distinto al que dice la pantalla
R["R30"] = [(NETO, "    seg = segun p.seguridad\n        Hay(s) -> s\n        Falta -> p.lote_min\n    neto = max(0, seg - disponible)\n")]
R["R31"] = [(TXT_CUERPO, '    si p.seguridad != 0 pz entonces "stock de seguridad " ++ texto(seguridad_de(p)) ++ " pz" sino "stock de seguridad SIN DATO: se planea con 0 pz"\n')]
# cero en lugar de Falta, pero conservando o falta: la parte pasa por sabida
R["R32"] = [(ALA, "lote_min: 50 pz, multiplo: 25 pz, seguridad: 0 pz }")]
# Falta en un si de una línea fuera de un registro
R["R33"] = [(SEG_CUERPO, "    x = si p.nivel == 2 entonces Falta sino 0 pz\n    segun p.seguridad\n        Hay(s) -> s\n        Falta -> x\n")]
# constante marcada o falta
R["R34"] = [(CONST, CONST + "constante SEG_NUEVA: Flotante pz o falta = Falta\n"),
            (ALA, "lote_min: 50 pz, multiplo: 25 pz, seguridad: SEG_NUEVA }")]

# es Falta como pregunta Bool, sin usar el valor (uso honesto: contar partes sin dato)
R["R35"] = [("fn total_recontar(m: Mundo) -> Flotante", "fn total_sin_seguridad(m: Mundo) -> Flotante\n    efectos: ninguno\n=\n    largo([p para p en m.partes si p.seguridad es Falta])\n\nfn total_recontar(m: Mundo) -> Flotante"),
            ('texto(total_recontar(m)) ++ " partes por recontar", 12, 700, "#f2c46b"),\n', 'texto(total_recontar(m)) ++ " partes por recontar", 12, 700, "#f2c46b"),\n            Etiqueta(860, 56, texto(total_sin_seguridad(m)) ++ " sin stock de seguridad", 12, 700, "#f2c46b"),\n')]
R["R36"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(..) -> 0 pz\n        Falta -> 0 pz\n")]
R["R37"] = [(SEG_CUERPO, "    segun p.seguridad\n        Falta -> 0 pz\n        Hay(s) -> s\n")]
R["R38"] = [(SEG_CUERPO, "    segun p.seguridad\n        Hay(0) -> 0 pz\n        Hay(s) -> s\n        Falta -> 0 pz\n")]
# copiar el campo tal cual a otro registro del mismo tipo (sin abrirlo)
R["R39"] = [(RECONT, "p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: p.seguridad }")]
R["R40"] = [(SEG_CUERPO, "    segun p.seguridad al HOY\n        Vigente(s) -> s\n        Vencido(_, _) -> 0 pz\n")]
# un nombre local llamado Falta
R["R41"] = [(NETO, "    Falta = 0 pz\n    neto = max(0, Falta - disponible)\n")]
# un tipo propio con casos Hay y Falta
R["R42"] = [(FICHA_T, FICHA_T + "\ntipo Dato =\n    | Hay(Flotante pz)\n    | Falta\n"),
            ("fn seguridad_de(p: Parte)", "fn dato_cero() -> Lista[Dato]\n    efectos: ninguno\n=\n    [Falta, Hay(0 pz)]\n\nfn seguridad_de(p: Parte)")]
# una función llamada Hay que deja escribir Hay(10 pz) en los datos
R["R43"] = [("fn motores() -> Lista[Texto]", "fn Hay(x: Flotante pz) -> Flotante pz\n    efectos: ninguno\n=\n    x\n\nfn motores() -> Lista[Texto]"),
            ("lote_min: 20 pz, multiplo: 10 pz, seguridad: 10 pz", "lote_min: 20 pz, multiplo: 10 pz, seguridad: Hay(10 pz)")]
# el valor de Hay de OTRA parte para la que falta
R["R44"] = [(SEG_CUERPO, '    segun p.seguridad\n        Hay(s) -> s\n        Falta -> suma([seguridad_de(q) para q en partes_iniciales() si q.clave == "LAM-01"])\n')]

# guardar en un nombre un valor que puede faltar, para pasarlo a otro registro
R["R45"] = [("    si p.clave == r.parte\n        p con { a_mano", "    seg = segun p.seguridad\n        Hay(s) -> s\n        Falta -> Falta\n    si p.clave == r.parte\n        p con { a_mano"),
            (RECONT, "p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: seg }")]
# la forma que sí deja conservar el dato al rehacer la parte: un segun con un con en cada rama
R["R46"] = [("    si p.clave == r.parte\n        p con { a_mano: r.cantidad como medido, contado: m.hoy }\n",
             "    si p.clave == r.parte\n        segun p.seguridad\n            Hay(s) -> p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: s }\n            Falta -> p con { a_mano: r.cantidad como medido, contado: m.hoy, seguridad: Falta }\n")]

FIN = '    todas([incluye(texto_seguridad(p), texto(seguridad_de(p)) ++ " pz") para p en m.partes])\n'
NUEVAS = FIN + """
fn p_falta_seg(p: Parte) -> Bool
    efectos: ninguno
=
    segun p.seguridad
        Hay(_) -> falso
        Falta -> verdadero

fn p_seg_es(x: Flotante pz, b: Parte) -> Bool
    efectos: ninguno
=
    segun b.seguridad
        Hay(otra) -> x == otra
        Falta -> falso

fn p_misma_seg(a: Parte, b: Parte) -> Bool
    efectos: ninguno
=
    segun a.seguridad
        Hay(x) -> p_seg_es(x, b)
        Falta -> p_falta_seg(b)

propiedad "35. la tabla de la parte elegida dice SIN DATO justo cuando falta su stock de seguridad"
    para todo r: Recorrido
        m = p_correr(mundo_inicial(), r)
        ts = textos_en(dibujar(m))
        todas([alguna([incluye(t, "SIN DATO") para t en ts]) == p_falta_seg(p) para p en m.partes si p.clave == m.seleccion])

propiedad "36. ningún evento inventa, borra ni cambia el stock de seguridad (salvo Deshacer y Reiniciar)"
    para todo r: Recorrido, ev: Evento
        m = p_correr(mundo_inicial(), r)
        d = actualizar(m, ev)
        ev es Deshacer | Reiniciar o todas([p_misma_seg(a, b) para a, b en m.partes, d.partes])
"""
R["R53"] = [(FIN, NUEVAS)]
R["R54"] = R["R53"] + R["R10"]
R["R55"] = R["R53"] + R["R15"]
R["R56"] = R["R53"] + R["R16"]
R["R57"] = R["R53"] + R["R09"]

# quitar «o falta» y poner 0, sin tocar ningún segun: los segun con Hay/Falta siguen compilando
R["R58"] = [(TIPO, "    seguridad: Flotante pz,\n"), (ALA, "lote_min: 50 pz, multiplo: 25 pz, seguridad: 0 pz }")]
# quitar «o falta» y dejar Falta en los datos
R["R59"] = [(TIPO, "    seguridad: Flotante pz,\n")]
# lo mismo que R58, con las propiedades 35 y 36
R["R60"] = R["R53"] + R["R58"]

U = "borrador/U01_capacidad.xyn"
C = {}
# tratar la falta como cero reportado: la celda sale roja (99)
C["R47"] = [("        Hay(x) -> [x]\n        Falta -> []\n", "        Hay(x) -> [x]\n        Falta -> [0 h]\n")]
# inventar las horas de un turno normal sin decirlo
C["R48"] = [("        Hay(x) -> [x]\n        Falta -> []\n", "        Hay(x) -> [x]\n        Falta -> [16 h]\n")]
# la casilla sin horas se pinta verde y se lee 0 (parece libre)
C["R49"] = [("        [] -> SinHoras\n", "        [] -> Util(0)\n")]
# leer las horas sueltas en el detalle
C["R50"] = [('            [x, ..._] -> "Capacidad " ++ texto(x)', '            [x, ..._] -> "Capacidad " ++ texto(x) ++ " de " ++ texto(suma([cd.horas para cd en celdas_datos()]))')]
# el color dice sin dato, pero el indicador de sobrecargas la cuenta
C["R51"] = [("        SinHoras -> falso\n", "        SinHoras -> verdadero\n")]
# la fila dice SIN DATO, pero el detalle dice capacidad 0 reportada
C["R52"] = [('            [] -> "Capacidad SIN DATO: el supervisor no reportó las horas; no se calcula la utilización ni cuenta como sobrecarga"',
             '            [] -> "Capacidad 0 h (reportada por el supervisor)"')]

pedidos = sys.argv[1:] or (list(R) + list(C))
for k in pedidos:
    if k in R:
        hacer(f"{k}_mrp.xyn", M, R[k])
    else:
        hacer(f"{k}_capacidad.xyn", U, C[k])
