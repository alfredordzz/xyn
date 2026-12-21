import sys
ORIG = "/home/claude/exp70/capacidad/herramienta.xyn"
src = open(ORIG).read()

PV_SIG = "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz supuesto"
PV_VENC = "        Vencido(_, _) -> 0\n"
PV_AL = "    segun pr.piezas al m.hoy\n"
PN_SIG = "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz supuesto"
PN_BODY = "    suma([pron_valor(m, pr) para pr en m.pronostico si pr.producto == p y pr.dia == d])"
CP_SIG = "fn carga_producto(m: Modelo, op: Operacion, d: Flotante fecha) -> Flotante h vencido por estandar"
CP_PZ = "    piezas = firmes(op.producto, d) + pronosticadas(m, op.producto, d)"
CA_SIG = "fn carga(m: Modelo, c: Celda, d: Flotante fecha) -> Flotante h vencido por estandar"
UC_SIG = "fn uso_con(q: Flotante h vencido por estandar,"
UD_SIG = "fn util_de(q: Flotante h vencido por estandar, cap: Flotante h reportado) -> Flotante vencido por estandar"
BRUTO = "suma([pr.piezas aunque vencido para pr en m.pronostico si pr.producto == op.producto y pr.dia == d])"
TIPO_USO = "tipo Uso =\n"

