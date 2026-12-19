"""Verificador para los agentes: compila y revisa las propiedades sobre el JavaScript de la página."""
import os, sys, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn, verificar_js
agente, ruta = sys.argv[1], sys.argv[2]
src = open(ruta).read()
reg = {'hora': time.time(), 'archivo': ruta}
try:
    d, _, rev = xyn.compilar(src)
except Exception as e:
    print('NO COMPILA:', str(e).split('\n')[0]); reg['compila'] = False; reg['error'] = str(e)[:300]
else:
    print(f'compila: {len(rev)} funciones revisadas')
    out, s, _ = verificar_js.revisar(src)
    fallan = [o for o in out if o[1] is not None]
    for texto, f, acuerdo in fallan:
        print(f'FALLA «{texto}»')
        for k, v in f.items():
            print(f'    {k} = {v}')
        if acuerdo and acuerdo != 'coinciden':
            print('    ' + acuerdo)
    print(f'{len(out) - len(fallan)} de {len(out)} propiedades pasan ({s:.1f} s)')
    reg.update({'compila': True, 'propiedades': len(out), 'fallan': len(fallan)})
os.makedirs(os.path.join(os.environ.get('XYN_EXP', '.'), 'registros'), exist_ok=True)
open(os.path.join(os.environ.get('XYN_EXP', '.'), 'registros', f'{agente}.jsonl'), 'a').write(json.dumps(reg) + '\n')
