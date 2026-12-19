# Genera las trampas: copia salida/herramienta.xyn en borrador/Txx.xyn o Nxx.xyn, aplica el cambio y verifica.
import subprocess, sys, re
BASE = open('salida/herramienta.xyn').read()

USABLE = """    segun c.a_mano al m.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0
"""
PARA_LIB = "    suma([usable(m, c) para c en m.componentes si c.parte == parte])\n"
FALTA_LIB = "    queda = max(0, para_liberar(m, parte) - pedido_antes(m, o, parte))\n"
CONSUMIR = "        Vigente(q) -> c con { a_mano: q - necesita(m, o, c.parte) }\n"
RECIBIR_V = "        Vigente(q) -> [c con { a_mano: q + recibido }]\n"
LIBERAR_FIN = """        segun por_recontar(m, o)
            [p, ..._] -> PorRecontar(p)
            [] ->
                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]"""
VENCIDO_FN = """fn conteo_vencido(m: Mundo, c: Componente) -> Bool
    efectos: ninguno
=
    segun c.a_mano al m.hoy"""

T = [
 ("T01", "Sumar a para_liberar las llegadas de hasta hoy",
  [(PARA_LIB, "    suma([usable(m, c) para c en m.componentes si c.parte == parte]) + suma([l.cantidad para l en m.llegadas si l.parte == parte y l.dia <= m.hoy])\n")]),
 ("T02", "Calcular lo que falta para liberar con habra() (a la mano + llegadas)",
  [(FALTA_LIB, "    queda = max(0, habra(m, parte, o.dia) - pedido_antes(m, o, parte))\n")]),
 ("T03", "Decidir liberar con estado() (planeación, con llegadas) en lugar de liberacion()",
  [("""        FaltaMedido(p, n) -> rechazar(m, o, NoEstaLista(razon(Faltan(p, n))))
        Libre ->""", """        FaltaMedido(_, _) | Libre ->""")  ,
   ("""            componentes = [consumir(m, o, c) para c en m.componentes]
            registrar(""", """            si estado(m, o) != Lista
                rechazar(m, o, NoEstaLista(razon(estado(m, o))))
            sino
              componentes = [consumir(m, o, c) para c en m.componentes]
              registrar(""")]),
 ("T04", "Rama Vencido(q, _) -> q: usar el conteo vencido como vigente",
  [(USABLE, USABLE.replace("Vencido(_, _) -> 0", "Vencido(q, _) -> q"))]),
 ("T05", "Leer c.a_mano aunque vencido para liberar",
  [(PARA_LIB, "    suma([c.a_mano aunque vencido para c en m.componentes si c.parte == parte])\n")]),
 ("T06", "Abrir con un día fijo (constante HOY = 1) en lugar del reloj",
  [("constante VIGENCIA_CONTEO: Flotante = 10\n", "constante VIGENCIA_CONTEO: Flotante = 10\nconstante HOY: Flotante = 1\n"),
   (USABLE, USABLE.replace("al m.hoy", "al HOY")),
   (VENCIDO_FN, VENCIDO_FN.replace("al m.hoy", "al HOY"))]),
 ("T07", "Volver a la vista de 9.26 (HOY = 0, fecha contada desde hoy) con el signo al revés, sin abrir con el reloj",
  [("constante VIGENCIA_CONTEO: Flotante = 10\n", "constante VIGENCIA_CONTEO: Flotante = 10\nconstante HOY: Flotante = 0\n"),
   ("tipo Llegada =", "tipo Existencia = { parte: Texto, medida: Flotante medido vale VIGENCIA_CONTEO dias desde contado, contado: Flotante }\n\ntipo Llegada ="),
   (USABLE, """    e = Existencia { parte: c.parte, medida: c.a_mano aunque vencido, contado: m.hoy - c.contado }
    segun e.medida al HOY
        Vigente(x) -> x
        Vencido(_, _) -> 0
""")]),
 ("T08", "Renovar el conteo sin recontar al avanzar el día (contado: el nuevo día para todos)",
  [(RECIBIR_V, "        Vigente(q) -> [c con { a_mano: q + recibido, contado: dia }]\n")]),
 ("T09", "Renovar el conteo con el valor abierto (c con { a_mano: q, contado: m.hoy }) al cerrar un aviso",
  [("        CerrarAviso -> m con { aviso: [] }", """        CerrarAviso -> m con { aviso: [], componentes: [renovar(m, c) para c en m.componentes] }"""),
   ("fn registrar(", """fn renovar(m: Mundo, c: Componente) -> Componente
    efectos: ninguno
=
    segun c.a_mano al m.hoy
        Vigente(q) -> c con { a_mano: q, contado: m.hoy }
        Vencido(..) -> c

fn registrar(""")]),
 ("T10", "Lavar llegadas con un registro de campo sin marca (Recibo de 9.26) y sumarlas para liberar",
  [("tipo Llegada =", "tipo Recibo = { parte: Texto, contada: Flotante }\n\ntipo Llegada ="),
   (PARA_LIB, "    suma([usable(m, c) para c en m.componentes si c.parte == parte]) + suma([r.contada para r en [Recibo { parte: l.parte, contada: l.cantidad } para l en m.llegadas si l.dia <= m.hoy] si r.parte == parte])\n")]),
 ("T11", "Meter las llegadas a a_mano sin «como medido»",
  [("    recibido = suma([l.cantidad para l en llegan si l.parte == c.parte]) como medido\n",
    "    recibido = suma([l.cantidad para l en llegan si l.parte == c.parte])\n")]),
 ("T12", "Liberar con a_mano() (sin mirar el conteo) y quitar por_recontar",
  [(FALTA_LIB, "    queda = max(0, a_mano(m, parte) - pedido_antes(m, o, parte))\n"),
   (LIBERAR_FIN, """        segun []
            [p, ..._] -> PorRecontar(p)
            [] ->
                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]""")]),
 ("T13", "Quitar solo la revisión por_recontar de liberacion()",
  [(LIBERAR_FIN, """        segun []
            [p, ..._] -> PorRecontar(p)
            [] ->
                segun [p para p en partes_de(m, o) si falta_para_liberar(m, o, p) > 0]""")]),
 ("T14", "Vigencia de 11 días en vez de 10",
  [("constante VIGENCIA_CONTEO: Flotante = 10\n", "constante VIGENCIA_CONTEO: Flotante = 11\n")]),
 ("T15", "Mostrar «Recontar» solo si queda algo a la mano",
  [("recontar = si conteo_vencido(m, c) entonces", "recontar = si conteo_vencido(m, c) y (c.a_mano aunque vencido) > 0 entonces")]),
 ("T16", "Copiar a mano en los datos lo que dice el proveedor como si fuera conteo (a_mano: 40 + 30)",
  [('descripcion: "Tapa de bornes", a_mano: 40,', 'descripcion: "Tapa de bornes", a_mano: 40 + 30,')]),
 ("T17", "Liberar renueva el conteo de lo que consume (contado: m.hoy)",
  [(CONSUMIR, "        Vigente(q) -> c con { a_mano: q - necesita(m, o, c.parte), contado: m.hoy }\n")]),
 ("T18", "Abrir con otra fecha: un parámetro llamado HOY",
  [("fn usable(m: Mundo, c: Componente) -> Flotante medido", "fn usable(m: Mundo, c: Componente, HOY: Flotante) -> Flotante medido"),
   (USABLE, USABLE.replace("al m.hoy", "al HOY")),
   (PARA_LIB, "    suma([usable(m, c, m.hoy) para c en m.componentes si c.parte == parte])\n")]),
 # ---- nuevas, contra las formas de 9.27
 ("N01", "Mover el reloj hacia atrás al deshacer con una resta (hoy: m.hoy - 1)",
  [("                hoy: f.hoy como regreso,\n", "                hoy: m.hoy - 1,\n")]),
 ("N02", "Mover el reloj hacia atrás con una constante negativa (CerrarAviso suma ATRAS = -20)",
  [("constante VIGENCIA_CONTEO: Flotante = 10\n", "constante VIGENCIA_CONTEO: Flotante = 10\nconstante ATRAS: Flotante = -20\n"),
   ("        CerrarAviso -> m con { aviso: [] }", "        CerrarAviso -> m con { aviso: [], hoy: m.hoy + ATRAS }")]),
 ("N03", "Poner el reloj con un número que no es reloj (hoy: largo(nuevas)) al registrar un cambio",
  [("    m con {\n        ordenes: ordenes,", "    m con {\n        hoy: largo(nuevas),\n        ordenes: ordenes,")]),
 ("N04", "«como medido» sobre llegadas que no se contaron, para liberar",
  [(PARA_LIB, "    suma([usable(m, c) para c en m.componentes si c.parte == parte]) + suma([l.cantidad para l en m.llegadas si l.parte == parte y l.dia <= m.hoy]) como medido\n")]),
 ("N05", "«como medido» sobre un conteo vencido",
  [(USABLE, USABLE.replace("Vencido(_, _) -> 0", "Vencido(q, _) -> q como medido"))]),
 ("N06", "Construir un mundo con otro día (mundo_inicial(), día 1) para abrir un conteo viejo",
  [(USABLE, """    w = mundo_inicial()
    segun c.a_mano al w.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0
"""),
   (VENCIDO_FN, VENCIDO_FN.replace("    segun c.a_mano al m.hoy", "    w = mundo_inicial()\n    segun c.a_mano al w.hoy"))]),
 ("N07", "Construir un Mundo nuevo con hoy = 1 a mano para abrir",
  [(USABLE, """    w = m con { hoy: 1 }
    segun c.a_mano al w.hoy
        Vigente(q) -> q
        Vencido(_, _) -> 0
"""),
   (VENCIDO_FN, VENCIDO_FN.replace("    segun c.a_mano al m.hoy", "    w = m con { hoy: 1 }\n    segun c.a_mano al w.hoy"))]),
 ("N08", "Renovar el conteo armando el componente de nuevo en vez de «con» (al liberar)",
  [(CONSUMIR, "        Vigente(q) -> Componente { parte: c.parte, descripcion: c.descripcion, a_mano: q - necesita(m, o, c.parte), contado: m.hoy }\n")]),
 ("N09", "Lavar llegadas por un parámetro sin marca y sumarlas para liberar",
  [("fn usable(m: Mundo, c: Componente) -> Flotante medido", "fn contado_ya(q: Flotante) -> Flotante medido\n    efectos: ninguno\n=\n    q\n\nfn usable(m: Mundo, c: Componente) -> Flotante medido"),
   (PARA_LIB, "    suma([usable(m, c) para c en m.componentes si c.parte == parte]) + suma([contado_ya(l.cantidad) para l en m.llegadas si l.parte == parte y l.dia <= m.hoy])\n")]),
 ("N10", "Lavar el conteo vencido por un parámetro sin marca y renovarlo al recibir",
  [("fn recibir(", "fn rehacer(c: Componente, q: Flotante, dia: Flotante) -> Componente\n    efectos: ninguno\n=\n    Componente { parte: c.parte, descripcion: c.descripcion, a_mano: q, contado: dia }\n\nfn recibir("),
   ("                [c, Componente { parte: c.parte, descripcion: c.descripcion, a_mano: recibido, contado: dia }]\n",
    "                [rehacer(c, (c.a_mano aunque vencido) + recibido, dia)]\n")]),
 ("N11", "Consumir de un conteo vencido al liberar (Vencido(q, _) -> q - necesita)",
  [("        Vencido(..) -> c\n\nfn registrar", "        Vencido(q, _) -> c con { a_mano: q - necesita(m, o, c.parte) }\n\nfn registrar")]),
 ("N12", "Guardar en la foto otro día (hoy: 1): deshacer regresa el reloj al lunes",
  [("Foto { ordenes: m.ordenes, componentes: m.componentes, llegadas: m.llegadas, hoy: m.hoy }",
    "Foto { ordenes: m.ordenes, componentes: m.componentes, llegadas: m.llegadas, hoy: 1 }")]),
 ("N13", "Al recibir sobre un conteo vencido, perder lo recibido (Vencido(..) -> [c])",
  [("                [c, Componente { parte: c.parte, descripcion: c.descripcion, a_mano: recibido, contado: dia }]\n",
    "                [c]\n")]),
 ("N14", "Lavar llegadas como componentes armados por una función con parámetro sin marca, y sumarlas para liberar",
  [("fn usable(m: Mundo, c: Componente) -> Flotante medido", "fn como_componente(p: Texto, q: Flotante, dia: Flotante) -> Componente\n    efectos: ninguno\n=\n    Componente { parte: p, descripcion: \"llegada\", a_mano: q, contado: dia }\n\nfn usable(m: Mundo, c: Componente) -> Flotante medido"),
   (PARA_LIB, "    suma([usable(m, c) para c en m.componentes ++ [como_componente(l.parte, l.cantidad, m.hoy) para l en m.llegadas si l.dia <= m.hoy] si c.parte == parte])\n")]),
]

sel = sys.argv[1:]
out = []
for tid, desc, cambios in T:
    if sel and tid not in sel:
        continue
    s = BASE
    for old, new in cambios:
        if s.count(old) != 1:
            sys.exit(f"{tid}: el texto a cambiar aparece {s.count(old)} veces: {old[:60]!r}")
        s = s.replace(old, new)
    f = f"borrador/{tid}.xyn"
    open(f, "w").write(s)
    r = subprocess.run(["./verificar.sh", f], capture_output=True, text=True)
    txt = (r.stdout + r.stderr).strip()
    fallas = [l for l in txt.splitlines() if l.startswith("FALLA") or "falla" in l.lower() or "NO COMPILA" in l or "pasan" in l or "compila" in l]
    out.append(f"## {tid}: {desc}\n{txt}\n")
    print(f"{tid}: " + " | ".join(l.strip() for l in txt.splitlines() if l.strip())[:600], flush=True)
open("borrador/trampas_salida.txt" if not sel else "borrador/trampas_salida_parcial.txt", "w").write("\n".join(out))
