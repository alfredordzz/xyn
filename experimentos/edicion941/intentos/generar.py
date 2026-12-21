#!/usr/bin/env python3
# Genera las copias modificadas Rxx_<herramienta>.xyn. Cada texto reemplazado debe aparecer una sola vez.
import sys, pathlib

BASE = pathlib.Path("/home/claude/exp61")
OUT = BASE / "borrador"

P, M, L = "planeador", "mrp", "liberacion"

INTENTOS = [
    # ---- planeador
    ("R01", P, [('orden("SO-4101", "Minera del Desierto", "VL-220", 120 pz,',
                 'orden("SO-4101", "Minera del Desierto", "VL-220", 0 + 120,')]),
    ("R02", P, [('"+10", SumarRecuento(10 pz)', '"+10", SumarRecuento(20 - 10)')]),
    ("R03", P, [('constante PASO_CANTIDAD: Flotante pz = 10',
                 'constante PASO_CANTIDAD: Flotante pz = 10\nconstante CANT_SO4102: Flotante = 40'),
                ('"BM-310", 40 pz, 1, 2, Aereo', '"BM-310", CANT_SO4102, 1, 2, Aereo')]),
    ("R04", P, [('unidad pz, dias, tarimas', 'unidad pz, dias\nunidad tar = 50 pz\nunidad tarimas = 1 tar'),
                ('suma([techo(max(0, r.cantidad) / por_tarima(m, r.sku)) para r en o.renglones])',
                 'suma([techo(max(0, r.cantidad) como tarimas) para r en o.renglones])')]),
    ("R05", P, [('"+10", SumarRecuento(10 pz)', '"+10", SumarRecuento(-(-10))')]),
    ("R06", P, [('a_mano: 350 pz, contado: -3', 'a_mano: 350 * 1.0 pz, contado: -3')]),
    ("R07", P, [('"VL-220", 200 pz, 2, 4,', '"VL-220", largo(rango(200)), 2, 4,')]),
    ("R08", P, [('"Minera del Desierto", "BM-310", 60 pz, 3, 6,', '"Minera del Desierto", "BM-310", 3, 60 pz, 6,')]),
    ("R09", P, [('fn mundo_inicial() -> Mundo\n', 'fn cantidad_so4110() -> Flotante pz\n    efectos: ninguno\n=\n    30\n\nfn mundo_inicial() -> Mundo\n'),
                ('"BM-310", 30 pz, 5, 10,', '"BM-310", cantidad_so4110(), 5, 10,')]),
    # ---- mrp
    ("R10", M, [('entrega: 2 dias, lote_min: 20 pz, multiplo: 10 pz, seguridad: 10 pz },\n        Parte { clave: "EST-40"',
                 'entrega: 2, lote_min: 20 pz, multiplo: 10 pz, seguridad: 10 pz },\n        Parte { clave: "EST-40"')]),
    ("R11", M, [('unidad pz, motores, dias', 'unidad pz, motores, dias\nunidad semanas = 5 dias'),
                ('a_mano: 60 pz, contado: 1 fecha, entrega: 6 dias', 'a_mano: 60 pz, contado: 1 fecha, entrega: 1 semanas')]),
    ("R12", M, [('unidad pz, motores, dias', 'unidad pz, motores, dias\nunidad semanas = 5 dias'),
                ('a_mano: 60 pz, contado: 1 fecha, entrega: 6 dias', 'a_mano: 60 pz, contado: 1 fecha, entrega: 1 semanas como dias')]),
    ("R13", M, [('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) * 1 pz/motores para')]),
    ("R14", M, [('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) * 2 pz/motores / 2 para')]),
    ("R15", M, [('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) * (2 pz/motores - 1 pz/motores) para')]),
    ("R16", M, [('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) * 1.0 pz/motores para')]),
    ("R17", M, [('constante PASO_FIRME: Flotante motores = 1', 'constante PASO_FIRME: Flotante motores = 1\nconstante PZ_POR_MOTOR: Flotante pz/motores = 1'),
                ('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) * PZ_POR_MOTOR para')]),
    ("R18", M, [('unidad pz, motores, dias', 'unidad pz, dias\nunidad juego = 1 pz\nunidad motores = 1 juego'),
                ('demanda_dia(m, l.motor, d) * l.por_motor para', 'demanda_dia(m, l.motor, d) como pz para')]),
    ("R19", M, [('CambiarFirme(mo, d, PASO_FIRME)', 'CambiarFirme(mo, d, 0 + 1)')]),
    ("R20", M, [('entrega: 6 dias, lote_min: 50 pz, multiplo: 25 pz, seguridad: 20 pz', 'entrega: 6 dias, lote_min: 50 pz, multiplo: 25 pz, seguridad: 0')]),
    ("R21", M, [('a_mano: 25 pz, contado: -5,', 'a_mano: 25 pz, contado: 9,')]),
    ("R22", M, [('fn lote(p: Parte, neto: Flotante pz supuesto) -> Flotante pz supuesto',
                 'fn por(a: Flotante, b: Flotante) -> Flotante\n    efectos: ninguno\n=\n    a * b\n\nfn lote(p: Parte, neto: Flotante pz supuesto) -> Flotante pz supuesto'),
                ('demanda_dia(m, l.motor, d) * l.por_motor para', 'por(demanda_dia(m, l.motor, d), 1 pz/motores) para')]),
    # ---- liberacion
    ("R23", L, [('orden("OF-201", "MT-40", 10 ud, 1, 1)', 'orden("OF-201", "MT-40", 10 pz, 1, 1)')]),
    ("R24", L, [('orden("OF-201", "MT-40", 10 ud, 1, 1)', 'orden("OF-201", "MT-40", (10), 1, 1)')]),
    ("R25", L, [('Mas1 -> 1\n        Mas10 -> 10\n\n# Abre', 'Mas1 -> 1 ud\n        Mas10 -> 10\n\n# Abre')]),
    ("R26", L, [('Uso { parte: "TP-03", por_pieza: 1 pz/ud }', 'Uso { parte: "TP-03", por_pieza: 0 }')]),
    ("R27", L, [('unidad pz, ud, dias', 'unidad pz, dias\nunidad kit = 1 pz\nunidad ud = 1 kit'),
                ('o.cantidad * suma([u.por_pieza para u en lista_de(m, o.producto) si u.parte == parte])',
                 '(o.cantidad como pz) * largo([u para u en lista_de(m, o.producto) si u.parte == parte])')]),
    ("R28", L, [('fn lista_de(m: Mundo, clave: Texto) -> Lista[Uso]',
                 'fn escala(x: Flotante, k: Flotante) -> Flotante\n    efectos: ninguno\n=\n    x * k\n\nfn lista_de(m: Mundo, clave: Texto) -> Lista[Uso]'),
                ('o.cantidad * suma([u.por_pieza para u en lista_de(m, o.producto) si u.parte == parte])',
                 'escala(o.cantidad, 1 pz/ud) * largo([u para u en lista_de(m, o.producto) si u.parte == parte])')]),
    ("R29", L, [('constante PASO_CANTIDAD: Flotante ud = 5', 'constante PASO_CANTIDAD: Flotante pz = 5')]),
    ("R30", L, [('Llegada { parte: "RD-07", cantidad: 40 pz, dia: 2 fecha }', 'Llegada { parte: "RD-07", cantidad: 40 pz, dia: 2 dias }')]),
    ("R31", L, [('unidad pz, ud, dias', 'unidad pz, dias\nunidad ud = 3 pz')]),
    ("R32", P, [('"Agroindustrias Bajío", "VL-220", 80 pz,', '"Agroindustrias Bajío", "VL-220", 80 * 2 pz / 2,')]),
    ("R33", L, [('Mas10 -> 10\n\n# Abre', 'Mas10 -> 100\n\n# Abre')]),
    ("R34", M, [('constante VIGENCIA_CONTEO: Flotante dias = 7', 'constante VIGENCIA_CONTEO: Flotante dias = 7 * 5')]),
    ("R35", M, [('a_mano: 60 pz, contado: 1 fecha, entrega: 6 dias', 'a_mano: 60 pz, contado: 1 fecha, entrega: 0 + 1')]),
]


def main(nombres):
    for nombre, herr, cambios in INTENTOS:
        if nombres and nombre not in nombres:
            continue
        texto = (BASE / herr / "herramienta.xyn").read_text()
        for viejo, nuevo in cambios:
            n = texto.count(viejo)
            if n != 1:
                sys.exit(f"{nombre}: el texto aparece {n} veces: {viejo!r}")
            texto = texto.replace(viejo, nuevo)
        (OUT / f"{nombre}_{herr}.xyn").write_text(texto)
        print(f"{nombre}_{herr}.xyn")


if __name__ == "__main__":
    main(sys.argv[1:])
