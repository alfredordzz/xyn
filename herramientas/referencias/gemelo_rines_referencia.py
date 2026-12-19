"""Simulación de referencia escrita desde la especificación, sin mirar el código del agente.
Compara, después de cada clic de 400 recorridos al azar, máquinas, hora y OEE."""
import os
import sys, random, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'prototipo'))
import xyn
src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gemelo_rines.xyn')).read()
d = xyn.compilar(src)[0]; it = xyn.Interprete(d, [])
anf = next(dict(x[1]) for x in d if x[0] == 'anfitrion')
def est(e):  # Ctor -> tupla simple
    return (e.nombre,) + tuple(a.nombre for a in e.args)
def ref_inicial(m):
    return {'hora': 0, 'maq': {x['clave']: dict(x, estado=est(x['estado'])) for x in m['maquinas']},
            'fallas': [(f['hora'], f['clave'], f['motivo'].nombre) for f in m['fallas']]}
def ref_avanzar(r):
    if r['hora'] >= 8: return
    for h, c, mo in r['fallas']:
        if h == r['hora'] and r['maq'][c]['estado'] == ('Corriendo',):
            r['maq'][c]['estado'] = ('Parada', mo)
    for x in r['maq'].values():
        if x['estado'] == ('Corriendo',):
            hechos = math.floor(3600 / x['ciclo_real']); s = math.floor(hechos / x['scrap_cada'])
            if x['husillo'] > x['limite']: s *= 2
            x['scrap'] += s; x['buenos'] += hechos - s; x['husillo'] += 1; x['min_corriendo'] += 60
        else:
            x['min_detenida'] += 60
    r['hora'] += 1
def ref_hacer(r, c, mando):
    x = r['maq'][c]; e = x['estado']; k = mando.nombre
    if k == 'Arrancar':
        if e[0] != 'Mantenimiento': x['estado'] = ('Corriendo',)
    elif k == 'Parar':
        mo = mando.args[0].nombre
        if e[0] != 'Mantenimiento' and e != ('Parada', mo): x['estado'] = ('Parada', mo)
    elif k == 'Mandar':
        if e[0] != 'Mantenimiento': x['estado'] = ('Mantenimiento', mando.args[0].nombre)
    elif k == 'Terminar':
        if e[0] == 'Mantenimiento': x['estado'] = ('Corriendo',); x['husillo'] = 0
def ref_oee(r, x):
    if r['hora'] == 0: return 0
    disp = x['min_corriendo'] / (r['hora'] * 60)
    prod = x['buenos'] + x['scrap']
    rend = prod * x['ciclo_ideal'] / (x['min_corriendo'] * 60) if x['min_corriendo'] > 0 else 0
    cal = x['buenos'] / prod if prod > 0 else 0
    return disp * rend * cal
g = xyn.Generador(d, random.Random(5)); g.it = it
dif = []; clics = 0; horas = []
campos = ['ciclo_real', 'husillo', 'buenos', 'scrap', 'min_corriendo', 'min_detenida']
for n in range(400):
    rec = g.recorrido(); m = it.llamar(anf['inicio'], []); r = ref_inicial(m)
    for e in rec:
        clics += 1
        m = it.llamar(anf['actualizar'], [m, e])
        if e.nombre == 'AvanzarHora': ref_avanzar(r)
        elif e.nombre == 'Reiniciar': r = ref_inicial(it.llamar(anf['inicio'], []))
        elif e.nombre == 'Hacer': ref_hacer(r, e.args[0], e.args[1])
        if m['hora'] != r['hora']: dif.append(('hora', n)); break
        malo = False
        for x in m['maquinas']:
            y = r['maq'][x['clave']]
            if est(x['estado']) != y['estado'] or any(abs(x[c] - y[c]) > 1e-9 for c in campos):
                dif.append(('maquina', x['clave'], n, e)); malo = True; break
            if abs(it.llamar('oee', [m, x]) - ref_oee(r, y)) > 1e-9:
                dif.append(('oee', x['clave'], n)); malo = True; break
        if malo: break
    horas.append(m['hora'])
print('recorridos', 400, 'clics', clics, 'diferencias', len(dif), dif[:3])
print('hora final: ', {h: horas.count(h) for h in sorted(set(horas))})
# un turno completo sin tocar nada, y el mismo con acciones en medio
for nombre, pasos in [('turno completo', ['A'] * 9), ('con acciones', ['A', 'A', ('B-OP20', 'Arrancar'), 'A', ('A-OP20', 'Mandar'), 'A', ('A-OP20', 'Terminar'), 'A', 'A', 'A', 'A', 'A'])]:
    m = it.llamar(anf['inicio'], []); r = ref_inicial(m); ok = True
    for p in pasos:
        if p == 'A':
            e = xyn.Ctor('AvanzarHora'); ref_avanzar(r)
        else:
            mando = xyn.Ctor('Mandar', [xyn.Ctor('Preventivo')]) if p[1] == 'Mandar' else xyn.Ctor(p[1])
            e = xyn.Ctor('Hacer', [p[0], mando]); ref_hacer(r, p[0], mando)
        m = it.llamar(anf['actualizar'], [m, e])
        for x in m['maquinas']:
            y = r['maq'][x['clave']]
            ok &= est(x['estado']) == y['estado'] and all(abs(x[c] - y[c]) < 1e-9 for c in campos) and abs(it.llamar('oee', [m, x]) - ref_oee(r, y)) < 1e-9
    print(nombre, 'hora', m['hora'], 'coincide', ok, 'OEE planta', round(it.llamar('oee_planta', [m]) * 100, 1), 'buenos', sum(x['buenos'] for x in m['maquinas']), 'scrap', sum(x['scrap'] for x in m['maquinas']))
