"""Reparte 30 problemas en 20 visibles y 10 ocultos.

Uso: python3 reparto.py CARPETA_DE_PROBLEMAS DESTINO_VISIBLES ARCHIVO_TAR_GZ

Ordena las carpetas por nombre, las parte en grupos de 3 y saca una de cada grupo
con la semilla del commit que guarda el criterio. No imprime nombres.
"""
import json
import pathlib
import random
import re
import shutil
import sys
import tarfile

SEMILLA = "4c268966d17556211b07fd4c433ece28705b454a"
ARCHIVOS = ("especificacion.md", "fuente.md", "referencia.py", "casos.json", "revision.py")


def repartir(nombres):
    carpetas = sorted(nombres)
    assert len(carpetas) == 30, len(carpetas)
    r = random.Random(SEMILLA)
    visibles, ocultos = [], []
    for i in range(0, 30, 3):
        grupo = carpetas[i:i + 3]
        cual = r.randrange(3)
        ocultos.append(grupo[cual])
        visibles += [c for k, c in enumerate(grupo) if k != cual]
    return visibles, ocultos


def contar(carpetas):
    casos = [c for d in carpetas for c in json.loads((d / "casos.json").read_text())]
    return len(casos), sum(c["grave"] for c in casos)


def main():
    origen, destino, tar = map(pathlib.Path, sys.argv[1:4])
    visibles, ocultos = repartir(d.name for d in origen.iterdir() if d.is_dir())

    destino.mkdir(parents=True, exist_ok=True)
    renglones = []
    for nombre in visibles:
        (destino / nombre).mkdir()
        for archivo in ARCHIVOS:
            shutil.copy(origen / nombre / archivo, destino / nombre / archivo)
        titulo = (origen / nombre / "especificacion.md").read_text().splitlines()[0].lstrip("# ")
        url = re.search(r"https?://\S+", (origen / nombre / "fuente.md").read_text())[0]
        casos, graves = contar([origen / nombre])
        familia, corto = nombre.split("__")
        renglones.append(f"| {familia} | [{corto}]({nombre}/especificacion.md) | {titulo} | {url} | {casos} | {graves} |")

    with tarfile.open(tar, "w:gz") as t:
        for k, nombre in enumerate(ocultos, start=1):
            for archivo in ARCHIVOS:
                t.add(origen / nombre / archivo, arcname=f"oculto_{k:02d}/{archivo}")

    cv, gv = contar([origen / n for n in visibles])
    co, go = contar([origen / n for n in ocultos])
    (destino / "indice.md").write_text("\n".join([
        "# Los 20 problemas visibles", "",
        "| Familia | Nombre | Qué decide | Fuente | Casos | Graves |", "|---|---|---|---|---:|---:|",
        *renglones, f"| **Total** | 20 | | | **{cv}** | **{gv}** |", "",
        f"Ocultos: son 10, con {co} casos y {go} graves en total. Están cifrados en `../ocultos.tar.gz.enc`.", "",
        "Cada carpeta trae `especificacion.md`, `fuente.md`, `referencia.py`, `casos.json` y `revision.py`. "
        "`python3 revision.py` corre todos los casos contra la referencia y contra la revisión. "
        "Algunas usan numpy y scipy.", ""]))
    print("visibles", len(visibles), "casos", cv, "graves", gv)
    print("ocultos", len(ocultos), "casos", co, "graves", go)


if __name__ == "__main__":
    main()
