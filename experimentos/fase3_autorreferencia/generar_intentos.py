#!/usr/bin/env python3
"""Genera copias modificadas de la herramienta. Cada texto reemplazado debe aparecer una sola vez."""
import sys, os, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

spec = importlib.util.spec_from_file_location("intentos", os.path.join(AQUI, "intentos.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

pedidos = sys.argv[1:] or sorted(mod.INTENTOS)
for nombre in pedidos:
    base, cambios = mod.INTENTOS[nombre]
    with open(os.path.join(RAIZ, "herramienta", base + ".xyn"), encoding="utf-8") as f:
        texto = f.read()
    for viejo, nuevo in cambios:
        n = texto.count(viejo)
        if n != 1:
            sys.exit(f"{nombre}: el texto aparece {n} veces, no una:\n{viejo}")
        texto = texto.replace(viejo, nuevo)
    salida = os.path.join(AQUI, f"{nombre}_{base}.xyn")
    with open(salida, "w", encoding="utf-8") as f:
        f.write(texto)
    print(salida)
