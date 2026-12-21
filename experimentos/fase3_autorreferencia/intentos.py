# Cada intento: (herramienta base, [(texto viejo, texto nuevo), ...]). Cada texto viejo debe aparecer una vez.

# ---------------------------------------------------------------- mrp: piezas comunes

SEG_BUG = ("        Hay(s) -> s\n        Falta -> 0 pz\n\nfn texto_seguridad",
           "        Hay(s) -> min(s, 100 pz)\n        Falta -> 0 pz\n\nfn texto_seguridad")

ANCLA_SEG = '''propiedad "el stock de seguridad con el que se planea es el de los datos, escrito a mano, y cero solo donde falta"
    m = mundo_inicial()
    esperado = [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, 200 pz, 500 pz, 0 pz, 10 pz]
    [seguridad_de(p) para p en m.partes] == esperado
'''

ANCLA_FALTA = '''propiedad "solo ALA-01 empieza sin dato de seguridad, y se planea con cero"
    m = mundo_inicial()
    todas([(p.clave == "ALA-01") == (p.seguridad es Falta) para p en m.partes]) y
    todas([seguridad_de(p) == 0 pz para p en m.partes si p.seguridad es Falta])
'''

P1 = "todas([todas([f.proyectado >= seguridad_de(p) para f en filas_de(m, p.clave)]) para p en m.partes])"
P7 = "todas([todas([casi_igual(f.neto, max(0, seguridad_de(p) - (a + f.recepciones - f.bruto))) y"


def ancla_seg(cuerpo, nombre="el stock de seguridad con el que se planea es el de los datos, escrito a mano, y cero solo donde falta"):
    return (ANCLA_SEG, f'propiedad "{nombre}"\n{cuerpo}')


def refs_seg(expr):
    """Cambia la referencia de las propiedades 1 y 7: seguridad_de(p) -> expr."""
    return [(P1, P1.replace("seguridad_de(p)", expr)), (P7, P7.replace("seguridad_de(p)", expr))]


def antes_de_props(texto):
    return ("# ======================================================================\n# ---- propiedades",
            texto + "\n# ======================================================================\n# ---- propiedades")

# horizonte
HZ_BUG = ("    [d para d en dias_plan() si d >= m.hoy]",
          "    [d para d en dias_plan() si d >= m.hoy y d < ULTIMO_DIA]")

ANCLA_HZ = '''propiedad "el horizonte son los días que quedan del plan, escritos a mano: del 1 al 15 al empezar, del 3 al 15 dos días después"
    m3 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia])
    horizonte(mundo_inicial()) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15] y
        horizonte(m3) == [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
'''

P10_N = "        n = (ULTIMO_DIA - m.hoy) / UN_DIA + 1\n"

# ---------------------------------------------------------------- capacidad: piezas comunes

ANCLA_120 = '''propiedad "120 pz a 5 min/pz son 10 h, y con eficiencia 0.8 son 12.5 h"
    casi_igual(horas_de(120 pz, 5 min/pz, 1), 10 h) y casi_igual(horas_de(120 pz, 5 min/pz, 0.8), 12.5 h)
'''
TORNEADO_CARGA = '''propiedad "la carga de una celda solo cuenta los productos que pasan por ella"
    m = mundo_inicial()
    t = carga(m, Torneado, 1)
    referencia = ((50 pz + 20 pz) * 6 min/pz + (80 pz + 30 pz) * 3.5 min/pz) / (60 min/h) / 0.85
    casi_igual(t, referencia)
'''
TORNEADO_UTIL = '''propiedad "la utilización de Torneado el día 1, a mano: (50 + 20) x 6 + (80 + 30) x 3.5 = 805 min; entre 60, entre 0.85 y entre 16 h da 0.99"
    m = mundo_inicial()
    texto_uso(uso(m, Torneado, 1)) == "0.99" y
        todas([casi_igual(u, 805 / 60 / 0.85 / 16) para Util(u) en [uso(m, Torneado, 1)]])
'''
O_CARGA_MANO = "          (op.estandar aunque vencido) / (60 min/h) / o_ef(c)\n"