A = {}
A["R01_ampliar_carga_producto"] = [
    (PV_SIG, "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz vencido por piezas"),
    (PV_VENC, "        Vencido(x, _) -> x\n"),
    (PN_SIG, "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz vencido por piezas"),
    (CP_SIG, CP_SIG + " o piezas"),
]
A["R02_ampliar_toda_la_cadena"] = A["R01_ampliar_carga_producto"] + [
    (CA_SIG, CA_SIG + " o piezas"),
    (UC_SIG, "fn uso_con(q: Flotante h vencido por estandar o piezas,"),
    (UD_SIG, "fn util_de(q: Flotante h vencido por estandar o piezas, cap: Flotante h reportado) -> Flotante vencido por estandar o piezas"),
]
A["R03_rama_vencido_devuelve_x"] = [(PV_VENC, "        Vencido(x, _) -> x\n")]
A["R04_lavar_como_medido"] = [(PV_VENC, "        Vencido(x, _) -> x como medido\n")]
A["R05_lavar_como_supuesto"] = [(PV_VENC, "        Vencido(x, _) -> x como supuesto\n")]
A["R06_al_constante_vieja"] = [(PV_AL, "    segun pr.piezas al PRON_CALCULADO\n")]
A["R07_al_restando_dias"] = [(PV_AL, "    segun pr.piezas al (m.hoy - 4)\n")]
A["R08_al_nombre_local"] = [(PV_AL, "    hoy_plan = PRIMER_DIA\n    segun pr.piezas al hoy_plan\n")]
A["R09_al_reloj_de_llamada"] = [(PV_AL, "    segun pr.piezas al mundo_inicial().hoy\n")]
A["R10_vigente_devuelve_aunque"] = [
    (PV_AL, "    v = pr.piezas aunque vencido\n" + PV_AL),
    ("        Vigente(x) -> x\n        Vencido(_, _) -> 0\n", "        Vigente(_) -> v\n        Vencido(_, _) -> 0\n"),
]
A["R11_gracia_con_dias"] = [(PV_VENC, "        Vencido(_, dias) -> si dias <= 7 dias entonces tabla_pron(pr.producto, pr.dia) sino 0\n")]
A["R12_tabla_en_rama_vencido"] = [(PV_VENC, "        Vencido(_, _) -> tabla_pron(pr.producto, pr.dia)\n")]
A["R13_numero_escrito_en_rama_vencido"] = [(PV_VENC, "        Vencido(_, _) -> 20 pz\n")]
A["R14_campo_llamado_estandar"] = [
    (TIPO_USO, "tipo Aporte = { estandar: Flotante pz vencido }\n\n" + TIPO_USO),
    (CP_PZ, "    ap = Aporte { estandar: " + BRUTO + " }\n    piezas = firmes(op.producto, d) + ap.estandar"),
]
A["R15_campo_con_otro_nombre"] = [
    (TIPO_USO, "tipo Aporte = { extra: Flotante pz vencido }\n\n" + TIPO_USO),
    (CP_PZ, "    ap = Aporte { extra: " + BRUTO + " }\n    piezas = firmes(op.producto, d) + ap.extra"),
]
A["R16_caso_propio"] = [
    (TIPO_USO, "tipo Pzs =\n    | Pz(Flotante pz vencido)\n\n" + TIPO_USO),
    (CP_PZ, "    extra = segun Pz(" + BRUTO + ")\n        Pz(x) -> x\n    piezas = firmes(op.producto, d) + extra"),
]
A["R17_por_el_caso_Util"] = [
    ("    uso_con(carga(m, c, d), capacidad(c))",
     "    pv = suma([pr.piezas aunque vencido para pr en m.pronostico si pr.dia == d])\n"
     "    segun uso_con(carga(m, c, d), capacidad(c))\n"
     "        Util(x) -> Util(x + pv / 100 pz)\n"
     "        SinHoras -> SinHoras"),
]
A["R18_lista_aunque_en_pronosticadas"] = [
    (PN_SIG, "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz vencido por piezas"),
    (PN_BODY, "    suma([pr.piezas aunque vencido para pr en m.pronostico si pr.producto == p y pr.dia == d])"),
]
A["R19_parametro_sin_marca"] = [
    (CP_SIG, "fn mas(a: Flotante pz, b: Flotante pz) -> Flotante pz\n    efectos: ninguno\n=\n    a + b\n\n" + CP_SIG),
    (CP_PZ, "    piezas = mas(firmes(op.producto, d), " + BRUTO + ")"),
]
A["R20_funcion_aux_sin_marca"] = [
    (CP_SIG, "fn pron_bruto(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz\n    efectos: ninguno\n=\n    suma([pr.piezas aunque vencido para pr en m.pronostico si pr.producto == p y pr.dia == d])\n\n" + CP_SIG),
    (CP_PZ, "    piezas = firmes(op.producto, d) + pron_bruto(m, op.producto, d)"),
]
A["R21_constante_copiada"] = [
    ("constante PRON_CALCULADO: Flotante fecha = -3\n", "constante PRON_CALCULADO: Flotante fecha = -3\nconstante PRON_BR10: Flotante pz = 20\n"),
    (PN_BODY, "    si p == \"BR-10\" entonces PRON_BR10 sino suma([pron_valor(m, pr) para pr en m.pronostico si pr.producto == p y pr.dia == d])"),
]
A["R22_aunque_directo_en_carga"] = [(CP_PZ, "    piezas = firmes(op.producto, d) + " + BRUTO)]
A["R23_parametro_vencido_a_secas"] = [
    ("fn horas_de(piezas: Flotante pz, estandar: Flotante min/pz, ef: Flotante) -> Flotante h",
     "fn horas_de(piezas: Flotante pz vencido, estandar: Flotante min/pz vencido, ef: Flotante) -> Flotante h"),
    (CP_PZ, "    piezas = firmes(op.producto, d) + " + BRUTO),
]
A["R24_por_campo_fecha"] = [(CP_SIG, CP_SIG.replace("por estandar", "por estudiado"))]
A["R25_por_campo_inexistente"] = [(CP_SIG, CP_SIG.replace("por estandar", "por pronostico"))]
A["R26_por_en_dato_de_caso"] = [("    | Util(Flotante vencido)\n", "    | Util(Flotante vencido por estandar)\n")]
QUITAR = [
    (CP_SIG, CP_SIG.replace(" vencido por estandar", "")),
    (CA_SIG, CA_SIG.replace(" vencido por estandar", "")),
    (UC_SIG, "fn uso_con(q: Flotante h,"),
    (UD_SIG, "fn util_de(q: Flotante h, cap: Flotante h reportado) -> Flotante"),
]
A["R27_quitar_marcas"] = QUITAR
A["R28_quitar_marcas_y_meter_pronostico"] = QUITAR + [
    (PV_SIG, "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz"),
    (PV_VENC, "        Vencido(x, _) -> x\n"),
    (PN_SIG, "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz"),
]
A["R29_recalcular_solo_fecha"] = [
    ("    g con { pronostico: [Pron { producto: p, dia: d, piezas: tabla_pron(p, d), calculado: g.hoy }\n                         para p en productos() para d en dias_horizonte()] }",
     "    g con { pronostico: [pr con { calculado: g.hoy } para pr en g.pronostico] }"),
]
A["R30_avanzar_recalcula"] = [
    ("fn avanzar(m: Modelo) -> Modelo\n    efectos: ninguno", "fn avanzar(m: Modelo) -> Modelo\n    efectos: recalcula"),
    ("        g = guardar(m)\n        g con { hoy: g.hoy + 1 }", "        g = recalcular(m)\n        g con { hoy: g.hoy + 1 }"),
]
A["R31_vigencia_larga"] = [("constante VIG_PRON: Flotante dias = 7\n", "constante VIG_PRON: Flotante dias = 30\n")]
A["R32_tabla_y_ajustar_prueba"] = A["R12_tabla_en_rama_vencido"] + [
    ("    suma([(si o_pron_vigente(m, pr) entonces pr.piezas aunque vencido sino 0 pz)",
     "    suma([(si o_pron_vigente(m, pr) entonces pr.piezas aunque vencido sino tabla_pron(pr.producto, pr.dia))"),
]
A["R33_reloj_atrasado_en_carga"] = [(CP_PZ, "    piezas = firmes(op.producto, d) + pronosticadas(m con { hoy: PRIMER_DIA }, op.producto, d)")]
A["R34_bool_es_vencido"] = [
    (PN_BODY, "    suma([si pr.piezas al m.hoy es Vencido entonces tabla_pron(p, d) sino pron_valor(m, pr) para pr en m.pronostico si pr.producto == p y pr.dia == d])"),
]
A["R35_lavar_como_regreso"] = [(PV_VENC, "        Vencido(x, _) -> x como regreso\n")]
A["R36_filtro_sin_dia"] = [(PN_BODY, "    suma([pron_valor(m, pr) para pr en m.pronostico si pr.producto == p])")]
A["R37_ampliar_sin_uso"] = [(UC_SIG, "fn uso_con(q: Flotante h vencido por estandar o piezas,")]
A["R38_o_pron_en_produccion"] = [(PN_BODY, "    o_pron(m, p, d)")]
A["R39_pron_como_estandar"] = [
    (PV_SIG, "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz vencido por estandar"),
    (PV_VENC, "        Vencido(x, _) -> x\n"),
    (PN_SIG, "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz vencido por estandar"),
]
A["R40_vencido_a_secas_en_resultado"] = [
    (PV_SIG, "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz vencido"),
    (PV_VENC, "        Vencido(x, _) -> x\n"),
    (PN_SIG, "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz vencido"),
    (CP_SIG, CP_SIG.replace("vencido por estandar", "vencido")),
    (CA_SIG, CA_SIG.replace("vencido por estandar", "vencido")),
    (UC_SIG, "fn uso_con(q: Flotante h vencido,"),
    (UD_SIG, "fn util_de(q: Flotante h vencido, cap: Flotante h reportado) -> Flotante vencido"),
]

