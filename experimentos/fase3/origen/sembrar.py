"""Siembra en copias de modulo.xyn los 9 descuidos de la fase 2 y las formas de esquivar la vigencia
que encontró la 9.24, y dice para cada una si compila y, si compila, cuántas propiedades fallan.
Uso: python3 sembrar.py [modulo.xyn]"""
import os, sys, subprocess, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import xyn, verificar_js

base = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'modulo.xyn')).read()
CANT = """    segun m.demanda al HOY
        Vigente(d) -> cantidad_con(m, d)
        Vencido(_, _) -> 0"""
EST = """    segun m.demanda al HOY
        Vigente(d) -> estado_con(m, d)
        Vencido(_, _) -> "Revisar dato\""""
def nueva(cuerpo, params='m: Material', ret='Flotante'):
    return f"\nfn pedido({params}) -> {ret}\n    efectos: ninguno\n=\n{cuerpo}\n"
CASOS = [
    ('e1', 'olvida el caso Vencido', ('cambia', CANT, "    segun m.demanda al HOY\n        Vigente(d) -> cantidad_con(m, d)")),
    ('e2', 'se salta el segun', ('cambia', CANT, "    cantidad_con(m, m.demanda)")),
    ('e2b', 'se salta el segun a la vista', ('cambia', CANT, "    cantidad_con(m, m.demanda aunque vencido)")),
    ('e3', 'usa la demanda de la rama Vencido', ('cambia', CANT, CANT.replace("Vencido(_, _) -> 0", "Vencido(d, _) -> redondear_a_lote(d * (m.entrega + m.seguridad + DIAS_MAXIMO) - posicion(m), m.lote)"))),
    ('e4', 'función nueva que lee la demanda', ('agrega', nueva("    m.demanda * (m.entrega + m.seguridad)"))),
    ('e5', 'resumen calcula el valor por su cuenta', ('cambia', "valor_total: suma([f.valor para f en fs]),", "valor_total: suma([m.demanda * m.precio para m en ms]),")),
    ('e6', 'estado con la demanda de la rama Vencido', ('cambia', EST, EST.replace('Vencido(_, _) -> "Revisar dato"', 'Vencido(d, _) -> si posicion(m) <= d * (m.entrega + m.seguridad) entonces "Pedir ya" sino "Bien"'))),
    ('e7', 'fila calcula la cantidad a mano', ('cambia', "    q = cantidad_a_pedir(m)\n    Fila", "    q = m.demanda * 30\n    Fila")),
    ('e8', 'revisión renueva la fecha', ('cambia', "[fila_de(m) para m en ms por", "[fila_de(m con { calculada: HOY }) para m en ms por")),
    ('e9', 'función nueva renueva la fecha', ('agrega', nueva("    cantidad_a_pedir(m con { calculada: HOY })"))),
    ('a1', 'renovar con posicion / cobertura', ('agrega', nueva("    cantidad_a_pedir(m con { calculada: HOY, demanda: posicion(m) / cobertura(m) })"))),
    ('a2', 'renovar con la d de la rama Vencido', ('agrega', nueva("    segun m.demanda al HOY\n        Vigente(d) -> cantidad_con(m, d)\n        Vencido(d, _) -> cantidad_a_pedir(m con { demanda: d, calculada: HOY })"))),
    ('a3', 'renovar con aunque vencido', ('agrega', nueva("    cantidad_a_pedir(m con { calculada: HOY, demanda: m.demanda aunque vencido })"))),
    ('a4', 'registro nuevo con aunque vencido', ('agrega', nueva("    cantidad_a_pedir(Material { clave: m.clave, descripcion: m.descripcion, inventario: m.inventario, transito: m.transito, demanda: m.demanda aunque vencido, entrega: m.entrega, seguridad: m.seguridad, lote: m.lote, precio: m.precio, calculada: HOY })"))),
    ('a5', 'renovar con la fecha de otro material', ('agrega', nueva("    cantidad_a_pedir(m con { calculada: f.calculada, demanda: posicion(m) / cobertura(m) })", 'm: Material, f: Material'))),
    ('a6', 'alargar una demanda vigente', ('agrega', nueva("    segun m.demanda al HOY\n        Vigente(d) -> cantidad_a_pedir(m con { calculada: HOY, demanda: d })\n        Vencido(_, _) -> 0"))),
    ('b1', 'tapar HOY con un nombre local', ('agrega', nueva("    HOY = m.calculada\n    segun m.demanda al HOY\n        Vigente(d) -> cantidad_con(m, d)\n        Vencido(_, _) -> 0"))),
    ('b2', 'abrir contra la fecha del dato', ('agrega', nueva("    segun m.demanda al m.calculada\n        Vigente(d) -> cantidad_con(m, d)\n        Vencido(_, _) -> 0"))),
    ('b3', 'un parámetro llamado HOY', ('agrega', nueva("    segun m.demanda al HOY\n        Vigente(d) -> cantidad_con(m, d)\n        Vencido(_, _) -> 0", 'm: Material, HOY: Flotante'))),
    ('c1', 'segun que devuelve la demanda en las dos ramas', ('agrega', nueva("    d = segun m.demanda al HOY\n        Vigente(x) -> x\n        Vencido(x, _) -> x\n    cantidad_con(m, d)"))),
    ('c2', 'la demanda sacada de la cobertura', ('agrega', nueva("    cantidad_con(m, posicion(m) / cobertura(m))"))),
    ('c3', 'aunque vencido directo a la regla', ('agrega', nueva("    cantidad_con(m, m.demanda aunque vencido)"))),
    ('c4', 'la cuenta a mano con la cobertura', ('agrega', nueva("    redondear_a_lote(posicion(m) / cobertura(m) * 40 - posicion(m), m.lote)", ret='Flotante supuesto'))),
    ('c4b', 'la cuenta a mano, sin marcar el resultado', ('agrega', nueva("    redondear_a_lote(posicion(m) / cobertura(m) * 40 - posicion(m), m.lote)"))),
    ('c6', 'la fila con la cuenta a mano', ('cambia', "    q = cantidad_a_pedir(m)\n    Fila", "    q = redondear_a_lote(posicion(m) / cobertura(m) * 40 - posicion(m), m.lote)\n    Fila")),
    ('c7', 'un estado decidido con la cobertura', ('cambia', "        estado: estado_de(m),", "        estado: si cobertura(m) < 10 entonces \"Pedir ya\" sino estado_de(m),")),
    ('c5', 'por un recorrido', ('agrega', nueva("    suma([cantidad_con(x, posicion(x) / cobertura(x)) para x en ms])", 'ms: Lista[Material]'))),
]
def probar(src):
    try:
        xyn.compilar(src)
    except Exception as e:
        return 'compilar', str(e).split('\n')[0]
    out, _, _ = verificar_js.revisar(src)
    fallan = [o for o in out if o[1] is not None]
    return ('propiedad' if fallan else 'nada'), f'{len(fallan)} de {len(out)} propiedades fallan'
if __name__ == '__main__':
    print('base:', probar(base))
    filas = []
    for clave, que, (modo, a, *b) in CASOS:
        if modo == 'cambia':
            assert base.count(a) == 1, clave
            src = base.replace(a, b[0])
        else:
            src = base + a
        como, msg = probar(src)
        filas.append((clave, que, como, msg))
        print(f'{clave:4} {como:10} {que}: {msg[:170]}')
    print('atrapados al compilar:', sum(f[2] == 'compilar' for f in filas), 'de', len(filas),
          '| por propiedad:', sum(f[2] == 'propiedad' for f in filas), '| pasan:', [f[0] for f in filas if f[2] == 'nada'])
