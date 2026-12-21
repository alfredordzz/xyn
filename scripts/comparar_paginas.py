"""La página en el navegador: la misma sesión en WebAssembly y en el respaldo de JavaScript, comparando la imagen.

Abre la página dos veces en Chrome, una de ellas sin WebAssembly, hace los mismos clics de ratón en las dos y
compara el lienzo pixel por pixel (y el modelo guardado) después de cada uno. Recarga a media sesión.
Uso: python3 scripts/comparar_paginas.py pagina.html [clics] [captura.png]
"""
import os, random, sys
from playwright.sync_api import sync_playwright

ruta, clics = os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 120
rng = random.Random(9)
FOTO = "() => [document.getElementById('lienzo').toDataURL(), JSON.stringify(Object.entries(localStorage))]"
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel='chrome')
    pags, errores = [], []
    for sin in (False, True):
        ctx = nav.new_context(viewport={'width': 1340, 'height': 1000})
        if sin:
            ctx.add_init_script('delete globalThis.WebAssembly')
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        p = ctx.new_page(); p.on('pageerror', lambda e: errores.append(str(e))); p.goto('file://' + ruta); p.wait_for_timeout(500)
        pags.append(p)
    print([p.inner_text('#motor') for p in pags])
    difieren, distintas = 0, set()
    for i in range(clics + 1):
        a, b = (p.evaluate(FOTO) for p in pags)
        difieren += a != b; distintas.add(a[0])
        if i == clics // 2:
            for p in pags:
                p.reload(); p.wait_for_timeout(300)
            continue
        zona = rng.choice(pags[1].evaluate("() => { const f = JSON.parse(JSON.stringify(Xyn.anfitrion.dibujar(JSON.parse(localStorage.getItem('xyn-modelo-' + document.body.dataset.modulo)) || Xyn.anfitrion.inicio()))); return f.filter((x) => x.c === 'Zona').map((z) => [z.a[0] + z.a[2] / 2, z.a[1] + z.a[3] / 2]); }"))
        for p in pags:
            c = p.evaluate("() => { const r = document.getElementById('lienzo').getBoundingClientRect(); return [r.left, r.top, r.width / Xyn.constantes.ANCHO]; }")
            p.mouse.click(c[0] + zona[0] * c[2], c[1] + zona[1] * c[2])
    if len(sys.argv) > 3:
        pags[0].screenshot(path=sys.argv[3], full_page=False)
    print(f'clics: {clics}; imágenes distintas entre sí: {len(distintas)}; difieren: {difieren}; errores: {errores}')
    nav.close()
sys.exit(1 if difieren or errores else 0)
