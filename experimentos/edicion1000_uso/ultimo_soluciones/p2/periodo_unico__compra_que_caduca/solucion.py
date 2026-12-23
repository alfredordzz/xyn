from fractions import Fraction

from scipy.stats import poisson

TOL = Fraction(1, 10**9)


def _x(n):
    return Fraction(str(n))


def _ideal_poisson(media, meta):
    if poisson.cdf(0, media) >= meta:
        return 0
    bajo, alto = 0, 1  # cdf(bajo) < meta <= cdf(alto)
    while poisson.cdf(alto, media) < meta:
        bajo, alto = alto, alto * 2
    while alto - bajo > 1:
        medio = (bajo + alto) // 2
        if poisson.cdf(medio, media) >= meta:
            alto = medio
        else:
            bajo = medio
    return alto


def _ideal_tabla(tabla, meta):
    if meta <= 0:
        return 0
    acumulada = Fraction(0)
    for valor, p in tabla:
        acumulada += p
        if acumulada >= meta:
            return valor
    return tabla[-1][0]


def resolver(entrada: dict) -> dict:
    demanda = entrada["demanda"]
    cs, cf = _x(entrada["costo_sobrante"]), _x(entrada["costo_faltante"])
    existencia = int(entrada["existencia"])
    meta = cf / (cf + cs) - TOL

    if demanda["tipo"] == "poisson":
        media = float(demanda["media"])
        ideal = _ideal_poisson(media, float(meta))
        y = max(ideal, existencia)
        cubre = float(poisson.cdf(y, media))
        sobran = max(0.0, y * cubre - media * float(poisson.cdf(y - 1, media)))
        faltan = max(0.0, media * float(poisson.sf(y - 1, media)) - y * float(poisson.sf(y, media)))
        costo = float(cs) * sobran + float(cf) * faltan
    else:
        tabla = sorted((int(v), _x(p)) for v, p in zip(demanda["valores"], demanda["probabilidades"]))
        ideal = _ideal_tabla(tabla, meta)
        y = max(ideal, existencia)
        cubre = min(1.0, float(sum(p for v, p in tabla if v <= y)))
        costo = float(sum(p * (cs * (y - v) if v <= y else cf * (v - y)) for v, p in tabla))
    return {
        "nivel_ideal": ideal,
        "compra": y - existencia,
        "costo_esperado": costo,
        "probabilidad_de_cubrir": cubre,
    }
