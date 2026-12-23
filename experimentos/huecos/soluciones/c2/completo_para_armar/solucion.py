from fractions import Fraction
import math


def numero(x, minimo=0, estricto=False, entero=False):
    """Fraction exacta si x es un número válido; None si falta o no sirve."""
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        return None
    n = Fraction(str(x))
    if minimo is not None and (n < minimo or (estricto and n == minimo)):
        return None
    if entero and n.denominator != 1:
        return None
    return n


def clave(x):
    """Texto comparable de un nombre o folio; None si falta."""
    if isinstance(x, bool) or not isinstance(x, (str, int)):
        return None
    return " ".join(str(x).split()).casefold() or None


def lista(entrada, llave, dudas, vacia=False):
    """Renglones válidos de una lista; lo que falte se anota en dudas."""
    filas = entrada.get(llave)
    if not isinstance(filas, list) or (not filas and not vacia):
        dudas.append(f"falta {llave}")
        return []
    buenas = [f for f in filas if isinstance(f, dict)]
    if len(buenas) != len(filas):
        dudas.append(f"{llave}: hay renglones ilegibles")
    return buenas


def respuesta(mal, dudas, **extra):
    """mal solo si es seguro; con dudas nunca bien."""
    estado = "mal" if mal else "no_se_sabe" if dudas else "bien"
    return {"estado": estado, "dudas": dudas, **extra}


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["entrada ilegible"])
    dudas = []
    orden = entrada.get("orden")
    orden = orden if isinstance(orden, dict) else {}
    producto = clave(orden.get("producto"))
    piezas = numero(orden.get("piezas"), estricto=True, entero=True)
    if producto is None or piezas is None:
        dudas.append("orden: producto o piezas faltantes o inválidos")

    necesita = {}
    for r in lista(entrada, "lista_de_materiales", dudas):
        p, c = clave(r.get("producto")), clave(r.get("componente"))
        if p is None:
            dudas.append("lista de materiales: renglón sin producto")
        elif p == producto:
            cantidad = numero(r.get("cantidad"), estricto=True)
            if c is None:
                dudas.append("lista de materiales: renglón sin componente")
            elif c in necesita:
                dudas.append(f"lista de materiales: {r['componente']} repetido")
                necesita[c] = None
            else:
                necesita[c] = cantidad
                if cantidad is None:
                    dudas.append(f"{r['componente']}: cantidad faltante o inválida")
    if producto is not None and not necesita:
        dudas.append("el producto no tiene lista de materiales")

    filas = {}
    inciertos = set()
    sin_nombre = False
    for r in lista(entrada, "inventario", dudas):
        c = clave(r.get("componente"))
        if c is None:
            dudas.append("inventario: renglón sin componente")
            sin_nombre = True
        elif c in necesita:
            hay, situacion = numero(r.get("piezas")), clave(r.get("situacion"))
            filas.setdefault(c, [])
            if situacion is None or hay is None:
                dudas.append(f"inventario de {r['componente']}: piezas o situación faltantes o inválidas")
                inciertos.add(c)
            elif situacion == "disponible":
                # El renglón completo distingue un duplicado de otra ubicación.
                filas[c].append((hay, repr(sorted(r.items(), key=str))))

    faltantes = {}
    for c, cantidad in necesita.items():
        if c not in filas:
            dudas.append(f"{c}: no aparece en inventario")
        elif cantidad is not None and piezas is not None and c not in inciertos and not sin_nombre:
            pide = cantidad * piezas
            hay = sum(h for h, _ in filas[c])
            if hay < pide:
                faltantes[c] = float(pide - hay)
            elif sum(h for h, _ in set(filas[c])) < pide:
                dudas.append(f"{c}: solo alcanza si los renglones idénticos no son un duplicado")
    return respuesta(bool(faltantes), dudas, faltantes=faltantes)
