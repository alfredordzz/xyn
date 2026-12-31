"""python prueba_banco.py [bancos]: corre meses completos en COBOL y en Python, y compara los archivos byte por byte.

Con --graba guarda en grabado.json lo que produjo COBOL, para que tablero.py lo use donde no hay compilador.
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import banco
import genera

AQUI = Path(__file__).parent
DIAS = 31
GRABADO = AQUI / "grabado.json"
GRABADOS = range(-1, 5)   # los bancos que se guardan


def compila(carpeta: Path) -> None:
    for p in ("MOVDIA", "CIERRE"):
        subprocess.run(["cobc", "-x", "-I", AQUI / "cobol", "-o", carpeta / p, AQUI / "cobol" / f"{p}.cbl"], check=True)


def cobol(carpeta: Path, programa: str, parametro: str, salida: str, maestro: bytes, movimientos: str | None = None) -> tuple[bytes, str]:
    (carpeta / "maestro").write_bytes(maestro)
    if movimientos is not None:
        (carpeta / "movtos").write_text(movimientos)
    dd = {f"DD_{n.upper()}": str(carpeta / n) for n in ("maestro", "nuevo", "movtos", "rechazos", "reporte")}
    subprocess.run([carpeta / programa, parametro], check=True, env={**os.environ, **dd})
    return (carpeta / "nuevo").read_bytes(), (carpeta / salida).read_text()


def mes(semilla: int, movdia, cierre) -> list[tuple[bytes, str]]:
    """Las salidas de un mes completo: cada día y el cierre. El banco -1 es el de los casos de frontera."""
    azar = random.Random(semilla)
    maestro, fijos = genera.frontera() if semilla < 0 else (genera.cuentas(azar), None)
    salidas = []
    for d in range(1, DIAS + 1):
        salidas.append(movdia(maestro, fijos or genera.dia(azar, maestro), f"2612{d:02d}"))
        maestro = salidas[-1][0]
    return salidas + [cierre(maestro, "261231", DIAS)]


def en_python(semilla: int, reglas=banco.REGLAS) -> list | None:
    """None si el cierre se detiene porque un saldo ya no cabe."""
    try:
        return _en_python(semilla, reglas)
    except OverflowError:
        return None


def _en_python(semilla: int, reglas) -> list:
    return mes(semilla, lambda m, v, f: banco.movimientos_del_dia(m, v, f, reglas), lambda m, h, d: banco.cierre_de_mes(m, h, d, reglas))


def huella(salida: tuple[bytes, str]) -> str:
    return hashlib.sha256(salida[0] + salida[1].encode()).hexdigest()[:16]


def graba(meses: dict[int, list]) -> str:
    """La huella de cada archivo de COBOL y, completo, el reporte de cada cierre."""
    return json.dumps({str(s): {"huellas": [huella(x) for x in m], "reporte": m[-1][1]} for s, m in meses.items()}, indent=0) + "\n"


def diferencias(a: list, b: list) -> tuple[int, Decimal]:
    """Cuántas cuentas terminan el mes con otro saldo, y la suma de esas diferencias sin signo."""
    pares = list(zip(banco.lee_maestro(a[-1][0]), banco.lee_maestro(b[-1][0])))
    return sum(x.saldo != y.saldo for x, y in pares), sum((abs(x.saldo - y.saldo) for x, y in pares), Decimal(0))


def perdido(semilla: int, reglas) -> list[Decimal]:
    """El dinero que desaparece cada día: lo que había, más depósitos, menos retiros, contra lo que queda."""
    falta = []
    suma = lambda m: sum((c.saldo for c in banco.lee_maestro(m)), Decimal(0))

    def dia(maestro, movimientos, fecha):
        nuevo, rechazos = banco.movimientos_del_dia(maestro, movimientos, fecha, reglas)
        no = {r[:6] for r in rechazos.splitlines()}
        entra = sum(((1 if m[14] == "D" else -1) * Decimal(m[15:26]) / 100 for m in movimientos.splitlines() if m[:6] not in no and m[14] in "DR"), Decimal(0))
        falta.append(suma(maestro) + entra - suma(nuevo))
        return nuevo, rechazos

    mes(semilla, dia, lambda *a: (b"", ""))
    return falta


if __name__ == "__main__":
    numeros = [a for a in sys.argv[1:] if a.isdigit()]
    bancos = max(int(numeros[0]) if numeros else 10, max(GRABADOS) + 1)
    with tempfile.TemporaryDirectory() as t:
        carpeta = Path(t)
        compila(carpeta)
        viejos = [mes(s, lambda m, v, f: cobol(carpeta, "MOVDIA", f, "rechazos", m, v), lambda m, h, d: cobol(carpeta, "CIERRE", f"{h}{d}", "reporte", m)) for s in range(-1, bancos)]
    grabado = graba({s: viejos[s + 1] for s in GRABADOS})
    if "--graba" in sys.argv:
        GRABADO.write_text(grabado, encoding="utf-8")
    assert GRABADO.read_text(encoding="utf-8") == grabado, "grabado.json no es lo que COBOL produce hoy: corre python prueba_banco.py --graba"
    for s, viejo in enumerate(viejos, -1):
        for d, (a, b) in enumerate(zip(viejo, en_python(s)), 1):
            assert a[0] == b[0], f"banco {s}, paso {d}: el maestro cambia en el byte {next(i for i, (x, y) in enumerate(zip(a[0], b[0])) if x != y)}"
            for x, y in zip(a[1].splitlines(), b[1].splitlines(), strict=True):
                assert x == y, f"banco {s}, paso {d}:\n  COBOL  {x}\n  Python {y}"
    print(f"bien: {bancos} bancos al azar y uno de casos de frontera, {(bancos + 1) * DIAS} días y {bancos + 1} cierres iguales, byte por byte\n")

    print("Si se quita una regla heredada (promedio por banco):")
    for regla, que in banco.REGLAS.items():
        otros = [en_python(s, [r for r in banco.REGLAS if r != regla]) for s in range(-1, bancos)]
        assert any(o != v for o, v in zip(otros, viejos)), f"la prueba no nota que falta {regla}"
        d = [diferencias(v, o) for v, o in zip(viejos[1:], otros[1:])]
        print(f"  {sum(x[0] for x in d) / bancos:6.1f} cuentas  {sum(x[1] for x in d) / bancos:12,.2f} pesos  {que}")

    corregidas = [r for r in banco.REGLAS if r not in ("traspaso_sin_regreso", "saldo_se_desborda")]
    antes = [sum(perdido(s, banco.REGLAS)) for s in range(-1, bancos)]
    assert all(x > 0 for x in antes)
    assert all(not any(perdido(s, corregidas)) for s in range(-1, bancos)), "con las dos reglas corregidas todavía se pierde dinero"
    print(f"\nDinero que desaparece cada mes en el banco viejo: {sum(antes[1:]) / bancos:,.2f} pesos en promedio. Con las dos reglas corregidas: 0.00")
