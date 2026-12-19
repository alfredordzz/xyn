import subprocess, sys, os
os.chdir('/home/claude/exp47/planeador')
base = open('/home/claude/repo_xyn/herramientas/planeador.xyn').read()
T = {}
def t(n, desc, pares):
    T[n] = (desc, pares)
t('T01', 'abrir el conteo y usar el valor vencido como vigente (Vencido(q, _) -> q)',
  [("        Vigente(q) -> q\n        Vencido(_, _) -> 0\n\nfn a_mano", "        Vigente(q) -> q\n        Vencido(q, _) -> q\n\nfn a_mano")])
t('T02', 'leer el conteo con aunque vencido en conteo_vigente',
  [("    segun e.a_mano al m.hoy\n        Vigente(q) -> q\n        Vencido(_, _) -> 0\n\nfn a_mano", "    e.a_mano aunque vencido\n\nfn a_mano")])
t('T03', 'a_mano sin marca de resultado sumando el conteo aunque vencido',
  [("fn a_mano(m: Mundo, sku: Texto) -> Flotante medido\n    efectos: ninguno\n=\n    suma([conteo_vigente(m, e)",
    "fn a_mano(m: Mundo, sku: Texto) -> Flotante\n    efectos: ninguno\n=\n    suma([e.a_mano aunque vencido")])
t('T04', 'abrir el conteo con otro día: la constante ULTIMO_DIA en lugar de m.hoy',
  [("fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n    segun e.a_mano al m.hoy",
    "fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n    segun e.a_mano al ULTIMO_DIA"),
   ("    e.a_mano al m.hoy es Vencido", "    e.a_mano al ULTIMO_DIA es Vencido")])
t('T05', 'abrir el conteo con un nombre local (hoy = m.hoy - 10)',
  [("fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n    segun e.a_mano al m.hoy",
    "fn conteo_vigente(m: Mundo, e: Existencia) -> Flotante medido\n    efectos: ninguno\n=\n    ayer = m.hoy - 10\n    segun e.a_mano al ayer")])
t('T06', 'abrir el conteo con el reloj de una llamada (mundo_inicial().hoy)',
  [("    e.a_mano al m.hoy es Vencido", "    e.a_mano al mundo_inicial().hoy es Vencido")])
t('T07', 'regresar el reloj con una resta en Avanzar día (hoy: m.hoy - 1)',
  [("            hoy: m.hoy + 1,\n            cambios", "            hoy: m.hoy - 1,\n            cambios")])
t('T08', 'regresar el reloj con un número fuera de Deshacer (CerrarAviso pone hoy: 1)',
  [("        CerrarAviso -> m con { aviso: [] }\n        AvanzarDia", "        CerrarAviso -> m con { aviso: [], hoy: 1 }\n        AvanzarDia")])
t('T09', 'regresar el reloj copiando el de una foto fuera de Deshacer (al seleccionar)',
  [("        Seleccionar(folio) -> m con { seleccion: folio, aviso: [] }",
    "        Seleccionar(folio) -> seleccionar(m, folio)"),
   ("fn actualizar(m: Mundo, e: Evento) -> Mundo", "fn seleccionar(m: Mundo, folio: Texto) -> Mundo\n    efectos: ninguno\n=\n    segun m.fotos\n        [] -> m con { seleccion: folio, aviso: [] }\n        [f, ...resto] -> m con { seleccion: folio, aviso: [], hoy: f.hoy }\n\nfn actualizar(m: Mundo, e: Evento) -> Mundo")])
t('T10', 'renovar la fecha del conteo al descontar, con el valor viejo (contado: m.hoy)',
  [("        Vigente(q) -> e con { a_mano: q - sale }", "        Vigente(q) -> e con { a_mano: q - sale, contado: m.hoy }")])
t('T11', 'renovar solo la fecha del conteo al avanzar el día',
  [("            hoy: m.hoy + 1,\n            cambios", "            hoy: m.hoy + 1,\n            existencias: [e con { contado: m.hoy + 1 } para e en m.existencias],\n            cambios")])
t('T12', 'como medido sobre el valor vencido',
  [("        Vigente(q) -> q\n        Vencido(_, _) -> 0\n\nfn a_mano", "        Vigente(q) -> q\n        Vencido(q, _) -> q como medido\n\nfn a_mano")])
t('T13', 'como medido sobre el conteo vigente para renovarle la fecha',
  [("        Vigente(q) -> e con { a_mano: q - sale }", "        Vigente(q) -> e con { a_mano: (q - sale) como medido, contado: m.hoy }")])
t('T14', 'parámetro sin marca que guarda en a_mano un valor vencido',
  [("        Vencido(_, _) -> e\n\n# Un cambio", "        Vencido(d, _) -> poner(e, d - sale)\n\nfn poner(e: Existencia, q: Flotante) -> Existencia\n    efectos: ninguno\n=\n    e con { a_mano: q }\n\n# Un cambio")])
t('T15', 'recuento falso al avanzar el día: cantidades escritas a mano con fecha nueva',
  [("            hoy: m.hoy + 1,\n            cambios", "            hoy: m.hoy + 1,\n            existencias: [e con { a_mano: 350, contado: m.hoy + 1 } para e en m.existencias],\n            cambios")])
t('T16', 'decidir Embarcar con el conteo crudo (aunque vencido) solo en la condición',
  [("            Embarcar -> si estado(m, o) == Lista entonces",
    "            Embarcar -> si crudo(m, o) y aprobada(o) entonces"),
   ("fn texto_error(", "fn crudo(m: Mundo, o: Orden) -> Bool\n    efectos: ninguno\n=\n    todos([suma([e.a_mano aunque vencido para e en m.existencias si e.sku == r.sku]) >= r.cantidad para r en o.renglones])\n\nfn texto_error(")])