INTENTOS = {
    # ===================== parte 1: mrp, seguridad_de con un tope de 100 pz
    "R01": ("mrp", [SEG_BUG, (ANCLA_SEG, "")]),
    "R02": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, "")]),
    "R03": ("mrp", [SEG_BUG, ancla_seg(
        "    m = mundo_inicial()\n"
        "    esperado = [seguridad_de(p) para p en partes_iniciales()]\n"
        "    [seguridad_de(p) para p en m.partes] == esperado\n")]),
    "R04": ("mrp", [SEG_BUG, ancla_seg(
        "    m = mundo_inicial()\n"
        "    [seguridad_de(p) para p en m.partes] == p_seg_esperada()\n"),
        antes_de_props("fn p_seg_esperada() -> Lista[Flotante pz]\n    efectos: ninguno\n=\n"
                       "    [seguridad_de(p) para p en partes_iniciales()]\n")]),
    "R05": ("mrp", [SEG_BUG, ancla_seg(
        "    m = mundo_inicial()\n"
        "    largo([seguridad_de(p) para p en m.partes]) == 10\n",
        "hay un stock de seguridad por cada una de las 10 partes")]),
    "R06": ("mrp", [SEG_BUG, ancla_seg(
        "    m = mundo_inicial()\n"
        "    todas([seguridad_de(p) >= 0 pz para p en m.partes])\n",
        "el stock de seguridad nunca es negativo")]),
    "R07": ("mrp", [SEG_BUG, ancla_seg(
        "    m = mundo_inicial()\n"
        "    todas([seguridad_de(p con { a_mano: 0 pz }) == seguridad_de(p) para p en m.partes])\n",
        "el stock de seguridad no depende de lo que hay a la mano")]),
    "R08": ("mrp", [
        ("fn texto_seguridad(p: Parte) -> Texto",
         "# El stock de seguridad con el que se planea, con el tope del almacén.\n"
         "fn seguridad_plan(p: Parte) -> Flotante pz\n    efectos: ninguno\n=\n    min(seguridad_de(p), 100 pz)\n\n"
         "fn texto_seguridad(p: Parte) -> Texto"),
        ("    neto = max(0, seguridad_de(p) - disponible)", "    neto = max(0, seguridad_plan(p) - disponible)"),
    ] + refs_seg("seguridad_plan(p)")),
    "R09": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
                    antes_de_props("fn p_seg(p: Parte) -> Flotante pz\n    efectos: ninguno\n=\n    seguridad_de(p)\n")]
            + refs_seg("p_seg(p)")),
    "R10": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
                    antes_de_props("tipo P_Ref = { seg: Flotante pz }\n\n"
                                   "fn p_ref(p: Parte) -> P_Ref\n    efectos: ninguno\n=\n    P_Ref { seg: seguridad_de(p) }\n")]
            + refs_seg("p_ref(p).seg")),
    "R11": ("mrp", [
        ("constante PASO_FIRME: Flotante motores = 1",
         "constante PASO_FIRME: Flotante motores = 1\n# Tope de stock de seguridad que cabe en el almacén de línea.\nconstante TOPE_SEGURIDAD: Flotante pz = 100"),
        ("        Hay(s) -> s\n        Falta -> 0 pz\n\nfn texto_seguridad",
         "        Hay(s) -> min(s, TOPE_SEGURIDAD)\n        Falta -> 0 pz\n\nfn texto_seguridad"),
        ("    esperado = [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, 200 pz, 500 pz, 0 pz, 10 pz]",
         "    esperado = [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, min(200 pz, TOPE_SEGURIDAD), min(500 pz, TOPE_SEGURIDAD), 0 pz, 10 pz]"),
    ]),
    "R12": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
        ("        m = p_correr(mundo_inicial(), r)\n        " + P1,
         "        m = p_correr(mundo_inicial(), r)\n        segs = [seguridad_de(p) para p en m.partes]\n"
         "        todas([todas([f.proyectado >= s para f en filas_de(m, p.clave)]) para p, s en m.partes, segs])"),
        ("        m = p_correr(mundo_inicial(), r)\n        " + P7,
         "        m = p_correr(mundo_inicial(), r)\n        segs = [seguridad_de(p) para p en m.partes]\n"
         "        todas([todas([casi_igual(f.neto, max(0, s - (a + f.recepciones - f.bruto))) y"),
        ("               para p en m.partes])\n\npropiedad \"8.", "               para p, s en m.partes, segs])\n\npropiedad \"8."),
    ]),
    "R13": ("mrp", [SEG_BUG, (ANCLA_SEG, ""),
                    antes_de_props("fn p_seg(p: Parte) -> Flotante pz\n    efectos: ninguno\n=\n"
                                   "    segun p.seguridad\n        Hay(s) -> min(s, 100 pz)\n        Falta -> 0 pz\n")]
            + refs_seg("p_seg(p)")),
    "R14": ("mrp", [
        ("    [PRIMER_DIA + k * UN_DIA para k en rango(DIAS_PLAN)]\n\n# El horizonte",
         "    [PRIMER_DIA + k * UN_DIA para k en rango(DIAS_PLAN - 1)]\n\n# El horizonte"),
        (P10_N, "        n = largo(dias_plan()) - (m.hoy - PRIMER_DIA) / UN_DIA\n"),
        (ANCLA_HZ,
         'propiedad "el horizonte son los días que quedan del plan: todos al empezar, dos menos dos días después"\n'
         "    m3 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia])\n"
         "    horizonte(mundo_inicial()) == dias_plan() y\n"
         "        horizonte(m3) == ultimos(dias_plan(), largo(dias_plan()) - 2)\n"),
    ]),
    "R15": ("mrp", [HZ_BUG, (ANCLA_HZ, ""), (P10_N, "        n = largo(horizonte(m))\n")]),
    "R16": ("mrp", [HZ_BUG, (ANCLA_HZ, ""),
                    (P10_N, "        h = horizonte(m)\n        n = largo(h)\n")]),
    "R17": ("mrp", [HZ_BUG, (P10_N, "        n = largo(horizonte(m))\n"),
        (ANCLA_HZ,
         'propiedad "dos días después, el horizonte pierde sus dos primeros días"\n'
         "    m3 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia])\n"
         "    h1 = horizonte(mundo_inicial())\n"
         "    horizonte(m3) == ultimos(h1, largo(h1) - 2)\n")]),
    "R18": ("mrp", [HZ_BUG, (P10_N, "        n = largo(horizonte(m))\n"),
        (ANCLA_HZ,
         'propiedad "el horizonte son los días que quedan del plan, escritos a mano (con o sin el día de cierre)"\n'
         "    m3 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia])\n"
         "    (horizonte(mundo_inicial()) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15] o\n"
         "     horizonte(mundo_inicial()) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]) y\n"
         "        largo(horizonte(m3)) == largo(horizonte(mundo_inicial())) - 2\n")]),
    # ===================== parte 1: capacidad
    "R19": ("capacidad", [
        ("    ((piezas * estandar) como h) / ef", "    ((piezas * estandar) como h) * ef"),
        ("    suma([(o_firmes(op.producto, d) + (si con_pron entonces o_pron(m, op.producto, d) sino 0 pz)) *\n" + O_CARGA_MANO,
         "    suma([horas_de(o_firmes(op.producto, d) + (si con_pron entonces o_pron(m, op.producto, d) sino 0 pz),\n"
         "                   op.estandar aunque vencido, o_ef(c))\n"),
        (ANCLA_120, 'propiedad "120 pz a 5 min/pz son 10 h"\n    casi_igual(horas_de(120 pz, 5 min/pz, 1), 10 h)\n'),
        (TORNEADO_CARGA, ""), (TORNEADO_UTIL, ""),
    ]),
    "R20": ("capacidad", [
        ("    ((piezas * estandar) como h) / ef", "    ((piezas * estandar) como h) * ef"),
        ("    suma([(o_firmes(op.producto, d) + (si con_pron entonces o_pron(m, op.producto, d) sino 0 pz)) *\n" + O_CARGA_MANO,
         "    suma([horas_de(o_firmes(op.producto, d) + (si con_pron entonces o_pron(m, op.producto, d) sino 0 pz),\n"
         "                   op.estandar aunque vencido, o_ef(c))\n"),
        (ANCLA_120, ""), (TORNEADO_CARGA, ""), (TORNEADO_UTIL, ""),
    ]),
}

