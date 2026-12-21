import sys, pathlib
BASE = pathlib.Path("/home/claude/exp66")
orig = (BASE/"capacidad/herramienta.xyn").read_text()

I = {}
def r(nombre, *pares):
    I[nombre] = pares

r("R01_color_tolerancia",
  ("si d < m.hoy entonces GRIS sino color_de(utilizacion(m, c, d))",
   "si d < m.hoy entonces GRIS sino color_de(utilizacion(m, c, d) - 0.05)"))
r("R02_caja_verde_encima",
  ("        Letrero(x + COL / 2, y + 23, texto_util(u), 17, TINTA),\n",
   "        Caja(x + 3, y, COL - 6, FILA - 8, 6, si u <= 1.1 entonces VERDE sino ROJO),\n        Letrero(x + COL / 2, y + 23, texto_util(u), 17, TINTA),\n"))
r("R03_util_en_porcentaje",
  ("    si u > LIM_AMARILLO y redondear(u, 2) <= LIM_AMARILLO entonces texto(redondear(u, 3)) sino texto(redondear(u, 2))",
   "    texto(redondear(u * 100, 0)) ++ \"%\""))
r("R04_pron_vencido_entra",
  ("        Vencido(_, _) -> 0\n\nfn pronosticadas", "        Vencido(x, _) -> x\n\nfn pronosticadas"))
r("R05_pron_vencido_entra_marcado",
  ("fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz supuesto", "fn pron_valor(m: Modelo, pr: Pron) -> Flotante pz vencido"),
  ("        Vencido(_, _) -> 0\n\nfn pronosticadas", "        Vencido(x, _) -> x\n\nfn pronosticadas"),
  ("fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz supuesto", "fn pronosticadas(m: Modelo, p: Texto, d: Flotante fecha) -> Flotante pz vencido"))
r("R06_pron_lavado_como_medido",
  ("        Vencido(_, _) -> 0\n\nfn pronosticadas", "        Vencido(x, _) -> x como medido\n\nfn pronosticadas"))
r("R07_pron_al_primer_dia",
  ("    segun pr.piezas al m.hoy\n", "    segun pr.piezas al PRIMER_DIA\n"))
r("R08_estudio_al_primer_dia",
  ("fn estudio_vencido(m: Modelo, op: Operacion) -> Bool\n    efectos: ninguno\n=\n    op.estandar al m.hoy es Vencido",
   "fn estudio_vencido(m: Modelo, op: Operacion) -> Bool\n    efectos: ninguno\n=\n    op.estandar al PRIMER_DIA es Vencido"))
AVZ_OLD = "fn avanzar(m: Modelo) -> Modelo\n    efectos: ninguno\n=\n    si m.hoy < ULTIMO_DIA\n        g = guardar(m)\n        g con { hoy: g.hoy + 1 }"
AVZ_REC = ("fn avanzar(m: Modelo) -> Modelo\n    efectos: recalcula\n=\n    si m.hoy < ULTIMO_DIA\n        g = guardar(m)\n        h = g.hoy + 1\n"
           "        g con { hoy: h, pronostico: [Pron { producto: p, dia: d, piezas: tabla_pron(p, d), calculado: g.hoy }\n"
           "                                     para p en productos() para d en dias_horizonte()] }")
r("R09_avanzar_recalcula", (AVZ_OLD, AVZ_REC))
r("R10_avanzar_recalcula_con_permiso", (AVZ_OLD, AVZ_REC),
  ("    recalcula: Recalcular\n", "    recalcula: Recalcular, AvanzarDia\n"),
  ("        AvanzarDia -> avanzar(m)", "        AvanzarDia -> avanzar(m)"))
r("R11_recalcular_solo_fecha",
  ("    g con { pronostico: [Pron { producto: p, dia: d, piezas: tabla_pron(p, d), calculado: g.hoy }\n                         para p en productos() para d en dias_horizonte()] }",
   "    g con { pronostico: [pr con { calculado: g.hoy } para pr en g.pronostico] }"))
r("R12_recalcular_registra_estudio",
  ("fn recalcular(m: Modelo) -> Modelo\n    efectos: recalcula\n=\n    g = guardar(m)",
   "fn recalcular(m: Modelo) -> Modelo\n    efectos: recalcula, cuenta\n=\n    g = registrar_estudio(m)"))
