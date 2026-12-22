import math


def resolver(entrada):
    demanda = entrada["demanda"]
    sobrante = entrada["costo_sobrante"]
    faltante = entrada["costo_faltante"]
    if demanda["tipo"] == "poisson":
        media = demanda["media"]
        limite = int(media + 20 * math.sqrt(media) + 60)
        prob = {}
        p = math.exp(-media)
        for d in range(limite):
            prob[d] = p
            p = p * media / (d + 1)
    else:
        prob = dict(zip(demanda["valores"], demanda["probabilidades"]))

    razon = faltante / (faltante + sobrante)

    def cubrir(nivel):
        return sum(p for d, p in prob.items() if d <= nivel)

    ideal = 0
    while cubrir(ideal) < razon - 1e-9:
        ideal += 1
    compra = max(0, ideal - entrada["existencia"])
    nivel = entrada["existencia"] + compra
    costo = sum(p * (sobrante * max(0, nivel - d) + faltante * max(0, d - nivel)) for d, p in prob.items())
    return {
        "nivel_ideal": ideal,
        "compra": compra,
        "costo_esperado": costo,
        "probabilidad_de_cubrir": min(1.0, cubrir(nivel)),
    }
