def resolver(entrada: dict) -> dict:
    rutas = [[(o["maquina"], o["duracion"]) for o in r] for r in entrada["trabajos"] if r]
    maquinas = sorted({m for r in rutas for m, _ in r})
    pos = {m: k for k, m in enumerate(maquinas)}
    rutas = [[(pos[m], d) for m, d in r] for r in rutas]
    nm, nj = len(maquinas), len(rutas)
    carga = [0] * nm
    for r in rutas:
        for m, d in r:
            carga[m] += d

    # Se agregan operaciones una por una, cada una lo antes posible tras lo ya puesto.
    # Por avance de los trabajos se guardan solo los estados (libre de cada trabajo,
    # libre de cada maquina, fin) que ningun otro mejora en todo.
    capa = {(0,) * nj: [(0,) * (nj + nm + 1)]}
    for _ in range(sum(map(len, rutas))):
        nueva = {}
        for avance, estados in capa.items():
            for j, k in enumerate(avance):
                if k == len(rutas[j]):
                    continue
                m, d = rutas[j][k]
                av = avance[:j] + (k + 1,) + avance[j + 1:]
                usa = {rutas[i][q][0] for i in range(nj) for q in range(av[i], len(rutas[i]))}
                destino = nueva.setdefault(av, set())
                for e in estados:
                    fin = max(e[j], e[nj + m]) + d
                    s = list(e)
                    s[j] = fin if av[j] < len(rutas[j]) else 0
                    s[nj + m] = fin
                    for q in range(nm):
                        if q not in usa:
                            s[nj + q] = 0  # ya no estorba a nadie
                    s[-1] = max(e[-1], fin)
                    destino.add(tuple(s))
        capa = {av: _frente(es) for av, es in nueva.items()}
    tiempo = min(e[-1] for es in capa.values() for e in es)
    return {"tiempo_minimo": tiempo, "carga_maxima": max(carga, default=0),
            "cumple": tiempo <= entrada["fecha_limite"]}


def _frente(estados):
    frente = []
    for e in sorted(estados):  # quien domina va antes en orden lexicografico
        if not any(all(a <= b for a, b in zip(f, e)) for f in frente):
            frente.append(e)
    return frente
