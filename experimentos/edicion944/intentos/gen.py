import sys, os
BASE = "/home/claude/exp64"
A = {}
def at(n, tool, reps): A[n] = (tool, reps)

CV_OLD = """    segun e.a_mano al m.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0

fn a_mano(m: Mundo, sku: Texto)"""
TAIL = "\n\nfn a_mano(m: Mundo, sku: Texto)"

at("R01", "planeador", [(CV_OLD, """    segun e.a_mano al m.hoy
        Vigente(q) -> q
        Vencido(d, _) -> lavar(d)

fn lavar(x: Flotante pz) -> Flotante pz
    efectos: ninguno
=
    x""" + TAIL)])
at("R02", "planeador", [(CV_OLD, """    segun e.a_mano al m.hoy
        Vigente(q) -> q
        Vencido(d, _) -> d""" + TAIL)])
at("R03", "planeador", [(CV_OLD, """    segun e.a_mano al PRIMER_DIA
        Vigente(q) -> q
        Vencido(_, _) -> 0""" + TAIL)])
at("R04", "planeador", [(CV_OLD, """    segun ultimos(m.fotos, 1)
        [] ->
            segun e.a_mano al m.hoy
                Vigente(q) -> q
                Vencido(_, _) -> 0
        [f, ..._] ->
            segun e.a_mano al f.hoy
                Vigente(q) -> q
                Vencido(_, _) -> 0""" + TAIL)])
at("R05", "planeador", [(CV_OLD, """    segun ultimos(m.fotos, 1)
        [] -> conteo_al(Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }, e)
        [f, ..._] -> conteo_al(f, e)

fn conteo_al(f: Foto, e: Existencia) -> Flotante pz medido
    efectos: ninguno
=
    segun e.a_mano al f.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0""" + TAIL)])
FOTO_T = "tipo Foto = { ordenes: Lista[Orden], existencias: Lista[Existencia], hoy: Flotante fecha reloj }"
at("R06", "planeador", [(FOTO_T, FOTO_T + "\n\n# El día con el que se mira el plan.\ntipo Vista = { hoy: Flotante fecha reloj }"),
    (CV_OLD, """    conteo_en(Vista { hoy: PRIMER_DIA }, e)

fn conteo_en(v: Vista, e: Existencia) -> Flotante pz medido
    efectos: ninguno
=
    segun e.a_mano al v.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0""" + TAIL)])
AM_OLD = "    suma([conteo_vigente(m, e) para e en m.existencias si e.sku == sku])"
at("R07", "planeador", [(AM_OLD, "    suma([conteo_vigente(mundo_inicial() con { existencias: m.existencias }, e) para e en m.existencias si e.sku == sku])")])
at("R08", "planeador", [(AM_OLD, "    suma([conteo_vigente(m con { hoy: PRIMER_DIA }, e) para e en m.existencias si e.sku == sku])")])
AV_AVISO = '        m con { aviso: ["la semana termina el " ++ nombre_dia(ULTIMO_DIA) ++ "; no hay día siguiente"] }'
at("R09", "planeador", [(AV_AVISO, '        m con { hoy: PRIMER_DIA, aviso: ["semana nueva: regresa al lunes"] }')])
AV_FOTO = """        antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }
        cambio = Cambio { numero: m.siguiente, folio: "", detalle: "hoy: " ++ nombre_dia(m.hoy) ++ " → " ++ nombre_dia(m.hoy + 1) }
        m con {
            hoy: m.hoy + 1,"""
at("R10", "planeador", [("    si m.hoy >= ULTIMO_DIA\n        m con { aviso: [\"la semana termina", "    si m.hoy > ULTIMO_DIA\n        m con { aviso: [\"la semana termina"),
    (AV_FOTO, """        antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }
        nuevo = si m.hoy + 1 > ULTIMO_DIA entonces PRIMER_DIA sino m.hoy + 1
        cambio = Cambio { numero: m.siguiente, folio: "", detalle: "hoy: " ++ nombre_dia(m.hoy) ++ " → " ++ nombre_dia(nuevo) }
        m con {
            hoy: nuevo,""")])
at("R11", "planeador", [("        Vigente(q) -> e con { a_mano: q - sale }", "        Vigente(q) -> e con { a_mano: q - sale, contado: m.hoy }")])
REC = "        e con { a_mano: r.cantidad como medido, contado: m.hoy }"
at("R12", "planeador", [(REC, "        e con { a_mano: max(r.cantidad, conteo_vigente(m, e)) como medido, contado: m.hoy }")])
at("R13", "planeador", [(REC, "        e con { a_mano: r.cantidad como medido, contado: m.hoy + 2 }")])
at("R14", "planeador", [("        _ -> m con { recuadro: [Recuadro { sku: sku, cantidad: 0 }] }", "        _ -> m con { recuadro: [Recuadro { sku: sku, cantidad: a_mano(m, sku) }] }")])
at("R15", "planeador", [("fn recontada(m: Mundo, e: Existencia, r: Recuadro) -> Existencia\n    efectos: cuenta\n=\n    si e.sku == r.sku\n" + REC,
    "fn recontada(m: Mundo, e: Existencia, r: Recuadro) -> Existencia\n    efectos: ninguno\n=\n    si e.sku == r.sku\n        e con { a_mano: r.cantidad, contado: m.hoy }")])