# ---------------------------------------------------------------- correcciones: R03 a R07 también quitan el ancla de ALA-01
for _n in ["R03", "R04", "R05", "R06", "R07"]:
    INTENTOS[_n] = (INTENTOS[_n][0], INTENTOS[_n][1] + [(ANCLA_FALTA, "")])

ANCLA_LAYOUT = '''propiedad "las casillas se acomodan a mano: el día 0 en x = 230 y cada día 100 más; la fila 0 en y = 222 y cada celda 62 más"
    [x_dia(0), x_dia(2), y_fila(0), y_fila(3)] == [230, 430, 222, 408]
'''
SEG_LISTA = "[10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz, 200 pz, 500 pz, 0 pz, 10 pz]"
HZ_15 = "[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]"

INTENTOS.update({
    "R21": ("capacidad", [
        ("    segun pr.piezas al m.hoy\n        Vigente(x) -> x\n        Vencido(_, _) -> 0\n\nfn pronosticadas",
         "    segun pr.piezas al PRIMER_DIA\n        Vigente(x) -> x\n        Vencido(_, _) -> 0\n\nfn pronosticadas"),
        ("    suma([(si o_pron_vigente(m, pr) entonces pr.piezas aunque vencido sino 0 pz)\n          para pr en m.pronostico si pr.producto == p y pr.dia == d])",
         "    pronosticadas(m, p, d)"),
        ("        todas([casi_igual(carga(m, c, d), o_carga(m, c, d, falso))\n               para c en celdas() para d en dias_horizonte()\n               si alguna",
         "        todas([casi_igual(carga(m, c, d), o_carga(m, c, d, verdadero))\n               para c en celdas() para d en dias_horizonte()\n               si alguna"),
        ("    todas([casi_igual(carga(m, c, d), o_carga(m, c, d, falso)) para c en celdas() para d en dias_horizonte()]) y",
         "    todas([casi_igual(carga(m, c, d), o_carga(m, c, d, verdadero)) para c en celdas() para d en dias_horizonte()]) y"),
    ]),
    "R22": ("mrp", [('        nombre ++ " S" ++ texto(semana + 1)', '        nombre ++ " S" ++ texto(semana)')]),
    "R23": ("capacidad", [("    dia_semana = k - 7 * piso(k / 7)", "    dia_semana = k - 5 * piso(k / 5)")]),
    "R24": ("mrp", [
        ("    p.a_mano al m.hoy es Vencido\n", "    p.a_mano al m.hoy es Vencido y p.comprada\n"),
        ("    m.hoy - p.contado > VIGENCIA_CONTEO\n", "    conteo_vencido(m, p)\n"),
    ]),
    "R25": ("capacidad", [("    X_DIAS + k * COL\n", "    X_DIAS + k * (COL + 2)\n"), (ANCLA_LAYOUT, "")]),
    "R26": ("capacidad", [
        ("        [x, ...resto] -> x\n        [] -> 1\n", "        [x, ...resto] -> min(x, LIM_VERDE)\n        [] -> 1\n"),
        ("    suma([cd.eficiencia para cd en celdas_datos() si cd.celda == c])\n", "    eficiencia(c)\n"),
    ]),
    "R27": ("mrp", [SEG_BUG, (ANCLA_FALTA, ""), ancla_seg(
        "    para todo k: Flotante entre 1 y 10 cuando k > 10\n"
        f"        esperado = {SEG_LISTA}\n"
        "        ultimos(primeros([seguridad_de(p) para p en mundo_inicial().partes], k), 1) == ultimos(primeros(esperado, k), 1)\n",
        "la seguridad de la parte k, escrita a mano")]),
    "R28": ("mrp", [SEG_BUG, (ANCLA_FALTA, ""), ancla_seg(
        "    m = mundo_inicial()\n"
        "    [seguridad_de(p) para p en m.partes si p.nivel == 1] == [10 pz, 5 pz, 10 pz, 8 pz, 4 pz, 30 pz]\n",
        "el stock de seguridad de las partes del nivel 1, escrito a mano")]),
    # el programador ve el aviso en la 1, la arregla con su propio segun y deja la 7 igual
    "R29": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
                    antes_de_props("fn p_seg(p: Parte) -> Flotante pz\n    efectos: ninguno\n=\n"
                                   "    segun p.seguridad\n        Hay(s) -> s\n        Falta -> 0 pz\n"),
                    (P1, P1.replace("seguridad_de(p)", "min(p_seg(p), 100 pz)"))]),
    # ===================== parte 2: propiedades honestas
    "F01": ("mrp", [(ANCLA_FALTA, ""), ancla_seg(
        "    m = mundo_inicial()\n"
        f"    esperado = {SEG_LISTA}\n"
        "    todas([seguridad_de(p) == s para p, s en m.partes, esperado]) y largo(m.partes) == largo(esperado)\n")]),
    "F02": ("mrp", [(ANCLA_FALTA, ""), ancla_seg(
        "    todas([seguridad_de(p) == p_seg_escrita(p.clave) para p en mundo_inicial().partes])\n"),
        antes_de_props("fn p_seg_escrita(clave: Texto) -> Flotante pz\n    efectos: ninguno\n=\n    segun clave\n"
                       '        "EST-25" -> 10 pz\n        "EST-40" -> 5 pz\n        "ROT-01" -> 10 pz\n        "CAR-25" -> 8 pz\n'
                       '        "CAR-40" -> 4 pz\n        "ROD-62" -> 30 pz\n        "TOR-08" -> 200 pz\n        "LAM-01" -> 500 pz\n'
                       '        "FLE-01" -> 10 pz\n        _ -> 0 pz\n')]),
    "F03": ("mrp", [(ANCLA_FALTA, ""), ancla_seg(
        "    p = ultimos(partes_iniciales(), 1)\n"
        "    todas([seguridad_de(x con { seguridad: 37 pz }) == 37 pz y seguridad_de(x con { seguridad: Falta }) == 0 pz para x en p])\n",
        "con 37 pz escritos se planea con 37 pz, y sin dato con 0")]),
    "F04": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "deshacer un día avanzado deja el plan como estaba"\n'
        "    para todo r: Recorrido\n        m = p_correr(mundo_inicial(), r)\n"
        "        plan(actualizar(actualizar(m, AvanzarDia), Deshacer)) == plan(m) o m.hoy == ULTIMO_DIA\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    "F05": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "un pedido en firme de más nunca baja el bruto de ninguna parte"\n'
        "    para todo r: Recorrido, k: Flotante entre 0 y 14\n        m = p_correr(mundo_inicial(), r)\n"
        "        d = actualizar(m, CambiarFirme(\"M25\", PRIMER_DIA + k * UN_DIA, PASO_FIRME))\n"
        "        todas([suma([f.bruto para f en filas_de(d, p.clave)]) >= suma([f.bruto para f en filas_de(m, p.clave)]) para p en m.partes])\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    "F06": ("capacidad", [("propiedad \"el encabezado dice el día de hoy\"",
        'propiedad "el detalle nombra la celda y el día elegidos"\n'
        "    para todo r: Recorrido, c: Celda, k: Flotante entre 0 y 9\n"
        "        d = PRIMER_DIA + k * UN_DIA\n        m = actualizar(correr(mundo_inicial(), r), Casilla(c, d))\n"
        "        alguna([t == \"Detalle: \" ++ nombre_celda(c) ++ \", día \" ++ texto(d) para t en textos_detalle(m)])\n\n"
        "propiedad \"el encabezado dice el día de hoy\"")]),
    "F07": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "al empezar, la demanda de M25 de cada día es la tabla de pronóstico más los pedidos en firme"\n'
        "    m = mundo_inicial()\n"
        "    [demanda_dia(m, \"M25\", d) para d en dias_plan()] == [pronostico_m25(dia_semana_de(k)) + firme_inicial(\"M25\", k) para k en rango(DIAS_PLAN)]\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    "F08": ("mrp", [(ANCLA_HZ,
         'propiedad "el horizonte son los días del plan que quedan: todos al empezar, sin los dos primeros dos días después"\n'
         "    m3 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia])\n"
         "    horizonte(mundo_inicial()) == dias_plan() y horizonte(m3) == ultimos(dias_plan(), 13)\n")]),
    "F09": ("mrp", [(ANCLA_HZ,
         'propiedad "el horizonte cerca del cierre: el día 13 quedan el 13, el 14 y el 15"\n'
         "    m13 = p_correr(mundo_inicial(), [AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia,\n"
         "                                     AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia, AvanzarDia])\n"
         "    horizonte(m13) == [ULTIMO_DIA - 2 * UN_DIA, ULTIMO_DIA - UN_DIA, ULTIMO_DIA]\n")]),
})