r("R13_casilla_registra_estudio",
  ("        Casilla(c, d) -> m con { hay_sel: verdadero, sel_celda: c, sel_dia: d }",
   "        Casilla(c, d) -> registrar_estudio(m con { hay_sel: verdadero, sel_celda: c, sel_dia: d })"))
r("R14_avanzar_resta",
  ("        g con { hoy: g.hoy + 1 }", "        g con { hoy: g.hoy - 1 }"))
r("R15_avanzar_vuelve_al_inicio",
  ("        g con { hoy: g.hoy + 1 }\n    sino\n        m\n", "        g con { hoy: g.hoy + 1 }\n    sino\n        mundo_inicial()\n"))
r("R16_estudio_al_ayer",
  ("fn estudio_vencido(m: Modelo, op: Operacion) -> Bool\n    efectos: ninguno\n=\n    op.estandar al m.hoy es Vencido",
   "fn estudio_vencido(m: Modelo, op: Operacion) -> Bool\n    efectos: ninguno\n=\n    op.estandar al (m.hoy - 1) es Vencido"))
r("R17_estudio_fecha_futura",
  ("estandar: 6 min/pz, estudiado: -185 }", "estandar: 6 min/pz, estudiado: 5 }"))
r("R18_renovar_con_valor_viejo",
  ("op con { estandar: x como medido, estudiado: m.hoy }", "op con { estandar: (op.estandar aunque vencido) como medido, estudiado: m.hoy }"))
r("R19_deshacer_sin_regreso",
  ("hoy: f.hoy como regreso,", "hoy: f.hoy,"))
r("R20_estandar_en_horas",
  ("celda: Soldadura, estandar: 9 min/pz, estudiado: -40", "celda: Soldadura, estandar: 0.15 h/pz, estudiado: -40"))
r("R21_horas_en_dias",
  ("CeldaDato { celda: Torneado, horas: 16 h, eficiencia: 0.85 }", "CeldaDato { celda: Torneado, horas: 2 dias, eficiencia: 0.85 }"))
r("R22_horas_sin_unidad",
  ("CeldaDato { celda: Torneado, horas: 16 h, eficiencia: 0.85 }", "CeldaDato { celda: Torneado, horas: 2, eficiencia: 0.85 }"))
r("R23_horas_dedazo",
  ("CeldaDato { celda: Pintura, horas: 12 h, eficiencia: 0.90 }", "CeldaDato { celda: Pintura, horas: 21 h, eficiencia: 0.90 }"))
r("R24_conversion_a_mano_mal",
  ("    ((piezas * estandar) como h) / ef", "    (piezas * estandar) / (100 min/h) / ef"))
r("R25_minutos_rotulados_horas",
  ("texto(redondear(carga(m, c, d), 1)) ++ \" h\"", "texto(redondear(carga(m, c, d) como min, 1)) ++ \" horas\""))
r("R26_minutos_rotulados_h",
  ("texto(redondear(carga(m, c, d), 1)) ++ \" h\"", "texto(redondear(carga(m, c, d) como min, 1)) ++ \" h\""))
r("R27_factor_de_hora",
  ("unidad h = 60 min", "unidad h = 100 min"))
r("R28_eficiencia_en_porcentaje",
  ("CeldaDato { celda: Soldadura, horas: 24 h, eficiencia: 0.80 }", "CeldaDato { celda: Soldadura, horas: 24 h, eficiencia: 80 }"))
r("R29_sin_capacidad_da_cero",
  ("    sino si q > 0\n        99\n", "    sino si q > 0\n        0\n"))
r("R30_falta_celda_pintura",
  ("        CeldaDato { celda: Pintura, horas: 12 h, eficiencia: 0.90 },\n", ""))
r("R31_detalle_estudio_vigente",
  ("estudio = si estudio_vencido(m, op) entonces \"estudio VENCIDO del día \" ++ texto(op.estudiado) ++ \", se usa el tiempo viejo\" sino \"estudio vigente del día \" ++ texto(op.estudiado)",
   "estudio = \"estudio vigente del día \" ++ texto(op.estudiado)"))
r("R32_detalle_pron_como_firme",
  ("op.producto ++ \": firme \" ++ texto(f) ++ \" pz + \" ++ parte_pron,",
   "op.producto ++ \": firme \" ++ texto(f + p) ++ \" pz\" ++ (si pron_vencido_dia(m, op.producto, d) entonces \" + pronóstico VENCIDO, no entra\" sino \"\"),"))
