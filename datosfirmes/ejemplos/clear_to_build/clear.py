"""Qué órdenes se pueden armar hoy: la especificación de uso/clear_to_build, hecha con la 0.2. Datos inventados.

    informe = evaluar(date(2026, 12, 21), {"lista": ..., "inventario": ..., "ordenes": ..., "llegadas": ...})
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date

from datosfirmes import Cantidad, Fila, SinUnidad, Tabla, Tasa, Unidad, Vence, Vencido, Vigente, cantidad, fecha, misma_clave, numero, texto


class Pieza(Unidad):
    nombre, nombres, entera = "piezas", ("pieza", "pza", "pzas"), True


class Armada(Unidad):
    nombre, nombres, entera = "unidades", ("unidad",), True


class PorCiento(Unidad):
    nombre, nombres = "%", ("por ciento",)


VALE_UN_CONTEO = 10
CERO = cantidad(0, Pieza)

LISTA = Tabla("lista", [texto("Producto", clave=True), texto("Parte", clave=True), numero("Por unidad", Pieza, por=Armada, entre=(1, 1000)),
                        numero("Merma", PorCiento, entre=(0, 50), vacia=True)], unica_con=("Producto", "Parte"))
INVENTARIO = Tabla("inventario", [texto("Parte", clave=True), texto("Ubicacion"), numero("Hay", Pieza, entre=(0, 1_000_000)), fecha("Contado", hasta_hoy=True)], unica_con=("Parte", "Ubicacion"))
ORDENES = Tabla("ordenes", [texto("Orden", unica=True), texto("Producto", clave=True), numero("Cantidad", Armada, entre=(1, 10_000)), fecha("Fecha"), numero("Prioridad", SinUnidad, entre=(1, 9))])
LLEGADAS = Tabla("llegadas", [texto("Pedido", clave=True), texto("Parte", clave=True), numero("Cantidad", Pieza, entre=(1, 1_000_000)), fecha("Promesa")], unica_con=("Pedido", "Parte"))


@dataclass(frozen=True)
class Orden:
    orden: str
    estado: str
    faltan: dict[str, int]


@dataclass(frozen=True)
class NoEntro:
    archivo: str
    renglon: int
    motivo: str


@dataclass(frozen=True)
class Informe:
    ordenes: tuple[Orden, ...]
    rechazos: tuple[NoEntro, ...]
    detenido: str = ""


def evaluar(hoy: date, archivos: Mapping[str, str | bytes]) -> Informe:
    leidas = {t.nombre: t.leer(archivos[t.nombre], hoy=hoy) for t in (LISTA, INVENTARIO, ORDENES, LLEGADAS)}
    rechazos = tuple(NoEntro(n, r.renglon, r.motivo) for n, x in leidas.items() for r in x.rechazos)
    # una prioridad con decimales no es una prioridad
    malas = {f.renglon for f in leidas["ordenes"].filas if f.cantidad("Prioridad", SinUnidad).valor.denominator != 1}
    rechazos += tuple(NoEntro("ordenes", n, "la prioridad es un número entero") for n in sorted(malas))
    detenido = "; ".join(x.resumen() for x in leidas.values() if x.detenida)
    if detenido:
        return Informe((), rechazos, detenido)

    lista: dict[str, list[tuple[str, str, Tasa[Pieza, Armada]]]] = {}
    for f in leidas["lista"].filas:
        merma = f.cantidad_o_falta("Merma", PorCiento) or cantidad(0, PorCiento)
        lista.setdefault(f.clave("Producto"), []).append((f.clave("Parte"), f.texto("Parte"), f.tasa("Por unidad", Pieza, Armada) * (1 + merma.valor / 100)))
    # de qué producto hablaba cada renglón que no entró; None es que no se sabe, y pudo ser de cualquiera
    dudas = {r.texto_o_falta("Producto") for r in leidas["lista"].rechazos if r.clave != "total"}
    dudosos = {misma_clave(x) for x in dudas if x is not None}

    sirve: dict[str, Cantidad[Pieza]] = {}
    vencido: dict[str, Cantidad[Pieza]] = {}
    for f in leidas["inventario"].filas:
        if misma_clave(f.texto("Ubicacion")) == "cuarentena":
            continue
        match Vence(f.cantidad("Hay", Pieza), f.fecha("Contado"), VALE_UN_CONTEO).al(hoy):
            case Vigente(hay):
                suma(sirve, f.clave("Parte"), hay)
            case Vencido(habia):
                suma(vencido, f.clave("Parte"), habia)

    out: list[Orden] = []
    for o in sorted((f for f in leidas["ordenes"].filas if f.renglon not in malas), key=lambda f: (f.fecha("Fecha"), f.cantidad("Prioridad", SinUnidad).valor, f.clave("Orden"))):
        producto = o.clave("Producto")
        if producto in dudosos or None in dudas:
            out.append(Orden(o.texto("Orden"), "LISTA_DUDOSA", {}))
        elif producto not in lista:
            out.append(Orden(o.texto("Orden"), "SIN_LISTA", {}))
        else:
            pide = {k: (nombre, por.techo(o.cantidad("Cantidad", Armada))) for k, nombre, por in lista[producto]}
            falta = {k: n - sirve.get(k, CERO) for k, (_, n) in pide.items() if n > sirve.get(k, CERO)}
            llega = llegan(leidas["llegadas"].filas, o.fecha("Fecha"))
            if not falta:
                estado = "LISTA"
                for k, (_, n) in pide.items():
                    sirve[k] = sirve[k] - n
            elif all(n <= vencido.get(k, CERO) for k, n in falta.items()):
                estado = "RECONTAR"
            elif all(n <= vencido.get(k, CERO) + llega.get(k, CERO) for k, n in falta.items()):
                estado = "ESPERA"
            else:
                estado = "FALTA"
            out.append(Orden(o.texto("Orden"), estado, {pide[k][0]: int(n.valor) for k, n in falta.items()}))
    return Informe(tuple(out), rechazos)


def suma(a: dict[str, Cantidad[Pieza]], k: str, n: Cantidad[Pieza]) -> None:
    a[k] = a.get(k, CERO) + n


def llegan(filas: Iterable[Fila], para: date) -> dict[str, Cantidad[Pieza]]:
    out: dict[str, Cantidad[Pieza]] = {}
    for f in filas:
        if f.fecha("Promesa") <= para:
            suma(out, f.clave("Parte"), f.cantidad("Cantidad", Pieza))
    return out
