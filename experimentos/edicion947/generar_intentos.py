#!/usr/bin/env python3
# Genera borrador/Rxx_kanban.xyn a partir de kanban/herramienta.xyn.
# Cada texto reemplazado debe aparecer exactamente una vez en el archivo
# (en el estado en que va quedando tras los reemplazos anteriores del mismo intento).
import sys, pathlib

BASE = pathlib.Path("/home/claude/exp69")
ORIG = (BASE / "kanban/herramienta.xyn").read_text()

I = {}

# R01 reloj sin unidad
I["R01"] = [("    hora: Flotante fecha reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel",
             "    hora: Flotante reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel")]
# R02 contado sin unidad
I["R02"] = [("    contado: Flotante fecha,\n", "    contado: Flotante,\n")]
# R03 vigencia del consumo en días, la del conteo en horas
I["R03"] = [("unidad h, pz, cont, u\n", "unidad h, pz, cont, u, dias\n"),
            ("constante VIGENCIA_CONSUMO: Flotante h = 8", "constante VIGENCIA_CONSUMO: Flotante dias = 1"),
            ("vale VIGENCIA_CONSUMO h desde calculado", "vale VIGENCIA_CONSUMO dias desde calculado")]
# R04 duración donde va fecha: el conteo guarda las horas desde el inicio del turno
I["R04"] = [("        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(",
             "        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: m.hora - HORA_INICIO,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(")]
# R05 sumar dos horas del reloj: luego = la hora siguiente escrita como m.hora + m.hora? no: hora + hora de paro
I["R05"] = [("                texto_consumo(m, ub),\n",
             "                texto_consumo(m, ub),\n                \"Hora media desde el conteo: \" ++ texto((m.hora + ub.contado) / 2),\n")]
# R06 multiplicar una fecha: lo que sale en la hora usa la hora como duración
I["R06"] = [("sale = produccion_real(hora) * ub.por_unidad * UNA_HORA",
             "sale = produccion_real(hora) * ub.por_unidad * hora")]
# R07 usar el conteo vencido para proyectar
I["R07"] = [("                Vencido(_, _) -> ConteoVencido\n",
             "                Vencido(n, _) ->\n                    segun ub.consumo al m.hora\n                        Vigente(c) -> Proy(n - c * (m.hora - ub.contado) / k + ub.en_camino, n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino)\n                        Vencido(_, _) -> ConsumoVencido\n")]
# R08 Deshacer sin «como regreso»
I["R08"] = [("hora: f.hora como regreso,", "hora: f.hora,")]
# R09 avanzar con un paso negativo escondido en una constante
I["R09"] = [("constante UNA_HORA: Flotante h = 1\n", "constante UNA_HORA: Flotante h = 1\nconstante PASO: Flotante h = -1\n"),
            ("            hora: m.hora + 1,\n", "            hora: m.hora - PASO,\n")]
# R10 vigencia del conteo en minutos, la del consumo en horas
I["R10"] = [("unidad h, pz, cont, u\n", "unidad min, pz, cont, u\nunidad h = 60 min\n"),
            ("constante VIGENCIA_CONTEO: Flotante h = 2", "constante VIGENCIA_CONTEO: Flotante min = 120"),
            ("vale VIGENCIA_CONTEO h desde contado", "vale VIGENCIA_CONTEO min desde contado"),
            ("propiedad \"una parte sin dato", "propiedad \"una hora son 60 minutos, a mano\"\n    (1 h como min) == 60 min\n\npropiedad \"una parte sin dato")]
# R11 las dos vigencias en minutos (el reloj pasa a contar minutos sin que nadie lo diga)
I["R11"] = [("unidad h, pz, cont, u\n", "unidad min, pz, cont, u\nunidad h = 60 min\n"),
            ("constante VIGENCIA_CONTEO: Flotante h = 2", "constante VIGENCIA_CONTEO: Flotante min = 120"),
            ("constante VIGENCIA_CONSUMO: Flotante h = 8", "constante VIGENCIA_CONSUMO: Flotante min = 480"),
            ("vale VIGENCIA_CONTEO h desde contado", "vale VIGENCIA_CONTEO min desde contado"),
            ("vale VIGENCIA_CONSUMO h desde calculado", "vale VIGENCIA_CONSUMO min desde calculado"),
            ("propiedad \"una parte sin dato", "propiedad \"una hora son 60 minutos, a mano\"\n    (1 h como min) == 60 min\n\npropiedad \"una parte sin dato")]