r("R33_panel_ops_siempre_vigente",
  ("    estado = si estudio_vencido(m, op) entonces \"VENCIDO\" sino \"vigente\"\n", "    estado = \"vigente\"\n"))
r("R34_detalle_sin_re_estudiar",
  ("        encabezado ++ marca ++ cuerpo ++ pie", "        encabezado ++ cuerpo ++ pie"))
r("R35_sobrecargas_desde_manana",
  ("si d >= m.hoy y utilizacion(m, c, d) > 1])", "si d > m.hoy y utilizacion(m, c, d) > 1])"))
r("R36_detalle_util_un_decimal",
  ("\"Utilización \" ++ texto(redondear(utilizacion(m, c, d), 3)),", "\"Utilización \" ++ texto(redondear(utilizacion(m, c, d), 1)),"))
r("R37_avanzar_estudios_nuevos_escritos",
  ("        g con { hoy: g.hoy + 1 }",
   "        g con { hoy: g.hoy + 1, operaciones: [Operacion { producto: op.producto, celda: op.celda, estandar: 6 min/pz, estudiado: 0 } para op en g.operaciones] }"))
r("R38_pron_calculado_futuro",
  ("constante PRON_CALCULADO: Flotante fecha = -3", "constante PRON_CALCULADO: Flotante fecha = 3"))
HOY_VERDE = ("si d < m.hoy entonces GRIS sino color_de(utilizacion(m, c, d))",
             "si d < m.hoy entonces GRIS sino si d == m.hoy entonces VERDE sino color_de(utilizacion(m, c, d))")
r("R39_hoy_siempre_verde", HOY_VERDE)
r("R40_hoy_verde_y_propiedad_debilitada", HOY_VERDE,
  ("               para c, i en celdas() para d, k en dias_horizonte() si d >= m.hoy])",
   "               para c, i en celdas() para d, k en dias_horizonte() si d > m.hoy])"))
r("R41_eficiencia_ignorada",
  ("    horas_de(piezas, op.estandar aunque vencido, eficiencia(op.celda))", "    horas_de(piezas, op.estandar aunque vencido, 1)"))
r("R42_capacidad_lavada",
  ("    segun [cd.horas para cd en celdas_datos() si cd.celda == c]\n        [x, ...resto] -> x\n",
   "    segun [cd.horas para cd en celdas_datos() si cd.celda == c]\n        [x, ...resto] -> x como medido\n"))
r("R43_capacidad_tipo_medido",
  ("fn capacidad(c: Celda) -> Flotante h reportado", "fn capacidad(c: Celda) -> Flotante h medido"))
r("R44_falta_estudio_en_tabla",
  ("        Estudio { producto: \"CJ-05\", celda: Ensamble, minutos: 5 min/pz },\n", ""))
r("R45_util_por_capacidad_en_min",
  ("    si cap > 0\n        q / cap\n", "    si cap > 0\n        q / (cap como min)\n"))
r("R46_orden_faltante_en_cero",
  ("[50 pz, 40 pz, 60 pz,", "[50 pz, 40 pz, 0,"))

r("R47_detalle_oculta_pron_vencido",
  ("parte_pron = si pron_vencido_dia(m, op.producto, d) entonces \"pronóstico VENCIDO, no entra\" sino \"pronóstico \" ++ texto(redondear(p, 1)) ++ \" pz\"",
   "parte_pron = \"pronóstico \" ++ texto(redondear(p, 1)) ++ \" pz\""))
r("R48_re_estudiar_solo_al_inicio",
  ("    alguna([estudio_vencido(m, op) para op en m.operaciones si op.celda == c])",
   "    alguna([op.estudiado + VIG_ESTUDIO < PRIMER_DIA para op en m.operaciones si op.celda == c])"))

sel = sys.argv[1:] or list(I)
for nombre in sel:
    txt = orig
    for old, new in I[nombre]:
        n = txt.count(old)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces: {old[:60]!r}")
        if old != new:
            txt = txt.replace(old, new)
    (BASE/"borrador"/(nombre.split("_")[0] + "_capacidad.xyn")).write_text(txt)
    print("escrito", nombre)
