"""Un banco inventado: cuentas y movimientos al azar, siempre iguales con la misma semilla. Ninguna persona es real."""
import random
from dataclasses import replace
from decimal import Decimal

from banco import Cuenta, escribe_maestro

NOMBRES = "ANA LUIS MARÍA JOSÉ ELENA RAÚL SOFÍA IVÁN LUCÍA HUGO INÉS OMAR".split()
APELLIDOS = "PEÑA MUÑOZ GARZA TREVIÑO LUNA RÍOS SALAS CANTÚ NÚÑEZ VEGA MORA LEAL".split()


def cuentas(azar: random.Random, cuantas: int = 300) -> bytes:
    salida = []
    for i in range(cuantas):
        tipo = azar.choice("AAACCN")
        nombre = f"{azar.choice(NOMBRES)} {azar.choice(APELLIDOS)} {azar.choice(APELLIDOS)}".encode("latin-1").ljust(30)
        datos = {"A": f"{azar.choice([12500, 25000, 37575, 41250, 60000]):06d}  ", "C": f"{azar.choice([0, 0, 5000, 20000]):07d} ", "N": f"{azar.randint(1, 40):04d}    "}[tipo]
        apertura = f"{azar.randint(1994, 2026) % 100:02d}{azar.randint(1, 12):02d}{azar.randint(1, 28):02d}"
        saldo = Decimal(azar.choice([azar.randint(0, 400_000), azar.randint(0, 9_000_000), azar.randint(0, 90_000_000)])) / 100
        salida.append(Cuenta(f"{10_000_000 + i * 37}", nombre, tipo, azar.choices("ABC", [94, 4, 2])[0], saldo, Decimal(0), apertura, "261130", datos.encode()))
    return escribe_maestro(salida)


def dia(azar: random.Random, maestro: bytes, cuantos: int = 120) -> str:
    numeros = [maestro[i:i + 8].decode() for i in range(0, len(maestro), 73)]
    cual = lambda: azar.choice(numeros) if azar.random() < 0.985 else f"{azar.randint(1, 9_999_999):08d}"
    lineas = []
    for s in range(1, cuantos + 1):
        tipo = azar.choices("DRTX", [40, 38, 21, 1])[0]
        importe = azar.choice([azar.randint(1, 50_000), azar.randint(1, 2_000_000)])
        lineas.append(f"{s:06d}{cual()}{tipo}{importe:011d}{cual() if tipo == 'T' else '00000000'}\n")
    return "".join(lineas)


def frontera() -> tuple[bytes, str]:
    """Casos escogidos a mano, que al azar casi nunca salen. Los movimientos se repiten cada día."""
    salida = []

    def pon(tipo: str, saldo: str, datos: str, apertura: str = "200101", estado: str = "A") -> str:
        numero = f"{20_000_000 + len(salida)}"
        salida.append(Cuenta(numero, b"CASO DE FRONTERA".ljust(30), tipo, estado, Decimal(saldo), Decimal(0), apertura, "261130", datos.encode().ljust(8)))
        return numero

    pon("A", "-1234.00", "036000")                                        # va primero: el total de intereses empieza negativo
    for saldo in ("50", "150", "250", "350", "450", "1050", "1150"):     # con 3.60% y 31 días, el interés cae en medio centavo exacto
        pon("A", saldo, "036000")
    for anio in ("15", "16", "17", "26", "00", "99", "94"):              # diez años justos, once, y el cambio de siglo
        pon("A", "100000", "012500", f"{anio}0615")
    for saldo in ("1999.99", "2000", "2000.01", "0", "-0.01", "-4999.99"):   # la comisión empieza abajo de 2,000
        pon("C", saldo, "0005000")
    for _ in range(130):                                                 # sus comisiones suman más de 9,999.99
        pon("C", "100", "0005000")
    tope = pon("A", "999999999.99", "060000")                            # el saldo más grande que cabe
    pon("N", "10", "0001")
    pon("A", "150", "036000", estado="B")
    casi = pon("A", "998000000", "060000")                               # su interés ya no cabe en el saldo
    rico = pon("C", "999999999", "0005000")                              # el disponible no cabe
    linea = pon("C", "0", "0005000")
    salida.append(replace(salida[-1], tipo="N", saldo=Decimal(7)))         # el mismo número dos veces: manda la primera
    movimientos = [(casi, "T", 100000, tope), (linea, "R", 500000, "0"), (linea, "R", 1, "0"), (linea, "D", 500000, "0"), (linea, "T", 100, linea), (tope, "D", 1, "0"), (tope, "R", 0, "0"), (rico, "R", 700000, "0"), (casi, "T", 1, casi)]
    return escribe_maestro(salida), "".join(f"{i:06d}{c}{t}{m:011d}{int(d):08d}\n" for i, (c, t, m, d) in enumerate(movimientos, 1))
