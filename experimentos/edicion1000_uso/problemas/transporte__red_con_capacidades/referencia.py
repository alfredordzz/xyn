def resolver(entrada):
    nodos = entrada["nodos"]
    n = len(nodos)
    origen, destino = n, n + 1
    # cada arista: [destino, capacidad restante, costo, posicion de la arista inversa]
    grafo = [[] for _ in range(n + 2)]

    def unir(de, a, capacidad, costo):
        grafo[de].append([a, capacidad, costo, len(grafo[a])])
        grafo[a].append([de, 0, -costo, len(grafo[de]) - 1])

    for i, saldo in enumerate(nodos):
        if saldo > 0:
            unir(origen, i, saldo, 0)
        elif saldo < 0:
            unir(i, destino, -saldo, 0)
    for tramo in entrada["tramos"]:
        if tramo["de"] != tramo["a"]:
            unir(tramo["de"], tramo["a"], tramo["capacidad"], tramo["costo"])

    entregado = costo_total = 0
    while True:
        # camino mas barato con capacidad libre (Bellman-Ford)
        costo = [None] * (n + 2)
        costo[origen] = 0
        llegada = [None] * (n + 2)
        cambio = True
        while cambio:
            cambio = False
            for u in range(n + 2):
                if costo[u] is None:
                    continue
                for k, (v, libre, c, _) in enumerate(grafo[u]):
                    if libre > 0 and (costo[v] is None or costo[u] + c < costo[v]):
                        costo[v] = costo[u] + c
                        llegada[v] = (u, k)
                        cambio = True
        if costo[destino] is None:
            break
        cantidad = None
        v = destino
        while v != origen:
            u, k = llegada[v]
            libre = grafo[u][k][1]
            cantidad = libre if cantidad is None else min(cantidad, libre)
            v = u
        v = destino
        while v != origen:
            u, k = llegada[v]
            arista = grafo[u][k]
            arista[1] -= cantidad
            grafo[v][arista[3]][1] += cantidad
            v = u
        entregado += cantidad
        costo_total += cantidad * costo[destino]
    pedido = -sum(s for s in nodos if s < 0)
    return {"entregado": entregado, "faltante": pedido - entregado, "costo": costo_total, "alcanza": entregado == pedido}