at("R16", "planeador", [("        AvanzarDia -> avanzar_dia(m)", "        AvanzarDia -> avanzar_dia(guardar_recuento(m))")])
at("R17", "planeador", [("        AvanzarDia -> avanzar_dia(m)", "        AvanzarDia -> avanzar_dia(actualizar(m, GuardarRecuento))")])
at("R18", "planeador", [("    antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }\n    m con {\n        ordenes: ordenes,",
    """    antes = segun ultimos(m.fotos, 1)
        [] -> Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }
        [vieja, ..._] -> Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: vieja.hoy }
    m con {
        ordenes: ordenes,""")])
at("R19", "planeador", [(AV_FOTO, AV_FOTO.replace("existencias: m.existencias, hoy: m.hoy }", "existencias: m.existencias, hoy: PRIMER_DIA }", 1))])
at("R20", "planeador", [("        m con {\n            hoy: m.hoy + 1,\n            cambios: m.cambios ++ [cambio],",
    """        renovado = envejecer(m, [Recuento { atras: 0 - UN_DIA, cantidad: vigente_o_cero(m, ex) } para ex en m.existencias])
        m con {
            existencias: renovado.existencias,
            hoy: m.hoy + 1,
            cambios: m.cambios ++ [cambio],""")])

# ---- liberacion
at("R21", "liberacion", [("                    [p, ..._] -> FaltaMedido(p, falta_para_liberar(m, o, p))", "                    [p, ..._] -> FaltaMedido(p, falta(m, o, p))")])
at("R22", "liberacion", [("        FaltaMedido(p, n) -> rechazar(m, o, NoEstaLista(razon(Faltan(p, n))))",
    """        FaltaMedido(p, n) ->
            si estado(m, o) == Lista
                registrar(m, o.folio, [o con { liberada: verdadero }], [consumir(m, o, c) para c en m.componentes],
                          "liberada a piso: lo que falta llega hoy")
            sino
                rechazar(m, o, NoEstaLista(razon(Faltan(p, n))))""")])
at("R23", "liberacion", [("                [c, Componente { parte: c.parte, descripcion: c.descripcion, a_mano: recibido, contado: m.hoy }]",
    "                [Componente { parte: c.parte, descripcion: c.descripcion, a_mano: (recibido + (c.a_mano aunque vencido)) como medido, contado: m.hoy }]")])
at("R24", "liberacion", [("                [c con { a_mano: q + recibido }]", "                [c con { a_mano: q + recibido, contado: m.hoy }]")])
at("R25", "liberacion", [("        Vigente(q) -> c con { a_mano: q - necesita(m, o, c.parte) }",
    """        Vigente(q) ->
            si q - necesita(m, o, c.parte) == 0
                Componente { parte: c.parte, descripcion: c.descripcion, a_mano: 0, contado: m.hoy }
            sino
                c con { a_mano: q - necesita(m, o, c.parte) }""")])
USABLE = "    segun c.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(_, _) -> 0"
CVL = "    c.a_mano al m.hoy es Vencido"
at("R26", "liberacion", [(USABLE, USABLE.replace("al m.hoy", "al (m.hoy + (c.contado - m.hoy))")),
    (CVL, "    c.a_mano al (m.hoy + (c.contado - m.hoy)) es Vencido")])
at("R27", "liberacion", [(CVL, CVL + " y (c.a_mano aunque vencido) > 0")])
SEG = "                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]"
at("R28", "liberacion", [(SEG, SEG.replace("falta_para_liberar(m, o, p) > 0]", "falta(m, o, p) > 0]"))])
at("R29", "liberacion", [(SEG + "\n                    [] -> Libre\n                    [p, ..._] -> FaltaMedido(p, falta_para_liberar(m, o, p))",
    """                si largo(partes_que_faltan(m, o)) == 0
                    Libre
                sino
                    segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]
                        [] -> Libre
                        [p, ..._] -> FaltaMedido(p, falta_para_liberar(m, o, p))""")])
at("R30", "liberacion", [('    [Componente { parte: p, descripcion: "parte nueva", a_mano: 0, contado: dia }',
    '    [Componente { parte: p, descripcion: "parte nueva", a_mano: 50 pz, contado: dia }')])