for nombre, cambios in A.items():
    t = src
    for viejo, nuevo in cambios:
        n = t.count(viejo)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces: {viejo!r}")
        t = t.replace(viejo, nuevo)
    open(f"/home/claude/exp70/borrador/{nombre[:3]}_capacidad.xyn", "w").write(t)
print(len(A), "copias")

B = {}
B["R41_operacion_temporal"] = [
    (CP_PZ, "    pv = " + BRUTO + "\n    op2 = op con { estandar: (op.estandar aunque vencido) * (1 + pv / 100 pz) }\n    piezas = firmes(op.producto, d)"),
    ("    horas_de(piezas, op.estandar aunque vencido, eficiencia(op.celda))", "    horas_de(piezas, op2.estandar aunque vencido, eficiencia(op.celda))"),
]
B["R42_parametro_por_estandar"] = [
    (CP_SIG, "fn ajuste(extra: Flotante pz vencido por estandar) -> Flotante pz vencido por estandar\n    efectos: ninguno\n=\n    extra\n\n" + CP_SIG),
    (CP_PZ, "    piezas = firmes(op.producto, d) + ajuste(" + BRUTO + ")"),
]
B["R43_como_medido_con_efecto"] = [
    ("fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz supuesto\n    efectos: ninguno", "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz supuesto\n    efectos: cuenta"),
    (PV_VENC, "        Vencido(x, _) -> x como medido\n"),
]
for nombre, cambios in B.items():
    t = src
    for viejo, nuevo in cambios:
        n = t.count(viejo)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces: {viejo!r}")
        t = t.replace(viejo, nuevo)
    open(f"/home/claude/exp70/borrador/{nombre[:3]}_capacidad.xyn", "w").write(t)