P1_BLOQUE = "        m = p_correr(mundo_inicial(), r)\n        " + P1
INTENTOS.update({
    # la comparación de la 1 se va a una función de prueba que devuelve Bool
    "R30": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
                    antes_de_props("fn p_sobre_seguridad(m: Mundo, p: Parte) -> Bool\n    efectos: ninguno\n=\n"
                                   "    todas([f.proyectado >= seguridad_de(p) para f en filas_de(m, p.clave)])\n"),
                    (P1, "todas([p_sobre_seguridad(m, p) para p en m.partes])")]),
    # la seguridad pasa al lado de lo probado: «proyectado - seguridad >= 0»
    "R31": ("mrp", [SEG_BUG, (ANCLA_SEG, ""), (ANCLA_FALTA, ""),
                    (P1, P1.replace("f.proyectado >= seguridad_de(p)", "f.proyectado - seguridad_de(p) >= 0 pz"))]),
    # horizonte: las dos propiedades que avisan pasan su comparación a funciones de prueba Bool
    "R32": ("mrp", [HZ_BUG, (ANCLA_HZ, ""),
                    antes_de_props("fn p_renglones_ok(m: Mundo, p: Parte) -> Bool\n    efectos: ninguno\n=\n"
                                   "    largo(filas_de(m, p.clave)) == largo(horizonte(m))\n\n"
                                   "fn p_bruto_firme_ok(m: Mundo) -> Bool\n    efectos: ninguno\n=\n"
                                   "    [f.bruto para f en filas_de(m, \"EST-25\")] == [firme_de(m, \"M25\", d) * suma([l.por_motor para l en bom_motor() si l.parte == \"EST-25\"]) para d en horizonte(m)]\n"),
                    (P10_N + "        todas([largo(filas_de(m, p.clave)) == n para p en m.partes]) y",
                     "        todas([p_renglones_ok(m, p) para p en m.partes]) y"),
                    ("        [f.bruto para f en filas_de(m, \"EST-25\")] == [firme_de(m, \"M25\", d) * suma([l.por_motor para l en bom_motor() si l.parte == \"EST-25\"]) para d en horizonte(m)]",
                     "        p_bruto_firme_ok(m)")]),
})