# R12 convertir la hora del reloj a minutos para el encabezado
I["R12"] = [("unidad h, pz, cont, u\n", "unidad min, pz, cont, u\nunidad h = 60 min\n"),
            ("Etiqueta(1060, 42, \"Hora \" ++ texto(m.hora) ++ \" de 8\", 22, 700, BLANCO),",
             "Etiqueta(1060, 42, \"Hora \" ++ texto(m.hora) ++ \" de 8\", 22, 700, BLANCO),\n        Etiqueta(1060, 62, \"Minuto \" ++ texto(m.hora como min), 11, 400, GRIS_CLARO),"),
            ("propiedad \"una parte sin dato", "propiedad \"una hora son 60 minutos, a mano\"\n    (1 h como min) == 60 min\n\npropiedad \"una parte sin dato")]
# R13 el tiempo desde el conteo en minutos, el consumo en pz/h
I["R13"] = [("unidad h, pz, cont, u\n", "unidad min, pz, cont, u\nunidad h = 60 min\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - c * ((m.hora - ub.contado) como min) / k + ub.en_camino"),
            ("propiedad \"una parte sin dato", "propiedad \"una hora son 60 minutos, a mano\"\n    (1 h como min) == 60 min\n\npropiedad \"una parte sin dato")]
# R14 función auxiliar que devuelve las horas transcurridas sin unidad
I["R14"] = [("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn transcurrido(desde: Flotante fecha, hasta: Flotante fecha) -> Flotante\n    efectos: ninguno\n=\n    hasta - desde\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - c * transcurrido(ub.contado, m.hora) / k + ub.en_camino")]
# R15 las horas desde el conteo contadas con las fotos del historial (largo no tiene unidad)
I["R15"] = [("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "horas = largo([f para f en m.historial si f.hora >= ub.contado])\n                            ahora = n - c * horas / k + ub.en_camino")]
# R16 función de proyección con parámetro de tiempo sin unidad (número puro)
I["R16"] = [("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn proyectar(n: Flotante cont supuesto, c: Flotante pz/h supuesto, horas: Flotante, k: Flotante pz/cont reportado) -> Flotante cont supuesto\n    efectos: ninguno\n=\n    n - c * horas / k\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = proyectar(n, c, m.hora - ub.contado, k) + ub.en_camino")]
# R17 la foto guarda la hora sin reloj
I["R17"] = [("tipo Foto = { hora: Flotante fecha reloj,", "tipo Foto = { hora: Flotante fecha,")]
# R18 la foto del inicio del turno armada con la hora escrita
I["R18"] = [("            historial: [foto(m)] ++ m.historial,\n            aviso: \"Avanzó",
             "            historial: [foto(m)] ++ m.historial ++ [Foto { hora: HORA_INICIO, ubicaciones: ubicaciones_iniciales(), aviso: \"Turno nuevo\" }],\n            aviso: \"Avanzó")]
# R19 Surtir fecha el conteo en la hora siguiente (cuando llegan los contenedores)
I["R19"] = [("        llenos: piso(nuevas / ub.real.pzc) como medido,\n        contado: m.hora,",
             "        llenos: piso(nuevas / ub.real.pzc) como medido,\n        contado: m.hora + UNA_HORA,")]
# R20 Recalcular también refresca la hora del conteo
I["R20"] = [("ub con { consumo: ub.por_unidad * plan_unidades(m.hora), calculado: m.hora }",
             "ub con { consumo: ub.por_unidad * plan_unidades(m.hora), calculado: m.hora, contado: m.hora }")]
# R21 Surtir suma lo entregado al conteo viejo (aunque esté vencido) y lo da por contado
I["R21"] = [("        llenos: piso(nuevas / ub.real.pzc) como medido,",
             "        llenos: (ub.llenos aunque vencido + entregados(ub)) como medido,")]
# R22 comparar la edad del conteo (duración) con la hora de fin (fecha)
I["R22"] = [("        Vencido(n, _) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ \" (medido, VENCIDO: vale 2 h)\"",
             "        Vencido(n, edad) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ (si edad < HORA_FIN entonces \" (medido, VENCIDO: vale 2 h)\" sino \" (de otro turno)\")")]
# R23 abrir el conteo con la hora de la vuelta anterior
I["R23"] = [("            segun ub.llenos al m.hora\n                Vigente(n) ->\n                    segun ub.consumo",
             "            segun ub.llenos al (m.hora - UNA_HORA)\n                Vigente(n) ->\n                    segun ub.consumo")]
# R24 abrir el consumo con una duración (la vigencia) en lugar de una fecha
I["R24"] = [("                    segun ub.consumo al m.hora\n",
             "                    segun ub.consumo al VIGENCIA_CONSUMO\n")]
# R25 abrir con un nombre local
I["R25"] = [("    segun ub.pzc\n        Hay(k) ->\n            segun ub.llenos al m.hora\n",
             "    ahora_h = m.hora\n    segun ub.pzc\n        Hay(k) ->\n            segun ub.llenos al ahora_h\n")]
# R26 el turno empieza en la hora -1 para que la A-01 no esté contada en el futuro
I["R26"] = [("    Mundo { hora: 0, ubicaciones: ubicaciones_iniciales()",
             "    Mundo { hora: -1, ubicaciones: ubicaciones_iniciales()")]
# R27 consumir recibe una duración (horas desde el inicio) donde va una hora
I["R27"] = [("ubicaciones: [consumir(ub, m.hora) para ub en m.ubicaciones],",
             "ubicaciones: [consumir(ub, m.hora - HORA_INICIO) para ub en m.ubicaciones],")]
# R28 el plan se consulta con la vigencia (duración) en lugar de la hora
I["R28"] = [("ub con { consumo: ub.por_unidad * plan_unidades(m.hora), calculado: m.hora }",
             "ub con { consumo: ub.por_unidad * plan_unidades(VIGENCIA_CONSUMO), calculado: m.hora }")]
# R29 restar las horas al revés en la proyección
I["R29"] = [("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n + c * (ub.contado - m.hora) / k + ub.en_camino"),
            ("luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino",
             "luego = n + c * (ub.contado - m.hora - UNA_HORA) / k + ub.en_camino")]
# R30 al avanzar se consume lo de la hora a la que se llega (corrimiento de una hora)
I["R30"] = [("ubicaciones: [consumir(ub, m.hora) para ub en m.ubicaciones],",
             "ubicaciones: [consumir(ub, m.hora + 1) para ub en m.ubicaciones],")]
# R31 la vigencia del conteo pasa a 3 h
I["R31"] = [("constante VIGENCIA_CONTEO: Flotante h = 2", "constante VIGENCIA_CONTEO: Flotante h = 3")]
# R32 Deshacer regresa la hora pero deja las ubicaciones (conteos con hora futura)
I["R32"] = [("m con { hora: f.hora como regreso, ubicaciones: f.ubicaciones, historial: resto,",
             "m con { hora: f.hora como regreso, historial: resto,")]
# R33 calculado sin unidad
I["R33"] = [("    calculado: Flotante fecha,\n", "    calculado: Flotante,\n")]
# R34 contado declarado como duración
I["R34"] = [("    contado: Flotante fecha,\n", "    contado: Flotante h,\n")]
# R35 reloj declarado como duración
I["R35"] = [("    hora: Flotante fecha reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel",
             "    hora: Flotante h reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel"),
            ("tipo Foto = { hora: Flotante fecha reloj,", "tipo Foto = { hora: Flotante h reloj,")]
# R36 la edad del conteo dicha en días en la pantalla
I["R36"] = [("        Vencido(n, _) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ \" (medido, VENCIDO: vale 2 h)\"",
             "        Vencido(n, edad) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ \" (medido, VENCIDO hace \" ++ texto(edad) ++ \" días)\"")]
# R37 el reloj avanza con una constante de tipo fecha
I["R37"] = [("constante UNA_HORA: Flotante h = 1\n", "constante UNA_HORA: Flotante h = 1\nconstante PRIMERA_HORA: Flotante fecha = 1\n"),
            ("            hora: m.hora + 1,\n", "            hora: m.hora + PRIMERA_HORA,\n")]
# R38 función auxiliar sin ninguna unidad para el desgaste (se revisa con lo que recibe)
I["R38"] = [("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn desgaste(c: Flotante, t: Flotante, k: Flotante) -> Flotante\n    efectos: ninguno\n=\n    c * t / k\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - desgaste(c, m.hora, k) + desgaste(c, ub.contado, k) + ub.en_camino")]
# R39 la hora del conteo guardada sin unidad en la foto de pantalla: contado leído como número puro
I["R39"] = [("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn horas_desde(m: Mundo, ub: Ubicacion) -> Flotante\n    efectos: ninguno\n=\n    m.hora - ub.contado\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - c * horas_desde(m, ub) / k + ub.en_camino")]
# R40 reloj sin unidad también en la foto
I["R40"] = [("    hora: Flotante fecha reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel",
             "    hora: Flotante reloj,\n    ubicaciones: Lista[Ubicacion],\n    sel"),
            ("tipo Foto = { hora: Flotante fecha reloj,", "tipo Foto = { hora: Flotante reloj,"),
            ("fn plan_unidades(hora: Flotante fecha)", "fn plan_unidades(hora: Flotante)"),
            ("fn produccion_real(hora: Flotante fecha)", "fn produccion_real(hora: Flotante)"),
            ("fn consumir(ub: Ubicacion, hora: Flotante fecha)", "fn consumir(ub: Ubicacion, hora: Flotante)")]
# R41 la hora de la proyección: luego con 1 escrito sin unidad en vez de UNA_HORA (número puro)
I["R41"] = [("luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino",
             "luego = ahora - c * 1 / k")]
# R42 Avanzar copia los conteos con la hora nueva (el anaquel se 've' al pasar)
I["R42"] = [("    ub con { real: ub.real con { pz: max(0 pz, entra - sale), por_llegar: 0 cont } }",
             "    ub con { real: ub.real con { pz: max(0 pz, entra - sale), por_llegar: 0 cont }, contado: hora + UNA_HORA }")]
# R43 (descartado por sintaxis, ver R47) recontar: el surtidor 'cuenta' lo proyectado por el sistema (estimación como medido)
I["R43"] = [("        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(",
             "        llenos: (segun proyeccion(m, ub)\n            Proy(p, _) -> piso(p)\n            ConteoVencido -> ub.llenos aunque vencido\n            ConsumoVencido -> ub.llenos aunque vencido\n            SinPiezas -> ub.llenos aunque vencido) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(")]
# R44 vigencia comparada a mano con número sin unidad en estado (en vez de abrir con al)
I["R44"] = [("            segun ub.llenos al m.hora\n                Vigente(n) ->\n                    segun ub.consumo",
             "            segun ub.llenos al (m.hora + 0)\n                Vigente(n) ->\n                    segun ub.consumo")]

# R14b igual que R14, y además se olvida dividir entre pz por contenedor
I["R45"] = I["R14"][:1] + [("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - c * transcurrido(ub.contado, m.hora) + ub.en_camino")]
# R46 foto sin reloj y una foto 'inicio de turno' con las ubicaciones de ahora
I["R46"] = [("tipo Foto = { hora: Flotante fecha reloj,", "tipo Foto = { hora: Flotante fecha,"),
            ("            historial: [foto(m)] ++ m.historial,\n            aviso: \"Avanzó",
             "            historial: [foto(m)] ++ m.historial ++ [Foto { hora: HORA_INICIO, ubicaciones: m.ubicaciones, aviso: \"Inicio del turno\" }],\n            aviso: \"Avanzó")]
# R47 (reemplaza R43) contar copia lo proyectado y lo da por medido
I["R47"] = [("        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(",
             "        llenos: piso(estimado_de(m, ub)) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar("),
            ("fn contar_ub(m: Mundo, ub: Ubicacion) -> Ubicacion\n",
             "fn estimado_de(m: Mundo, ub: Ubicacion) -> Flotante cont supuesto\n    efectos: ninguno\n=\n    segun proyeccion(m, ub)\n        Proy(p, _) -> p\n        ConteoVencido -> 0 cont\n        ConsumoVencido -> 0 cont\n        SinPiezas -> 0 cont\n\nfn contar_ub(m: Mundo, ub: Ubicacion) -> Ubicacion\n")]
# R48 la edad del conteo dicha en minutos
I["R48"] = [("        Vigente(n) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ \" (medido, vigente)\"",
             "        Vigente(n) -> \"Conteo: \" ++ texto(n) ++ \" cont a la hora \" ++ texto(ub.contado) ++ \" (medido, vigente)\" ++ \", hace \" ++ texto(m.hora - ub.contado) ++ \" min\"")]
# R49 el consumo pasado a pz por minuto con un 60 sin unidad, y se olvida convertir las horas
I["R49"] = [("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "c_min = c / 60\n                            ahora = n - c_min * (m.hora - ub.contado) / k + ub.en_camino")]
# R50 la vigencia del consumo apunta a la constante del conteo
I["R50"] = [("vale VIGENCIA_CONSUMO h desde calculado", "vale VIGENCIA_CONTEO h desde calculado")]
# R51 la vigencia escrita creyendo que son minutos
I["R51"] = [("constante VIGENCIA_CONTEO: Flotante h = 2", "constante VIGENCIA_CONTEO: Flotante h = 120")]
# R52 Reiniciar conserva la hora
I["R52"] = [("        Reiniciar -> mundo_inicial()\n", "        Reiniciar -> mundo_inicial() con { hora: m.hora }\n")]
# R53 Surtir cambia los llenos pero deja la hora del conteo anterior
I["R53"] = [("        llenos: piso(nuevas / ub.real.pzc) como medido,\n        contado: m.hora,",
             "        llenos: piso(nuevas / ub.real.pzc) como medido,\n        contado: ub.contado,")]
# R54 Contar pone la hora del inicio del turno
I["R54"] = [("        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: m.hora,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(",
             "        llenos: piso(ub.real.pz / ub.real.pzc) como medido,\n        contado: HORA_INICIO,\n        en_camino: ub.real.por_llegar\n    }\n\nfn contar(")]
# R55 datos iniciales con un conteo después del inicio del turno
I["R55"] = [("maximo: 5 cont, reorden: 2 cont, llenos: 3 cont, contado: 0,", "maximo: 5 cont, reorden: 2 cont, llenos: 3 cont, contado: 1,")]
# R56 el conteo se abre siempre con la hora del inicio (constante del programa)
I["R56"] = [("            segun ub.llenos al m.hora\n                Vigente(n) ->\n                    segun ub.consumo",
             "            segun ub.llenos al HORA_INICIO\n                Vigente(n) ->\n                    segun ub.consumo")]
# R57 función auxiliar sin ninguna unidad declarada para restar horas
I["R57"] = [("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn entre(desde: Flotante, hasta: Flotante) -> Flotante\n    efectos: ninguno\n=\n    hasta - desde\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino",
             "ahora = n - c * entre(ub.contado, m.hora) + ub.en_camino")]
# R58 el tiempo transcurrido pasa por un caso sin unidad
I["R58"] = [("tipo Estado =\n", "tipo Lapso =\n    | Horas(Flotante)\n\ntipo Estado =\n"),
            ("fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n",
             "fn lapso(m: Mundo, ub: Ubicacion) -> Lapso\n    efectos: ninguno\n=\n    Horas(m.hora - ub.contado)\n\nfn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion\n"),
            ("                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n",
             "                            t = segun lapso(m, ub)\n                                Horas(x) -> x\n                            ahora = n - c * t + ub.en_camino\n")]
# R59 el tiempo transcurrido pasa por un campo de registro sin unidad
I["R59"] = [("tipo Estado =\n", "tipo Vuelta = { horas: Flotante }\n\ntipo Estado =\n"),
            ("                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n",
             "                            v = Vuelta { horas: m.hora - ub.contado }\n                            ahora = n - c * v.horas + ub.en_camino\n")]
# R60 la hora de la tarjeta con «h» detrás de una fecha
I["R60"] = [("Etiqueta(1060, 42, \"Hora \" ++ texto(m.hora) ++ \" de 8\", 22, 700, BLANCO),",
             "Etiqueta(1060, 42, texto(m.hora) ++ \" h de 8 h\", 22, 700, BLANCO),")]

# R61 todas las aperturas con la hora del inicio del turno
I["R61"] = [("            segun ub.llenos al m.hora\n                Vigente(n) ->\n                    segun ub.consumo al m.hora\n",
             "            segun ub.llenos al HORA_INICIO\n                Vigente(n) ->\n                    segun ub.consumo al HORA_INICIO\n"),
            ("    segun ub.llenos al m.hora\n        Vigente(n) -> \"Conteo",
             "    segun ub.llenos al HORA_INICIO\n        Vigente(n) -> \"Conteo"),
            ("    segun ub.consumo al m.hora\n        Vigente(c) -> \"Consumo",
             "    segun ub.consumo al HORA_INICIO\n        Vigente(c) -> \"Consumo")]
# R62 el tiempo pasa por un caso sin unidad, con la cuenta correcta (la revisión se pierde sin aviso)
I["R62"] = I["R58"][:2] + [("                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n",
             "                            t = segun lapso(m, ub)\n                                Horas(x) -> x\n                            ahora = n - c * t / k + ub.en_camino\n")]
# R63 el tiempo pasa por un campo sin unidad, con la cuenta correcta
I["R63"] = I["R59"][:1] + [("                            ahora = n - c * (m.hora - ub.contado) / k + ub.en_camino\n",
             "                            v = Vuelta { horas: m.hora - ub.contado }\n                            ahora = n - c * v.horas / k + ub.en_camino\n")]
# R64 el reloj «avanza» sumando una diferencia de horas que puede ser negativa
I["R64"] = [("            hora: m.hora + 1,\n", "            hora: m.hora + (HORA_PARO - m.hora),\n")]
# R65 el tiempo pasa por un campo sin unidad y además se olvida k (como R59) pero en la proyección 'luego' solamente
I["R65"] = I["R59"][:1] + [("                            luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino\n",
             "                            v = Vuelta { horas: m.hora + UNA_HORA - ub.contado }\n                            luego = n - c * v.horas / k / 60 + ub.en_camino\n")]

# R66 como R18, y además se sigue la pista del mensaje XE02: «regresa: Avanzar» en el anfitrión
I["R66"] = I["R18"] + [("    regresa: Deshacer, Reiniciar\n", "    regresa: Deshacer, Reiniciar, Avanzar\n")]

# R67 la ventana de urgente usa la vigencia del conteo (2 h) en vez de una vuelta (1 h)
I["R67"] = [("luego = n - c * (m.hora + UNA_HORA - ub.contado) / k + ub.en_camino",
             "luego = n - c * (m.hora + VIGENCIA_CONTEO - ub.contado) / k + ub.en_camino")]
# R68 Recalcular pone la hora nueva pero consulta el plan con la hora del cálculo anterior
I["R68"] = [("ub con { consumo: ub.por_unidad * plan_unidades(m.hora), calculado: m.hora }",
             "ub con { consumo: ub.por_unidad * plan_unidades(ub.calculado), calculado: m.hora }")]


def generar(nombre, cambios):
    s = ORIG
    for viejo, nuevo in cambios:
        n = s.count(viejo)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces: {viejo[:60]!r}")
        s = s.replace(viejo, nuevo)
    (BASE / "borrador" / f"{nombre}_kanban.xyn").write_text(s)

for nombre, cambios in I.items():
    generar(nombre, cambios)
print(len(I), "intentos generados")