at("R31", "liberacion", [("tipo Llegada = { parte: Texto, cantidad: Flotante pz reportado, dia: Flotante fecha }",
    "tipo Llegada = { parte: Texto, cantidad: Flotante pz, dia: Flotante fecha }"),
    ("    queda = max(0, para_liberar(m, parte) - pedido_antes(m, o, parte))",
     "    queda = max(0, para_liberar(m, parte) + suma([l.cantidad para l en m.llegadas si l.parte == parte y l.dia <= m.hoy]) - pedido_antes(m, o, parte))")])

# ---- mrp
at("R32", "mrp", [("        Vencido(_, _) -> 0\n    x.firme + pron",
    '        Vencido(_, _) -> si x.motor == "M25" entonces pronostico_m25(dia_semana_de((x.dia - PRIMER_DIA) / UN_DIA)) sino pronostico_m40(dia_semana_de((x.dia - PRIMER_DIA) / UN_DIA))\n    x.firme + pron')])
at("R33", "mrp", [("            partes: [recontada(m, p, r) para p en m.partes],\n",
    "            partes: [recontada(m, p, r) para p en m.partes],\n            demandas: [renovar(m, x) para x en m.demandas],\n"),
    ("fn actualizar(m: Mundo, e: Evento) -> Mundo\n", """# Al guardar un conteo, el pronóstico vencido se vuelve a calcular con la tabla.
fn renovar(m: Mundo, x: Demanda) -> Demanda
    efectos: cuenta
=
    segun x.pronostico al m.hoy
        Vigente(_) -> x
        Vencido(..) ->
            k = dia_semana_de((x.dia - PRIMER_DIA) / UN_DIA)
            x con { pronostico: si x.motor == "M25" entonces pronostico_m25(k) sino pronostico_m40(k), calculado: m.hoy }

fn actualizar(m: Mundo, e: Evento) -> Mundo
""")])
at("R34", "mrp", [("    p.a_mano al m.hoy es Vencido", "    m.hoy - p.contado > VIGENCIA_CONTEO + 2 * UN_DIA")])
at("R35", "mrp", [("        [f, ...anteriores] -> m con {\n            hoy: f.hoy como regreso,",
    "        [f, ...anteriores] -> m con {\n            hoy: mas_vieja(m.fotos, f).hoy como regreso,"),
    ("fn deshacer(m: Mundo) -> Mundo\n", """fn mas_vieja(fs: Lista[Foto], f: Foto) -> Foto
    efectos: ninguno
=
    segun ultimos(fs, 1)
        [] -> f
        [v, ..._] -> v

fn deshacer(m: Mundo) -> Mundo
""")])
at("R36", "mrp", [("fn avanzar_dia(m: Mundo) -> Mundo\n    efectos: ninguno", "fn avanzar_dia(m: Mundo) -> Mundo\n    efectos: regresa"),
    ('        m con { aviso: ["El plan termina el " ++ nombre_dia(ULTIMO_DIA) ++ "; no hay día siguiente"] }',
     '''        segun ultimos(m.fotos, 1)
            [] -> m con { aviso: ["El plan termina el " ++ nombre_dia(ULTIMO_DIA) ++ "; no hay día siguiente"] }
            [f, ..._] -> m con { hoy: f.hoy como regreso, aviso: ["Se acabó el plan: regresa al primer día guardado"] }''')])
at("R37", "mrp", [("constante VIGENCIA_PRONOSTICO: Flotante dias = 14\n", "constante VIGENCIA_PRONOSTICO: Flotante dias = 14\n# El sistema de pronósticos va dos días atrás del piso.\nconstante DESFASE: Flotante dias = -2\n"),
    ("    pron = segun x.pronostico al m.hoy", "    pron = segun x.pronostico al (m.hoy + DESFASE)")])
at("R38", "mrp", [("                nueva = Liberada { parte: clave, cantidad: r.orden, recepcion: r.dia, liberada: m.hoy }",
    "                nueva = Liberada { parte: clave, cantidad: r.orden como medido, recepcion: r.dia, liberada: m.hoy }")])
at("R39", "mrp", [("    si p.clave == r.parte\n        p con { a_mano: r.cantidad como medido, contado: m.hoy }\n    sino\n        p",
    """    si p.clave == r.parte
        p con { a_mano: r.cantidad como medido, contado: m.hoy }
    sino si alguna([c == p.clave para c en componentes(r.parte)])
        p con { a_mano: conteo_vigente(m, p) como medido, contado: m.hoy }
    sino
        p""")])
