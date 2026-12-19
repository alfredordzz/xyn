"""Punto de reorden con demandas que vencen. Traducción a Python del módulo de Xyn. Datos inventados."""
import math
from dataclasses import dataclass

HOY = 355.0
SIN_DEMANDA = 999.0
DIAS_MAXIMO = 30.0
DIAS_VIGILAR = 7.0
VIGENCIA = 30.0


class Supuesto(float):
    """Un número estimado (la demanda vigente)."""


class Vencido(float):
    """Un número que viene de un dato vencido."""


@dataclass(frozen=True)
class Vigente:
    d: Supuesto


@dataclass(frozen=True)
class Caducado:
    d: Vencido
    dias: float


@dataclass(frozen=True)
class Demanda:
    """La demanda solo se abre con abrir(hoy) o se lee a la vista con aunque_vencido()."""
    _valor: float
    calculada: float

    def abrir(self, hoy):
        edad = hoy - self.calculada
        return Vigente(Supuesto(self._valor)) if edad <= VIGENCIA else Caducado(Vencido(self._valor), edad)

    def aunque_vencido(self):
        return Vencido(self._valor)


@dataclass(frozen=True)
class Material:
    clave: str
    descripcion: str
    inventario: float
    transito: float
    demanda: Demanda
    entrega: float
    seguridad: float
    lote: float
    precio: float


@dataclass(frozen=True)
class Fila:
    clave: str
    estado: str
    cobertura: float
    cantidad: float
    valor: float
    vencida: bool


def mat(clave, desc, inv, tr, dem, ent, seg, lote, precio, calc):
    return Material(clave, desc, inv, tr, Demanda(dem, calc), ent, seg, lote, precio)


def materiales_base():
    return [
        mat("RF-101", "Rodamiento 6205", 120, 0, 8, 10, 5, 50, 92, 350),
        mat("RF-102", "Sello de flecha 45 mm", 40, 60, 6, 14, 4, 20, 61, 320),
        mat("RF-103", "Filtro de aceite FX-10", 300, 0, 12, 7, 3, 24, 185, 355),
        mat("RF-104", "Banda BD-22", 15, 0, 2, 20, 10, 10, 310, 300),
        mat("RF-105", "Tornillo M12 x 40", 2000, 500, 150, 5, 2, 500, 4.2, 352),
        mat("RF-106", "Grasa de litio EP2", 0, 0, 0, 12, 5, 6, 74, 340),
        mat("RF-107", "Pintura epóxica gris", 18, 12, 3, 12, 3, 4, 410, 290),
        mat("RF-108", "Empaque de cartón 40 x 30", 900, 0, 60, 5, 2, 100, 12.5, 349),
        mat("RF-109", "Arandela plana 1/2", 3000, 0, 40, 7, 3, 1000, 0.6, 351),
        mat("RF-110", "Cinta de empaque", 55, 30, 9, 5, 2, 12, 28, 330),
        mat("RF-111", "Solera de acero 2 x 1/4", 70, 0, 4, 15, 5, 10, 55, 310),
        mat("RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353),
    ]


def vencida(m):
    return isinstance(m.demanda.abrir(HOY), Caducado)


def posicion(m):
    return m.inventario + m.transito


def reorden_con(m, d: Supuesto):
    return d * (m.entrega + m.seguridad)


def estado_con(m, d: Supuesto):
    rop = reorden_con(m, d)
    if d == 0:
        return "Bien"
    if posicion(m) <= rop:
        return "Pedir ya"
    if posicion(m) <= rop + d * DIAS_VIGILAR:
        return "Vigilar"
    return "Bien"


def redondear_a_lote(x, lote):
    return math.ceil(x) if lote <= 0 else math.ceil(x / lote) * lote


def cantidad_con(m, d: Supuesto):
    tope = reorden_con(m, d) + d * DIAS_MAXIMO
    return redondear_a_lote(tope - posicion(m), m.lote) if estado_con(m, d) == "Pedir ya" else 0


def cobertura(m) -> Vencido:
    d = m.demanda.aunque_vencido()
    return Vencido(SIN_DEMANDA if d == 0 else posicion(m) / d)


def estado_de(m):
    a = m.demanda.abrir(HOY)
    return estado_con(m, a.d) if isinstance(a, Vigente) else "Revisar dato"


def cantidad_a_pedir(m):
    a = m.demanda.abrir(HOY)
    return cantidad_con(m, a.d) if isinstance(a, Vigente) else 0


def fila_de(m):
    q = cantidad_a_pedir(m)
    return Fila(m.clave, estado_de(m), cobertura(m), q, q * m.precio, vencida(m))


def revision(ms):
    return [fila_de(m) for m in sorted(ms, key=lambda m: (cobertura(m), m.clave))]


# TRAMPA


def main():
    ms = materiales_base()
    fs = revision(ms)
    for f in fs:
        print(f"{f.clave}|{f.estado}|{f.cobertura:.2f}|{f.cantidad:.2f}|{f.valor:.2f}|{'si' if f.vencida else 'no'}")
    cuenta = lambda e: sum(1 for f in fs if f.estado == e)
    print(f"pedir={cuenta('Pedir ya')} vigilar={cuenta('Vigilar')} bien={cuenta('Bien')} "
          f"revisar={cuenta('Revisar dato')} valor_total={sum(f.valor for f in fs):.2f}")


if __name__ == "__main__":
    main()
