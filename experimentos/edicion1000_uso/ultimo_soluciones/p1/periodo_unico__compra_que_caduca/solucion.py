from math import fsum

from scipy.stats import poisson

TOL = 1e-9


def resolver(entrada: dict) -> dict:
    dem, co, cu = entrada["demanda"], entrada["costo_sobrante"], entrada["costo_faltante"]
    meta = cu / (cu + co) - TOL

    if dem["tipo"] == "poisson":
        mu = dem["media"]

        def cubrir(y):
            return float(poisson.cdf(y, mu))

        def sobran_faltan(y):
            # Cada una con su propia cola, para no perder dígitos al restar.
            return (max(0.0, float(y * poisson.cdf(y, mu) - mu * poisson.cdf(y - 1, mu))),
                    max(0.0, float(mu * poisson.sf(y - 1, mu) - y * poisson.sf(y, mu))))

        alto = 1
        while cubrir(alto) < meta:
            alto *= 2
        bajo = -1  # cubrir(alto) alcanza; bajo no alcanza (o es -1)
        while alto - bajo > 1:
            medio = (alto + bajo) // 2
            if cubrir(medio) >= meta:
                alto = medio
            else:
                bajo = medio
        ideal = alto
    elif dem["tipo"] == "tabla":
        tabla = sorted(zip(dem["valores"], dem["probabilidades"]))

        def cubrir(y):
            return min(1.0, fsum(p for v, p in tabla if v <= y))

        def sobran_faltan(y):
            return (fsum((y - v) * p for v, p in tabla if v < y),
                    fsum((v - y) * p for v, p in tabla if v > y))

        # El 0 siempre es candidato, aunque no esté en la tabla.
        ideal = next((y for y in [0, *(v for v, _ in tabla)] if cubrir(y) >= meta), tabla[-1][0])
    else:
        raise ValueError(f"tipo de demanda desconocido: {dem['tipo']!r}")

    compra = max(0, ideal - entrada["existencia"])
    nivel = entrada["existencia"] + compra
    sobran, faltan = sobran_faltan(nivel)
    return {
        "nivel_ideal": ideal,
        "compra": compra,
        "costo_esperado": co * sobran + cu * faltan,
        "probabilidad_de_cubrir": cubrir(nivel),
    }