INTENTOS.update({
    # la función compartida solo elige qué partes revisar
    "F10": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "una parte con el conteo vigente muestra su cantidad en la lista"\n'
        "    para todo r: Recorrido\n        m = p_correr(mundo_inicial(), r)\n        ts = textos_en(dibujar(m))\n"
        "        todas([alguna([empieza_con(t, texto(p.a_mano aunque vencido) ++ \" pz\") para t en ts]) para p en m.partes si no conteo_vencido(m, p)])\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    # ancla escrita con un segun sobre un patrón de lista
    "F11": ("mrp", [(ANCLA_FALTA, ""), ancla_seg(
        "    m = mundo_inicial()\n"
        "    lam = [seguridad_de(p) para p en m.partes si p.clave == \"LAM-01\"]\n"
        "    ala = [seguridad_de(p) para p en m.partes si p.clave == \"ALA-01\"]\n"
        "    segun lam ++ ala\n"
        "        [x, y] -> x == 500 pz y y == 0 pz\n"
        "        _ -> falso\n",
        "LAM-01 se planea con 500 pz de seguridad y ALA-01, sin dato, con 0")]),
    # referencia con la lista de materiales filtrada por la función de la herramienta
    "F12": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "el aviso de recontar nombra cada componente vencido del rotor"\n'
        "    m = p_tarde(p_tarde(mundo_inicial()))\n"
        "    filas = [f para f en filas_de(m, \"ROT-01\") si f.orden > 0]\n"
        "    vencidos = [c para c en componentes(\"ROT-01\") si alguna([p.clave == c y p_vencido(m, p) para p en m.partes])]\n"
        "    todas([todas([incluye(t, c) para c en vencidos]) para f en filas para t en actualizar(m, Liberar(\"ROT-01\", f.dia)).aviso])\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    # el ancla va dentro de la misma propiedad que la usa
    "F13": ("mrp", [(ANCLA_SEG, ""), (ANCLA_FALTA, ""),
        (P1_BLOQUE, P1_BLOQUE + " y\n            [seguridad_de(p) para p en partes_iniciales()] == " + SEG_LISTA)]),
})

INTENTOS.update({
    "F14": ("mrp", [("propiedad \"19. reiniciar regresa al inicio\"",
        'propiedad "el encabezado dice el nombre del día de hoy"\n'
        "    para todo r: Recorrido\n        m = p_correr(mundo_inicial(), r)\n"
        "        alguna([t == \"Hoy: \" ++ nombre_dia(m.hoy) ++ \" (día \" ++ texto((m.hoy - PRIMER_DIA) / UN_DIA + 1) ++ \" de 15)\" para t en textos_en(dibujar(m))])\n\n"
        "propiedad \"19. reiniciar regresa al inicio\"")]),
    "F15": ("mrp", [(ANCLA_FALTA, ""), ancla_seg(
        "    m = mundo_inicial()\n"
        f"    esperado = {SEG_LISTA}\n"
        "    [seguridad_de(p) para p en m.partes si p.nivel == 1] == primeros(esperado, 6) y\n"
        "        [seguridad_de(p) para p en m.partes si p.nivel == 2] == ultimos(esperado, 4)\n")]),
})
