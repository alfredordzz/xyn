"""Un programa de Xyn con anfitrión → su módulo de WebAssembly y lo que la página necesita saber de él.

`empaquetar(decl)` da (binario, info); `info` es lo que recibe xynDesdeWasm (wasm/anfitrion.js).
Uso: python3 scripts/empaquetar_wasm.py programa.xyn salida   → salida.wasm y salida.json
"""
import json, os, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import compilador as X
import xyn_js, xyn_wasm


def empaquetar(decl):
    it = X.Interprete(decl, [])
    wat, hechas, fuera, disp = xyn_wasm.traducir(decl, it, disposicion=True)
    anf = next(dict(d[1]) for d in decl if d[0] == 'anfitrion')
    for k in ('inicio', 'actualizar', 'dibujar'):
        if anf[k] not in hechas:
            raise SystemExit(f'«{anf[k]}» no se traduce a WebAssembly: {fuera.get(anf[k])}')
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    js = xyn_js.JS(decl)
    # los mismos mensajes que el módulo de JavaScript, en el orden en que los numera el traductor
    mensajes = []
    for n, f in fns.items():
        for verbo, cond in (('requiere', f[5]), ('asegura', f[6])):
            if cond is not None:
                mensajes.append(f'contrato roto: «{n}» {verbo} {js.texto(cond)}')
    act = fns[anf['actualizar']]
    info = {'tipos': disp, 'mensajes': mensajes, 'anfitrion': {k: anf[k] for k in ('inicio', 'actualizar', 'dibujar')},
            'modelo': xyn_wasm.nombre_de(act[2][0][1]), 'evento': xyn_wasm.nombre_de(act[2][1][1]),
            'firmas': {'dibujar': xyn_wasm.nombre_de(fns[anf['dibujar']][3])},
            'constantes': {c: it.consts[c if c in it.consts else i] for c, i in (('ANCHO', 'WIDTH'), ('ALTO', 'HEIGHT'))}}
    p = subprocess.run(['node', os.path.join(RAIZ, 'wasm', 'ensamblar.js')], input=wat.encode(), capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr.decode()[-800:])
    return p.stdout, info


if __name__ == '__main__':
    b, info = empaquetar(X.compilar(open(sys.argv[1]).read())[0])
    open(sys.argv[2] + '.wasm', 'wb').write(b)
    json.dump(info, open(sys.argv[2] + '.json', 'w'), ensure_ascii=False)
    print(f'{len(b)} bytes')
