"""datosfirmes nuevo CARPETA · datosfirmes errores ARCHIVO"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def main(args: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="datosfirmes", description="Datos de planta que no se adivinan.")
    s = p.add_subparsers(dest="que", required=True)
    n = s.add_parser("nuevo", help="una carpeta con especificación, reglas, pruebas y pantalla para empezar")
    n.add_argument("carpeta", type=Path)
    e = s.add_parser("errores", help="mete errores a propósito y dice cuáles no detienen tus pruebas")
    e.add_argument("archivo", type=Path)
    e.add_argument("--pruebas", default=f"{sys.executable} -m pytest -q -x")
    e.add_argument("--cuantos", type=int, default=40)
    e.add_argument("--salta", nargs="*", default=[], help="funciones que no cuentan, como la pantalla")
    e.add_argument("--raiz", type=Path, help="la carpeta del proyecto, si las pruebas no están junto al archivo")
    a = p.parse_args(args)
    if a.que == "nuevo":
        if a.carpeta.exists() and any(a.carpeta.iterdir()):
            print(f"{a.carpeta} ya tiene archivos: elige otra carpeta", file=sys.stderr)
            return 1
        a.carpeta.mkdir(parents=True, exist_ok=True)
        for f in sorted((Path(__file__).parent / "plantilla").iterdir()):
            if f.is_file():
                shutil.copyfile(f, a.carpeta / f.name.removesuffix(".txt"))
        print(f"Listo en {a.carpeta}: empieza por especificacion.md")
        return 0
    from .errores import medir
    return 1 if medir(a.archivo, a.pruebas, a.cuantos, a.salta, raiz=a.raiz) else 0


if __name__ == "__main__":
    sys.exit(main())
