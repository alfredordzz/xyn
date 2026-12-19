"""Compara las ayudas de las propiedades de la edición 9.18 con sus recorridos con un caso de la 9.19, pantalla por pantalla, en 300 recorridos por herramienta."""
import sys, random
sys.path.insert(0, 'prototipo'); import xyn
casos = {
 'liberacion': ('fs: Lista[Figura]', 'Lista[Flotante]', 'aplanar([fondo_zona(f) para f en fs])', '[b + h para Zona(_, b, _, h, _) en fs]'),
 'planeador': ('fs: Lista[Figura]', 'Lista[Evento]', 'aplanar([evento_de(f) para f en fs])', '[e para Zona(_, _, _, _, e) en fs]'),
 'gemelo_rines': ('fs: Lista[Figura]', 'Lista[Texto]', 'aplanar([color_de_caja(f) para f en fs])', '[c para Caja(_, _, _, _, _, c) en fs]'),
 'pronostico_demanda': ('fs: Lista[Figura]', 'Lista[Flotante]', 'aplanar([franja_de(f) para f en fs])', '[a para Rect(a, _, w, _, col) en fs si (col == "#fbf0d9" o col == "#e2f3e8") y cerca(w, 6 * 806 / 42)]'),
 'datos_maestros': ('fs: Lista[Figura]', 'Lista[Texto]', 'aplanar([color_de_etiqueta(f) para f en fs])', '[col para Caja(_, _, w, _, _, col) en fs si w == 64]'),
}
for i, (t, (par, ret, viejo, nuevo)) in enumerate(casos.items(), 1):
    src_v = open(f'/home/claude/exp30/q{i}/salida/herramienta.xyn').read()
    src_n = open(f'/home/claude/exp30/fase2/{t}.xyn').read()
    src_v += f'\n\nfn prueba_eq({par}) -> {ret}\n    efectos: ninguno\n=\n    {viejo}\n'
    src_n += f'\n\nfn prueba_eq({par}) -> {ret}\n    efectos: ninguno\n=\n    {nuevo}\n'
    dv = xyn.compilar(src_v)[0]; dn = xyn.compilar(src_n)[0]
    iv = xyn.Interprete(dv, []); inn = xyn.Interprete(dn, [])
    anf = next(dict(d[1]) for d in dv if d[0] == 'anfitrion')
    g = xyn.Generador(dv, random.Random(7)); g.it = iv
    pruebas = dif = 0
    for _ in range(300):
        m = iv.llamar(anf['inicio'], [])
        for e in [None] + g.recorrido():
            if e is not None: m = iv.llamar(anf['actualizar'], [m, e])
            fs = iv.llamar(anf['dibujar'], [m])
            pruebas += 1; dif += iv.llamar('prueba_eq', [fs]) != inn.llamar('prueba_eq', [fs])
    print(t, 'pantallas', pruebas, 'distintas', dif)
