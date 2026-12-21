"""Compila un programa con anfitrión a JavaScript y a WebAssembly y corre las mismas sesiones de clics en los dos.

`sesiones(ruta)` da el resumen de comparar_sesiones.js. Uso:
python3 scripts/comparar_sesiones.py [programa.xyn ...] [--sesiones N] [--clics N] [--semilla N] [--limite BYTES]
(sin programas: las ocho herramientas; --limite 0 compacta la memoria en cada clic)
"""
import argparse, glob, json, os, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
from empaquetar_wasm import X, empaquetar, xyn_js


def sesiones(ruta, n=100, clics=60, semilla=1, limite=None):
    decl = X.compilar(open(ruta).read(), X.idioma_de(ruta))[0]
    binario, info = empaquetar(decl)
    with tempfile.TemporaryDirectory() as d:
        js, wasm, inf = (os.path.join(d, a) for a in ('m.js', 'm.wasm', 'm.json'))
        open(js, 'w').write(xyn_js.compilar_js(decl)); open(wasm, 'wb').write(binario); json.dump(info, open(inf, 'w'))
        orden = ['node', os.path.join(RAIZ, 'scripts', 'comparar_sesiones.js'), js, wasm, inf, str(n), str(clics), str(semilla)]
        p = subprocess.run(orden + ([str(limite)] if limite is not None else []), capture_output=True, text=True)
    if not p.stdout:
        raise RuntimeError(p.stderr[-800:])
    return json.loads(p.stdout)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('rutas', nargs='*'); a.add_argument('--sesiones', type=int, default=100); a.add_argument('--clics', type=int, default=60)
    a.add_argument('--semilla', type=int, default=1); a.add_argument('--limite', type=int)
    a = a.parse_args()
    malas = 0
    for r in a.rutas or sorted(glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn'))):
        res = sesiones(r, a.sesiones, a.clics, a.semilla, a.limite)
        malas += len(res['difieren'])
        print(os.path.basename(r), json.dumps(res, ensure_ascii=False), flush=True)
    sys.exit(1 if malas else 0)