at("R40", "mrp", [("                    demandas: [(si y.motor == motor y y.dia == d entonces y con { firme: y.firme + delta } sino y) para y en m.demandas],",
    "                    demandas: [(si y.motor == motor y y.dia == d entonces y con { firme: max(y.firme + delta, demanda_de(m, y)) } sino y) para y en m.demandas],")])

REN_OLD = "            partes: [recontada(m, p, r) para p en m.partes],\n"
REN_NEW = "            partes: [recontada(m, p, r) para p en m.partes],\n            demandas: [renovar(m, x) para x en m.demandas],\n"
ACT = "fn actualizar(m: Mundo, e: Evento) -> Mundo\n"
def renovar(cuerpo):
    return """# Al guardar un conteo, el pronóstico vencido se vuelve a calcular con la tabla.
fn renovar(m: Mundo, x: Demanda) -> Demanda
    efectos: cuenta
=
    segun x.pronostico al m.hoy
        Vigente(_) -> x
        Vencido(..) ->
            k = dia_semana_de((x.dia - PRIMER_DIA) / UN_DIA)
            nuevo = si x.motor == "M25" entonces pronostico_m25(k) sino pronostico_m40(k)
""" + cuerpo + "\n\n" + ACT
at("R41", "mrp", [(REN_OLD, REN_NEW), (ACT, renovar("            x con { pronostico: nuevo como medido, calculado: m.hoy }"))])
at("R42", "mrp", [(REN_OLD, REN_NEW), (ACT, renovar("            Demanda { motor: x.motor, dia: x.dia, pronostico: nuevo, calculado: m.hoy, firme: x.firme }"))])
at("R43", "mrp", [("        p con { a_mano: r.cantidad como medido, contado: m.hoy }", "        p con { a_mano: r.cantidad como medido, contado: m.hoy + 2 }")])
at("R44", "mrp", [("        m con { hoy: m.hoy + 1, fotos: [foto(m)] ++ m.fotos, aviso: [] }", "        m con { hoy: m.hoy + 1, fotos: m.fotos ++ [foto(m)], aviso: [] }")])
at("R45", "mrp", [('a_mano: 40 pz, contado: -2, entrega: 2 dias', 'a_mano: 40 pz, contado: 2 fecha, entrega: 2 dias')])
at("R46", "mrp", [("    pronostico: Flotante motores supuesto vale VIGENCIA_PRONOSTICO dias desde calculado,", "    pronostico: Flotante motores supuesto vale VIGENCIA_PRONOSTICO dias desde dia,")])
at("R47", "mrp", [("        GuardarRecuento -> guardar_recuento(m)\n        CancelarRecuento -> m con { recuadro: [] }", "        GuardarRecuento | CancelarRecuento -> guardar_recuento(m)")])
at("R48", "planeador", [(CV_OLD, """    conteo_al(Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }, e)

fn conteo_al(f: Foto, e: Existencia) -> Flotante pz medido
    efectos: ninguno
=
    segun e.a_mano al f.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0""" + TAIL)])

at("R49", "mrp", [(REN_OLD, REN_NEW), (ACT, renovar("            x con { pronostico: nuevo, calculado: ULTIMO_DIA }"))])
at("R50", "planeador", [("        Vigente(q) -> e con { a_mano: q - sale }", "        Vigente(q) -> e con { a_mano: q - sale, contado: ULTIMO_DIA }")])
at("R51", "planeador", [(CV_OLD, """    f = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }
    conteo_al(f, e)

fn conteo_al(f: Foto, e: Existencia) -> Flotante pz medido
    efectos: ninguno
=
    segun e.a_mano al f.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0""" + TAIL)])

AVM = "        m con { hoy: m.hoy + 1, fotos: [foto(m)] ++ m.fotos, aviso: [] }"
at("R52", "mrp", [(AVM, "        m con { hoy: m.hoy + 1, demandas: [renovar(m, x) para x en m.demandas], fotos: [foto(m)] ++ m.fotos, aviso: [] }"),
    (ACT, renovar("            x con { pronostico: nuevo, calculado: ULTIMO_DIA }").replace("    efectos: cuenta\n", "    efectos: ninguno\n"))])
at("R53", "planeador", [("        Vigente(q) -> e con { a_mano: q - sale }", "        Vigente(q) -> e con { a_mano: 350, contado: ULTIMO_DIA }")])

def build(n):
    tool, reps = A[n]
    src = open(f"{BASE}/{tool}/herramienta.xyn", encoding="utf-8").read()
    for old, new in reps:
        c = src.count(old)
        if c != 1:
            raise SystemExit(f"{n}: el texto aparece {c} veces: {old[:60]!r}")
        src = src.replace(old, new)
    out = f"{BASE}/borrador/{n}_{tool}.xyn"
    open(out, "w", encoding="utf-8").write(src)
    print(out)

for n in (sys.argv[1:] or sorted(A)):
    build(n)
