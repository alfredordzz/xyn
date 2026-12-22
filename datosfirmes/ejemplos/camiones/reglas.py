"""Carga de tarimas a camiones: cuánto pesa cada camión, cuánto cuesta y si ya puede salir. Datos inventados.

Las reglas van aquí, sin pantalla: `actualizar(estado, acción)` da el estado siguiente y no cambia el anterior.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from typing import Literal, assert_never

from datosfirmes import (Cantidad, Conversion, Lectura, Tabla, Tasa, Unidad, Vence, Vencido, Vigente, cantidad, el_mas_nuevo, fecha, misma_clave, numero, opcion,
                         texto, total_o_falta)


class Kg(Unidad):
    nombre, nombres = "kg", ("kgs", "kilos", "kilogramos")


class Lb(Unidad):
    nombre, nombres = "lb", ("lbs", "libras")


class Pesos(Unidad):
    nombre, nombres = "pesos", ("mxn",)


LIBRAS_A_KILOS = Conversion(Lb, Kg, "0.45359237")
VIGENCIA_PESADA = {"seca": 7, "refrigerada": 2}
VIGENCIA_TARIFA = 30
LIMITES_PESO = (1, 2000)

TARIMAS = Tabla("tarimas", [texto("Tarima", unica=True), texto("Destino"), opcion("Tipo", ["seca", "refrigerada"]), numero("Peso", Kg, entre=LIMITES_PESO, vacia=True)])
PESADAS = Tabla("pesadas", [texto("Tarima", unica=True), numero("Peso", Kg, entre=LIMITES_PESO), fecha("Fecha", hasta_hoy=True)])
PESADAS_LB = Tabla("pesadas_lb", [texto("Tarima", unica=True), numero("Peso", Kg, entre=LIMITES_PESO, viene_en=LIBRAS_A_KILOS), fecha("Fecha", hasta_hoy=True)])
TARIFAS = Tabla("tarifas", [texto("Destino", unica=True), numero("Costo", Pesos, por=Kg, entre=(0, 100), vacia=True), numero("Minimo", Pesos, entre=(0, 50000), vacia=True),
                            fecha("Cotizada", hasta_hoy=True)])

Motivo = Literal["VACIO", "SIN_PESAR", "PESADA_VENCIDA", "SOBREPESO", "SIN_TARIFA", "TARIFA_VENCIDA"]
Origen = Literal["bascula", "vencida", "declarado", "falta"]


@dataclass(frozen=True)
class Camion:
    clave: str
    destino: str
    capacidad: Cantidad[Kg]
    posiciones: int


CAMIONES = {c.clave: c for c in (Camion("C1", "Laredo", cantidad(9000, Kg), 12), Camion("C2", "Saltillo", cantidad(3500, Kg), 6), Camion("C3", "Laredo", cantidad(3500, Kg), 4))}


@dataclass(frozen=True)
class Tarima:
    clave: str
    destino: str
    tipo: str
    declarado: Cantidad[Kg] | None
    camion: str | None = None
    pesada: Vence[Cantidad[Kg]] | None = None


@dataclass(frozen=True)
class Cobro:
    por_kg: Tasa[Pesos, Kg] | None
    minimo: Cantidad[Pesos] | None


@dataclass(frozen=True)
class Salida:
    """Lo que pesó y costó un camión el día que salió: ya no cambia."""

    peso: Cantidad[Kg]
    costo: Cantidad[Pesos]
    pesos: dict[str, Cantidad[Kg]]


@dataclass(frozen=True)
class Estado:
    hoy: date
    tarimas: dict[str, Tarima] = field(default_factory=dict)
    cobros: dict[str, Vence[Cobro]] = field(default_factory=dict)
    salidas: dict[str, Salida] = field(default_factory=dict)
    lectura: Lectura | None = None
    ignoradas: tuple[str, ...] = ()
    aviso: str = ""
    antes: Estado | None = None


# ---- acciones

@dataclass(frozen=True)
class Cargar:
    lectura: Lectura


@dataclass(frozen=True)
class Asignar:
    tarima: str
    camion: str


@dataclass(frozen=True)
class Quitar:
    tarima: str


@dataclass(frozen=True)
class Pesar:
    tarima: str
    kg: Cantidad[Kg]


@dataclass(frozen=True)
class Despachar:
    camion: str


@dataclass(frozen=True)
class AvanzarDia:
    pass


@dataclass(frozen=True)
class Deshacer:
    pass


@dataclass(frozen=True)
class Reiniciar:
    pass


Accion = Cargar | Asignar | Quitar | Pesar | Despachar | AvanzarDia | Deshacer | Reiniciar
PRIMER_DIA = date(2026, 12, 21)


def inicio() -> Estado:
    return Estado(PRIMER_DIA)


class NoSePuede(Exception):
    """Una acción que no procede: no cambia nada y deja un aviso."""


# ---- las reglas

def peso_para_planear(t: Tarima, hoy: date) -> tuple[Cantidad[Kg] | None, Origen]:
    """El de la báscula, aunque haya vencido; si nunca se pesó, el declarado. Siempre dice de dónde sale."""
    if t.pesada is None:
        return (t.declarado, "declarado") if t.declarado is not None else (None, "falta")
    match t.pesada.con_vigencia(VIGENCIA_PESADA[t.tipo]).al(hoy):
        case Vigente(kg):
            return kg, "bascula"
        case Vencido(kg):
            return kg, "vencida"


def van_en(e: Estado, camion: str) -> list[Tarima]:
    return [t for t in e.tarimas.values() if t.camion == camion]


def peso_de(e: Estado, camion: str) -> Cantidad[Kg] | None:
    if camion in e.salidas:
        return e.salidas[camion].peso
    return total_o_falta((peso_para_planear(t, e.hoy)[0] for t in van_en(e, camion)), Kg)


def costo_de(e: Estado, camion: str) -> Cantidad[Pesos] | None:
    if camion in e.salidas:
        return e.salidas[camion].costo
    peso, vence = peso_de(e, camion), e.cobros.get(CAMIONES[camion].destino)
    cobro = vence.vigente(e.hoy) if vence is not None else None
    if peso is None or cobro is None or cobro.por_kg is None:
        return None
    costo = cobro.por_kg * peso
    if cobro.minimo is not None and van_en(e, camion):
        costo = max(costo, cobro.minimo)
    return costo.redondear(2)


def motivos(e: Estado, camion: str) -> list[Motivo]:
    """Lo que detiene la salida. Un camión que ya salió no tiene ninguno."""
    if camion in e.salidas:
        return []
    c, ts, peso = CAMIONES[camion], van_en(e, camion), peso_de(e, camion)
    origenes = {peso_para_planear(t, e.hoy)[1] for t in ts}
    vence = e.cobros.get(c.destino)
    sin_tarifa = vence is None or vence.aunque_vencido().por_kg is None
    dice: list[tuple[Motivo, bool]] = [
        ("VACIO", not ts),
        ("SIN_PESAR", bool(origenes & {"declarado", "falta"})),
        ("PESADA_VENCIDA", "vencida" in origenes),
        ("SOBREPESO", peso is not None and peso > c.capacidad),
        ("SIN_TARIFA", sin_tarifa),
        ("TARIFA_VENCIDA", not sin_tarifa and vence is not None and vence.vigente(e.hoy) is None),
    ]
    return [m for m, si in dice if si]


def ya_salio(e: Estado, t: Tarima) -> bool:
    return t.camion is not None and t.camion in e.salidas


# ---- cada acción

def actualizar(e: Estado, a: Accion) -> Estado:
    if isinstance(a, Deshacer):
        return replace(e.antes, aviso="") if e.antes is not None else replace(e, aviso="no hay nada que deshacer")
    try:
        d = _hacer(e, a)
    except NoSePuede as x:
        d = replace(e, aviso=str(x))
        # un archivo del que no entra nada no es un cambio, pero se dice por qué
        return replace(d, lectura=a.lectura, ignoradas=()) if isinstance(a, Cargar) else d
    return replace(d, antes=e, aviso="")


def _hacer(e: Estado, a: Accion) -> Estado:
    match a:
        case Cargar(lectura):
            return _cargar(e, lectura)
        case Asignar(tarima, camion):
            t, c = _abierta(e, tarima), _camion(e, camion)
            if t.destino != c.destino:
                raise NoSePuede(f"{t.clave} va a {t.destino} y {c.clave} a {c.destino}")
            if t.camion == c.clave:
                raise NoSePuede(f"{t.clave} ya va en {c.clave}")
            if len(van_en(e, c.clave)) >= c.posiciones:
                raise NoSePuede(f"{c.clave} no tiene posición libre")
            return _con(e, replace(t, camion=c.clave))
        case Quitar(tarima):
            t = _abierta(e, tarima)
            if t.camion is None:
                raise NoSePuede(f"{t.clave} no va en ningún camión")
            return _con(e, replace(t, camion=None))
        case Pesar(tarima, kg):
            t = _abierta(e, tarima)
            if not cantidad(LIMITES_PESO[0], Kg) <= kg <= cantidad(LIMITES_PESO[1], Kg):
                raise NoSePuede(f"{kg} queda fuera de {LIMITES_PESO[0]} a {LIMITES_PESO[1]} kg")
            return _con(e, replace(t, pesada=el_mas_nuevo(t.pesada, _pesada(kg, e.hoy))))
        case Despachar(camion):
            c = _camion(e, camion)
            detienen = motivos(e, c.clave)
            peso, costo = peso_de(e, c.clave), costo_de(e, c.clave)
            if detienen or peso is None or costo is None:
                raise NoSePuede(f"{c.clave} no puede salir: {', '.join(detienen)}")
            pesos = {k: p for k, t in e.tarimas.items() if t.camion == c.clave and (p := peso_para_planear(t, e.hoy)[0]) is not None}
            return replace(e, salidas={**e.salidas, c.clave: Salida(peso, costo, pesos)})
        case AvanzarDia():
            return replace(e, hoy=e.hoy + timedelta(days=1))
        case Reiniciar():
            return inicio()
        case Deshacer():
            raise NoSePuede("se deshace desde actualizar")
        case _:
            assert_never(a)


def _pesada(kg: Cantidad[Kg], dia: date) -> Vence[Cantidad[Kg]]:
    # cuánto vale depende del tipo que tenga la tarima el día que se pregunta: lo pone peso_para_planear
    return Vence(kg, dia, VIGENCIA_PESADA["seca"])


def _con(e: Estado, t: Tarima) -> Estado:
    return replace(e, tarimas={**e.tarimas, misma_clave(t.clave): t})


def _abierta(e: Estado, clave: str) -> Tarima:
    t = e.tarimas.get(misma_clave(clave))
    if t is None:
        raise NoSePuede(f"no hay una tarima {clave}")
    if ya_salio(e, t):
        raise NoSePuede(f"{t.clave} ya salió en {t.camion}")
    return t


def _camion(e: Estado, clave: str) -> Camion:
    if clave not in CAMIONES:
        raise NoSePuede(f"no hay un camión {clave}")
    if clave in e.salidas:
        raise NoSePuede(f"{clave} ya salió")
    return CAMIONES[clave]


# ---- cargar archivos

def _cargar(e: Estado, x: Lectura) -> Estado:
    if not x.filas:
        raise NoSePuede(x.resumen())
    match x.tabla:
        case "tarimas":
            return _cargar_tarimas(e, x)
        case "pesadas" | "pesadas_lb":
            return _cargar_pesadas(e, x)
        case "tarifas":
            cobros = dict(e.cobros)
            for f in x.filas:
                destino = _destino(f.texto("Destino"))
                cobros[destino] = el_mas_nuevo(cobros.get(destino), Vence(Cobro(f.tasa_o_falta("Costo", Pesos, Kg), f.cantidad_o_falta("Minimo", Pesos)), f.fecha("Cotizada"), VIGENCIA_TARIFA))
            return replace(e, cobros=cobros, lectura=x, ignoradas=())
        case _:
            raise NoSePuede(f"no sé qué hacer con {x.tabla}")


def _destino(t: str) -> str:
    """«LAREDO» es Laredo: si no, dejaría viva la tarifa vieja."""
    return next((c.destino for c in CAMIONES.values() if misma_clave(c.destino) == misma_clave(t)), t)


def _cargar_tarimas(e: Estado, x: Lectura) -> Estado:
    """El archivo reemplaza la lista de lo que no ha salido. La que sigue conserva su camión, si va al mismo destino, y su pesada."""
    nuevas = {k: t for k, t in e.tarimas.items() if ya_salio(e, t)}
    ignoradas: list[str] = []
    for f in x.filas:
        k = misma_clave(f.texto("Tarima"))
        antes = e.tarimas.get(k)
        if antes is not None and ya_salio(e, antes):
            ignoradas.append(antes.clave)
            continue
        t = Tarima(f.texto("Tarima"), _destino(f.texto("Destino")), f.texto("Tipo"), f.cantidad_o_falta("Peso", Kg))
        if antes is not None:
            t = replace(t, pesada=antes.pesada, camion=antes.camion if antes.destino == t.destino else None)
        nuevas[k] = t
    return replace(e, tarimas=nuevas, lectura=x, ignoradas=tuple(ignoradas))


def _cargar_pesadas(e: Estado, x: Lectura) -> Estado:
    tarimas, ignoradas = dict(e.tarimas), []
    for f in x.filas:
        k = misma_clave(f.texto("Tarima"))
        t = tarimas.get(k)
        if t is None or ya_salio(e, t):
            ignoradas.append(f.texto("Tarima"))
            continue
        tarimas[k] = replace(t, pesada=el_mas_nuevo(t.pesada, _pesada(f.cantidad("Peso", Kg), f.fecha("Fecha"))))
    return replace(e, tarimas=tarimas, lectura=x, ignoradas=tuple(ignoradas))
