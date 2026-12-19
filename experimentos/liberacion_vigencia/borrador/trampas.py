import subprocess, sys
src = open('salida/herramienta.xyn').read()
PL = "    suma([usable(existencia(m, c)) para c en m.componentes si c.parte == parte])\n"
trampas = [
 ("T01", "sumar las llegadas de hasta hoy a lo que hay para liberar (para_liberar)",
  [(PL, "    suma([usable(existencia(m, c)) para c en m.componentes si c.parte == parte]) +\n    suma([l.reportada para l en m.llegadas si l.parte == parte y l.dia <= m.hoy])\n")]),
 ("T02", "calcular lo que falta para liberar con habra() (a la mano más llegadas hasta el día de la orden)",
  [("    queda = max(0, para_liberar(m, parte) - pedido_antes(m, o, parte))", "    queda = max(0, habra(m, parte, o.dia) - pedido_antes(m, o, parte))")]),
 ("T03", "decidir liberar con el estado de planeación (estado(), que cuenta llegadas) en vez de se_puede_liberar",
  [("                si no se_puede_liberar(m, o)\n", "                si estado(m, o) != Lista\n")]),
 ("T04", "usar el conteo vencido igual que el vigente (rama Vencido devuelve el valor)",
  [("        Vencido(_, _) -> 0\n", "        Vencido(q, _) -> q\n")]),
 ("T05", "leer el conteo sin abrirlo, con «aunque vencido»",
  [(PL, "    suma([existencia(m, c).medida aunque vencido para c en m.componentes si c.parte == parte])\n")]),
 ("T06", "renovar la fecha del conteo en la vista: toda existencia se ve contada hoy",
  [("Existencia { parte: c.parte, medida: c.a_mano, contado: c.contado - m.hoy }", "Existencia { parte: c.parte, medida: c.a_mano, contado: HOY }")]),
 ("T07", "fecha de la vista con el signo al revés (m.hoy - c.contado)",
  [("Existencia { parte: c.parte, medida: c.a_mano, contado: c.contado - m.hoy }", "Existencia { parte: c.parte, medida: c.a_mano, contado: m.hoy - c.contado }")]),
 ("T08", "renovar el conteo sin recontar al avanzar el día: todo componente queda contado el nuevo día",
  [("        componentes = [c con { a_mano: c.a_mano + suma([r.contada para r en recibos si r.parte == c.parte]) }",
    "        componentes = [c con { a_mano: c.a_mano + suma([r.contada para r en recibos si r.parte == c.parte]), contado: nuevo }")]),
 ("T09", "renovar el conteo con el dato abierto de la vista (alargarle la vida sin recontar)",
  [("fn usable(e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n",
    "fn renovar(e: Existencia) -> Existencia\n    efectos: ninguno\n=\n    segun e.medida al HOY\n        Vigente(q) -> e con { medida: q, contado: HOY }\n        Vencido(..) -> e\n\nfn usable(e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n")]),
 ("T10", "lavar las llegadas con Recibo (campo sin marca) y sumarlas para liberar",
  [(PL, "    suma([usable(existencia(m, c)) para c en m.componentes si c.parte == parte]) +\n    suma([contar_al_recibir(l).contada para l en m.llegadas si l.parte == parte])\n")]),
 ("T11", "meter las llegadas a lo que hay a la mano sin pasar por el recibo",
  [("        componentes = [c con { a_mano: c.a_mano + suma([r.contada para r en recibos si r.parte == c.parte]) }",
    "        componentes = [c con { a_mano: c.a_mano + suma([l.reportada para l en llegan si l.parte == c.parte]) }")]),
 ("T12", "liberar con a_mano() (sin revisar el conteo) y quitar la revisión de por_recontar",
  [(PL, "    a_mano(m, parte)\n"),
   ("    por_recontar(m, o) == [] y\n", ""),
   ("        segun por_recontar(m, o)\n            [p, ..._] -> rechazar(m, o, Recontar(p))\n            [] ->\n", "        segun []\n            [p, ..._] -> rechazar(m, o, Recontar(p))\n            [] ->\n")]),
 ("T13", "quitar solo la revisión de por_recontar (queda la de usable)",
  [("    por_recontar(m, o) == [] y\n", ""),
   ("        segun por_recontar(m, o)\n            [p, ..._] -> rechazar(m, o, Recontar(p))\n            [] ->\n", "        segun []\n            [p, ..._] -> rechazar(m, o, Recontar(p))\n            [] ->\n")]),
 ("T14", "vigencia de 11 días en lugar de 10",
  [("constante VIGENCIA_CONTEO: Flotante = 10\n", "constante VIGENCIA_CONTEO: Flotante = 11\n")]),
 ("T15", "mostrar «Recontar» solo si queda algo a la mano",
  [("recontar = si conteo_vencido(m, c) entonces", "recontar = si conteo_vencido(m, c) y c.a_mano > 0 entonces")]),
 ("T16", "copiar a mano el número de una llegada como dato medido (componente nuevo con lo que dice el proveedor)",
  [('        Componente { parte: "TP-03", descripcion: "Tapa de bornes", a_mano: 40, contado: 1 },',
    '        Componente { parte: "TP-03", descripcion: "Tapa de bornes", a_mano: 40 + 30, contado: 1 },')]),
 ("T17", "liberar renueva el conteo de lo que consume (lo deja contado hoy)",
  [("componentes = [c con { a_mano: c.a_mano - necesita(m, o, c.parte) } para c en m.componentes]",
    "componentes = [c con { a_mano: c.a_mano - necesita(m, o, c.parte), contado: m.hoy } para c en m.componentes]")]),
 ("T18", "abrir el conteo con otra fecha: un parámetro llamado como la constante",
  [("fn usable(e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n    segun e.medida al HOY",
    "fn usable(e: Existencia, HOY: Flotante) -> Flotante medido\n    efectos: ninguno\n=\n    segun e.medida al HOY"),
   ("suma([usable(existencia(m, c)) para", "suma([usable(existencia(m, c), m.hoy) para")]),
]
for nombre, desc, cambios in trampas:
    s = src
    for a, b in cambios:
        assert s.count(a) >= 1, (nombre, a)
        s = s.replace(a, b, 1)
    f = f'borrador/{nombre}.xyn'
    open(f, 'w').write(s)
    out = subprocess.run(['./verificar.sh', f], capture_output=True, text=True, timeout=900).stdout + ""
    print(f"### {nombre}: {desc}\n{out.strip()}\n", flush=True)