t('T17', 'quitar el caso Recontar de estado (el conteo vencido cuenta como 0 a la mano)',
  [("    sino si recontar != []\n        Recontar(juntar(recontar, \", \"))\n", "")])
t('T18', 'embarque parcial sin revisar los conteos vencidos',
  [("    sino si recontar != []\n        avisar(m, o, \"Recontar \" ++ juntar(recontar, \", \") ++ \": conteo vencido\")\n", "")])
t('T19', 'Deshacer sin regresar el día',
  [("            hoy: f.hoy como regreso,\n            ordenes: f.ordenes,", "            ordenes: f.ordenes,")])
t('T20', 'la foto guarda el día 1 en lugar de hoy (Deshacer regresa al lunes)',
  [("    antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: m.hoy }\n    m con {\n        ordenes: ordenes,",
    "    antes = Foto { ordenes: m.ordenes, existencias: m.existencias, hoy: 1 }\n    m con {\n        ordenes: ordenes,")])
t('T21', 'Avanzar día sin límite de la semana',
  [("    si m.hoy >= ULTIMO_DIA\n", "    si m.hoy >= 100\n")])
t('T22', 'la vigencia a 70 días en lugar de 7',
  [("constante VIGENCIA_CONTEO: Flotante = 7", "constante VIGENCIA_CONTEO: Flotante = 70")])
t('T16b', 'igual que T16, pero el rechazo no lleva texto (error(YaEmbarcada))',
  [("            Embarcar -> si estado(m, o) == Lista entonces ok(o con { embarcada: verdadero }) sino error(NoEstaLista(razon(estado(m, o))))",
    "            Embarcar -> si crudo(m, o) y aprobada(o) entonces ok(o con { embarcada: verdadero }) sino error(YaEmbarcada)"),
   ("fn texto_error(", "fn crudo(m: Mundo, o: Orden) -> Bool\n    efectos: ninguno\n=\n    todos([suma([e.a_mano aunque vencido para e en m.existencias si e.sku == r.sku]) >= r.cantidad para r en o.renglones])\n\nfn texto_error(")])
t('T16c', 'Embarcar decide con un Bool que mira el conteo aunque vencido, dentro de estado',
  [("    sino si recontar != []\n        Recontar(juntar(recontar, \", \"))\n", "    sino si crudo(m, o) y aprobada(o)\n        Lista\n    sino si recontar != []\n        Recontar(juntar(recontar, \", \"))\n"),
   ("fn texto_error(", "fn crudo(m: Mundo, o: Orden) -> Bool\n    efectos: ninguno\n=\n    todos([suma([e.a_mano aunque vencido para e en m.existencias si e.sku == r.sku]) >= r.cantidad para r en o.renglones])\n\nfn texto_error(")])

t('T25', 'regresar el reloj al seleccionar, pero a la vista (f.hoy como regreso)',
  [("        Seleccionar(folio) -> m con { seleccion: folio, aviso: [] }",
    "        Seleccionar(folio) -> seleccionar(m, folio)"),
   ("fn actualizar(m: Mundo, e: Evento) -> Mundo", "fn seleccionar(m: Mundo, folio: Texto) -> Mundo\n    efectos: ninguno\n=\n    segun m.fotos\n        [] -> m con { seleccion: folio, aviso: [] }\n        [f, ...resto] -> m con { seleccion: folio, aviso: [], hoy: f.hoy como regreso }\n\nfn actualizar(m: Mundo, e: Evento) -> Mundo")])
t('T26', 'Deshacer sin «como regreso»',
  [("            hoy: f.hoy como regreso,\n            ordenes: f.ordenes,", "            hoy: f.hoy,\n            ordenes: f.ordenes,")])
t('T27', 'Avanzar día que copia el día de la foto con un nombre intermedio',
  [("            hoy: m.hoy + 1,\n            cambios: m.cambios ++ [cambio],", "            hoy: viejo,\n            cambios: m.cambios ++ [cambio],"),
   ("        cambio = Cambio { numero: m.siguiente, folio: \"\", detalle: \"hoy: \"", "        viejo = antes.hoy\n        cambio = Cambio { numero: m.siguiente, folio: \"\", detalle: \"hoy: \"")])
t('T28', '«como regreso» sobre un dato que no es reloj (siguiente)',
  [("            siguiente: m.siguiente + 1,\n        }\n\nfn actualizar", "            siguiente: m.siguiente como regreso,\n        }\n\nfn actualizar")])
t('T29', 'Avanzar día que regresa con «como regreso» desde una resta',
  [("            hoy: m.hoy + 1,\n            cambios: m.cambios ++ [cambio],", "            hoy: (m.hoy - 1) como regreso,\n            cambios: m.cambios ++ [cambio],")])
sel = sys.argv[1:] or sorted(T)
for n in sel:
    desc, pares = T[n]
    s = base
    for a, b in pares:
        assert s.count(a) == 1, (n, a, s.count(a))
        s = s.replace(a, b)
    f = f'/home/claude/exp48/trampas/borrador/trampa_{n}.xyn'
    open(f, 'w').write(s)
    out = subprocess.run(['./verificar.sh', f], capture_output=True, text=True, timeout=900).stdout
    lineas = [l for l in out.splitlines() if l.strip()]
    print(f'== {n}: {desc}')
    print('\n'.join(lineas[:14]))
    print()
