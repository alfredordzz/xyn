from hypothesis import given, settings, strategies as st

from plan import exacto, resolver

n_, dinero = st.integers, st.integers(0, 80).map(lambda x: x / 4)
fijo = st.fixed_dictionaries


@st.composite
def entradas(d):
    n = d(n_(1, 4))
    semanal = lambda x: st.lists(x, min_size=n, max_size=n)
    varios = lambda s, letra, a=0, b=2: [{"nombre": f"{letra}{i}", **x} for i, x in enumerate(d(st.lists(fijo(s), min_size=a, max_size=b)))]
    productos = varios({"inventario": n_(0, 20), "demanda": semanal(n_(0, 20)), "maximo": n_(0, 25), "costo_mantener": dinero, "costo_tarde": dinero}, "P", 1)
    centros = varios({"horas": semanal(st.none() | n_(0, 40)), "extra": n_(0, 10), "costo_extra": dinero}, "C")
    componentes = varios({"inventario": n_(0, 40), "seguridad": n_(0, 10), "lote": n_(1, 20), "plazo": n_(0, 3), "rendimiento": st.sampled_from([1, 0.9, 0.75, 0.5]), "recibos": semanal(n_(0, 20))}, "K", 0, 3)
    orden = [x["nombre"] for x in productos + componentes]
    de = lambda xs: st.sampled_from([x["nombre"] for x in xs])
    lista = lambda s, *hay: d(st.lists(fijo(s), max_size=4)) if all(hay) else []
    return {
        "semanas": n, "productos": productos, "centros": centros, "componentes": componentes,
        "rutas": lista({"articulo": st.sampled_from(orden), "centro": de(centros), "por_pieza": n_(0, 8).map(lambda x: x / 4), "preparar": n_(0, 4)}, centros) if centros else [],
        "estructura": [s for s in lista({"padre": st.sampled_from(orden), "hijo": de(componentes), "cantidad": n_(1, 3)}, componentes) if orden.index(s["padre"]) < orden.index(s["hijo"])] if componentes else [],
        "ofertas": lista({"componente": de(componentes), "proveedor": st.sampled_from("ABC"), "cargo": dinero, "precio": dinero, "minimo": n_(0, 50)}, componentes) if componentes else [],
        "pedidos": lista({"folio": n_(1, 99), "producto": de(productos), "piezas": n_(0, 25), "semana": n_(1, n), "por_tarima": n_(1, 10)}, True),
        "camiones": d(n_(0, 3)), "tarimas_por_camion": d(n_(1, 5)),
    }


@settings(max_examples=400, deadline=None)
@given(entradas())
def test_plan(entrada):
    e, r = exacto(entrada), resolver(entrada)
    T, x = range(e["semanas"]), r["producir"]
    lanza = x | {c["nombre"]: c["lanzar"] for c in r["materiales"]}
    horas = lambda rutas, t: sum(q["por_pieza"] * lanza[q["articulo"]][t] + q["preparar"] * (lanza[q["articulo"]][t] > 0) for q in rutas)
    assert all(0 <= k <= p["maximo"] for p in e["productos"] for k in x[p["nombre"]])
    assert all(horas([q for q in e["rutas"] if q["centro"] == c["nombre"] and q["articulo"] in x], t) <= (c["horas"][t] or 0) + c["extra"] for c in e["centros"] for t in T)
    nada = [(p, p["inventario"] - sum(p["demanda"][:t + 1])) for p in e["productos"] for t in T]
    assert r["costo_plan"] <= sum(p["costo_mantener"] * max(0, q) + p["costo_tarde"] * max(0, -q) for p, q in nada) + 1e-6
    for c, k in zip(e["componentes"], r["materiales"]):
        pide = sum(s["cantidad"] * sum(lanza[s["padre"]]) for s in e["estructura"] if s["hijo"] == c["nombre"])
        assert k["cierre"][-1] == c["inventario"] + sum(c["recibos"]) + sum(k["recibir"]) - pide
        assert min(k["cierre"]) >= c["seguridad"] and all(q % c["lote"] == 0 for q in k["recibir"])
        assert sum(k["lanzar"]) * c["rendimiento"] >= sum(k["recibir"])
    assert sum(sum(c["carga"]) for c in r["cargas"]) == sum(horas(e["rutas"], t) for t in T)
    for c in r["compras"]:
        assert all(c["costo"] <= o["cargo"] + o["precio"] * max(o["minimo"], sum(lanza[c["componente"]])) for o in e["ofertas"] if o["componente"] == c["componente"])
    salen = [(q, s["semana"]) for q, s in zip(e["pedidos"], r["embarques"]) if s["semana"]]
    assert all(s >= q["semana"] for q, s in salen)
    assert all(sum(q["piezas"] for q, s in salen if q["producto"] == p["nombre"] and s <= t + 1) <= p["inventario"] + sum(x[p["nombre"]][:t + 1]) for p in e["productos"] for t in T)
    assert all(sum(-(-q["piezas"] // q["por_tarima"]) for q, s in salen if s == t + 1) <= e["camiones"] * e["tarimas_por_camion"] for t in T)
    assert not r["firme"] or not any(c["vencido"] for c in r["materiales"]) and not any(None in c["horas"] for c in e["centros"]) and all(s["semana"] == q["semana"] for q, s in zip(e["pedidos"], r["embarques"]))
