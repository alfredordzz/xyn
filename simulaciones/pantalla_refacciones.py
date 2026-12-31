"""Refacciones El Pino: de BASIC a TypeScript. Todo sale de refacciones/grabado.json; no necesita BASIC ni Node."""
import difflib
import json
import re

import plotly.graph_objects as go
import streamlit as st
from piezas import AQUI, AZUL, NARANJA, cambia, codigo, decisiones, dibuja, dinero, lineas, pedazo, pesos, portada, saca, tabla

CARPETA = AQUI / "refacciones"
# regla: nombre, quién decide, (desde qué línea, hasta cuál, líneas clave), (líneas clave en TypeScript)
FICHAS = {
    "descuento_pegado": ("Descuento pegado", "Dirección y Ventas", (300, 390, ["D=5", "D=10", "340"]), ["descuento = "]),
    "entero_desbordado": ("Existencia que no cabe", "Almacén", (400, 440, ["420"]), ["32767", "RangeError"]),
    "fechas_como_texto": ("Fechas como texto", "Almacén", (700, 730, ["720"]), ["orden"]),
    "cajas_redondeadas": ("Cajas redondeadas", "Compras", (600, 660, ["630", "640"]), ["cajas"]),
    "siete_digitos": ("Siete dígitos", "Contabilidad", (300, 390, ["370"]), ["total(", "const total"]),
}
VENTA = re.compile(r"^(.{8}) ([ \d]{5}) ([ \d,.]{10}) ([ \d,.]{10})$")
numero = lambda t: float(t.replace(",", ""))


@st.cache_data
def datos() -> dict:
    return json.loads((CARPETA / "grabado.json").read_text(encoding="utf-8"))


def lee(reporte: str) -> dict:
    """El reporte de una semana, en partes."""
    r = {"ventas": [], "pedir": {}, "parado": {}}
    for x in reporte.splitlines():
        if m := VENTA.match(x):
            r["ventas"].append((m[1].strip(), int(m[2]), numero(m[3]), numero(m[4])))
        elif x.startswith("PEDIR"):
            r["pedir"][x[6:14].strip()] = int(x[15:20])
        elif x.startswith("PARADO"):
            r["parado"][x[7:15].strip()] = x[16:]
        elif x.startswith("VENTAS"):
            r["total"] = numero(x[6:])
    return r


def piezas_perdidas(e: dict) -> list[dict]:
    """Las entradas que BASIC no sumó: lo que entró, menos lo vendido, contra lo que cambió la existencia."""
    filas, antes = [], e["inicial"]
    for s, (movs, corte, ahora) in enumerate(zip(e["movimientos"], e["basic"], e["existencias"])):
        entra: dict[str, int] = {}
        for t, clave, q, _ in (m.split(",") for m in movs):
            if t == "E":
                entra[clave] = entra.get(clave, 0) + int(q)
        sale: dict[str, int] = {}
        for clave, q, *_ in lee(corte["reporte"])["ventas"]:
            sale[clave] = sale.get(clave, 0) + q
        vistas = set()
        for p, a, b in zip(e["productos"], antes, ahora):
            if p["clave"] not in vistas and (falta := a + entra.get(p["clave"], 0) - sale.get(p["clave"], 0) - b):
                filas.append({"Semana": s + 1, "Clave": p["clave"], "Producto": p["nombre"], "Piezas que no se sumaron": falta})
            vistas.add(p["clave"])
        antes = ahora
    return filas


def efecto(e: dict, regla: str) -> tuple[str, str, list[float], list[dict]]:
    """Lo que cuesta cada regla: la cifra, qué significa, su valor por semana y el detalle."""
    viejos = [lee(c["reporte"]) for c in e["basic"]]
    if regla == "entero_desbordado":
        filas = piezas_perdidas(e)
        serie = [sum(f["Piezas que no se sumaron"] for f in filas if f["Semana"] == s) for s in range(1, len(viejos) + 1)]
        return f"{sum(serie):,}", "piezas que entraron al almacén y el sistema no sumó", serie, filas
    nuevos = [lee(x) for x in e["sin"][regla]]
    filas, serie = [], []
    for s, (v, n) in enumerate(zip(viejos, nuevos), 1):
        if regla == "descuento_pegado":
            f = [{"Semana": s, "Clave": a[0], "Piezas": a[1], "Se cobró": a[2], "Se debió cobrar": b[2], "Regalado": round(b[2] - a[2], 2)} for a, b in zip(v["ventas"], n["ventas"]) if a[2] != b[2]]
            serie.append(sum(x["Regalado"] for x in f))
        elif regla == "fechas_como_texto":
            f = [{"Semana": s, "Clave": k, "Último movimiento": (v["parado"].get(k) or n["parado"][k]), "Error": "Dice parado y sí se movió" if k in v["parado"] else "Lleva meses parado y no lo dice"} for k in sorted(v["parado"].keys() ^ n["parado"].keys())]
            serie.append(len(f))
        elif regla == "cajas_redondeadas":
            f = [{"Semana": s, "Clave": k, "Cajas que pide": q, "Cajas que hacen falta": n["pedir"][k]} for k, q in v["pedir"].items() if q != n["pedir"][k]]
            serie.append(len(f))
        else:
            real = round(sum(x[2] for x in v["ventas"]), 2)
            f = [{"Semana": s, "El reporte dice": v["total"], "La suma de las ventas": real, "Diferencia": round(v["total"] - real, 2)}]
            serie.append(abs(f[0]["Diferencia"]))
        filas += f
    total = sum(serie)
    return {
        "descuento_pegado": (pesos(total), "en descuentos que no tocaban", serie, sorted(filas, key=lambda x: -x.get("Regalado", 0))),
        "fechas_como_texto": (f"{total:.0f}", "avisos equivocados de producto parado", serie, filas),
        "cajas_redondeadas": (f"{total:.0f}", "pedidos que se quedaron cortos", serie, filas),
        "siete_digitos": (pesos(total), "de diferencia entre el total y la suma de sus ventas", serie, filas),
    }[regla]


def reglas(e: dict, semanas: list[str], textos: dict) -> None:
    st.write("Lo que cuesta cada regla heredada en ocho semanas. Escoge una para ver dónde.")
    columnas = st.columns(len(FICHAS))
    for col, r in zip(columnas, FICHAS):
        cifra, que, *_ = efecto(e, r)
        with col.container(border=True, height="stretch"):
            st.metric(FICHAS[r][0], cifra)
            st.caption(que)
    regla = st.segmented_control("Regla", list(FICHAS), default="descuento_pegado", format_func=lambda r: FICHAS[r][0], label_visibility="collapsed", key="regla-pino") or "descuento_pegado"
    st.write(f"{textos[regla]}.")
    cifra, que, serie, filas = efecto(e, regla)
    if isinstance(e["sin"][regla], str):
        st.warning(f"Si se quita esta regla, el corte se detiene: {e['sin'][regla]}. Es mejor que perder piezas en silencio, pero alguien tiene que ampliar el campo.")
    if not any(serie):
        st.info("Con estos datos no pasa. Prueba con otra empresa.")
        return
    es_dinero = regla in ("descuento_pegado", "siete_digitos")
    fig = go.Figure(go.Bar(x=[f"{i}: {s[3:5]}/{s[:2]}" for i, s in enumerate(semanas, 1)], y=serie, marker=dict(color=NARANJA, cornerradius=4), hovertemplate=("$%{y:,.2f}" if es_dinero else "%{y:,.0f}") + "<extra></extra>"))
    fig.update_xaxes(title="Semana y fecha del corte")
    fig.update_yaxes(tickprefix="$" if es_dinero else "", tickformat=",.2f" if regla == "siete_digitos" else ",.0f", rangemode="tozero")
    dibuja(fig, "regla", 260, bargap=0.4)
    tabla(filas, **{k: dinero() for k in ("Se cobró", "Se debió cobrar", "Regalado", "El reporte dice", "La suma de las ventas", "Diferencia")})
    if not isinstance(e["sin"][regla], str):
        with st.expander("Lo que cambia en el último reporte"):
            cambios = [x for x in difflib.unified_diff(e["basic"][-1]["reporte"].splitlines(), e["sin"][regla][-1].splitlines(), "BASIC", "corregido", n=0, lineterm="") if not x.startswith("@@")]
            st.code("\n".join(cambios) or "Nada", language="diff")


def una_pieza(e: dict, semanas: list[str]) -> None:
    perdidas = {f["Clave"]: 0 for f in piezas_perdidas(e)}
    claves = list(dict.fromkeys(p["clave"] for p in e["productos"]))
    nombres = {p["clave"]: p["nombre"] for p in reversed(e["productos"])}
    clave = st.selectbox("Producto", list(perdidas) + [c for c in claves if c not in perdidas], format_func=lambda c: f"{c}, {nombres[c].capitalize()}", help="Primero, los que perdieron piezas.")
    i = claves.index(clave) if len(claves) == len(e["productos"]) else next(k for k, p in enumerate(e["productos"]) if p["clave"] == clave)
    sistema = [x[i] for x in e["existencias"]]
    faltan = [sum(f["Piezas que no se sumaron"] for f in piezas_perdidas(e) if f["Clave"] == clave and f["Semana"] <= s) for s in range(1, len(sistema) + 1)]
    x = [f"Semana {s}" for s in range(1, len(sistema) + 1)]
    fig = go.Figure()
    if any(faltan):
        fig.add_scatter(x=x, y=[a + b for a, b in zip(sistema, faltan)], name="Lo que hay en el almacén", mode="lines+markers", line=dict(color=AZUL, width=2, dash="dot"), hovertemplate="%{y:,.0f}")
    fig.add_scatter(x=x, y=sistema, name="Lo que dice el sistema", mode="lines+markers", line=dict(color=NARANJA, width=2), hovertemplate="%{y:,.0f}")
    fig.update_yaxes(tickformat=",.0f", rangemode="tozero", title="Piezas")
    dibuja(fig, "pieza")
    if any(faltan):
        st.write(f"Al final hay **{faltan[-1]:,} piezas** en el almacén que el sistema no ve.")
    filas = []
    for s, movs in enumerate(e["movimientos"], 1):
        for t, c, q, costo in (m.split(",") for m in movs):
            if c[:8] == clave:
                filas.append({"Semana": s, "Movimiento": "Entrada" if t == "E" else "Venta", "Piezas": int(q), "Costo por pieza": float(costo) if t == "E" else None})
    tabla(filas, **{"Costo por pieza": dinero()})


def el_codigo(textos: dict) -> None:
    regla = st.selectbox("Regla", list(FICHAS), format_func=lambda r: FICHAS[r][0], key="codigo-pino")
    st.write(f"{textos[regla]}.")
    _, _, (desde, hasta, viejas), nuevas = FICHAS[regla]
    basic = "\n".join(x for x in (CARPETA / "basic" / "CORTE.BAS").read_text(encoding="latin-1").splitlines() if x and desde <= int(x.split()[0]) <= hasta)
    ts = pedazo((CARPETA / "corte.ts").read_text(encoding="utf-8"), "export function corte", "NUNCA")
    codigo(regla, (f"BASIC: líneas {desde} a {hasta}", "basic", basic, viejas), ("TypeScript: corte", "typescript", ts, nuevas))


def diferencias() -> list[tuple[str, str, str, str]]:
    basic = (CARPETA / "basic" / "CORTE.BAS").read_text(encoding="latin-1")
    ts = (CARPETA / "corte.ts").read_text(encoding="utf-8")
    e = datos()["empresas"]["0"]
    return [
        ("El descuento", f"Antes nadie lo borraba y le tocaba también al siguiente cliente: {efecto(e, 'descuento_pegado')[0]} en ocho semanas. Ahora empieza en cero en cada venta.",
         saca(basic, ["320 IF", "330 IF"]), cambia(saca(ts, ['has("descuento_pegado")', "cantidad >= 10", "cantidad >= 50"]), 'if (!reglas.has("descuento_pegado")) ', "")),
        ("Cuando algo falla", f"Antes el programa tapaba el error y seguía: {efecto(e, 'entero_desbordado')[0]} piezas entraron al almacén y no al sistema. Ahora se detiene y dice qué pasó.",
         saca(basic, ["ON ERROR GOTO", "RESUME NEXT"]), cambia(saca(ts, ["throw new RangeError"]), 'else if (!reglas.has("entero_desbordado")) ', "")),
        ("Las fechas", "Antes se comparaban como texto, empezando por el mes, y en enero lo recién vendido salía como parado. Ahora va primero el año.",
         saca(basic, ["720 IF"]), cambia(saca(ts, ["const orden ="]).split(" // ")[0], 'reglas.has("fechas_como_texto") ? (f: string) => f : ', "")),
        ("El orden de las cosas", "Antes el programa saltaba de una línea a otra. Ahora cada movimiento se lee de arriba abajo.",
         saca(basic, ["210 IF", "220 INPUT", "280 IF", "390 GOTO"]), saca(ts, ["for (const linea of movimientos", "const [tipo, texto"])),
    ]


def principal() -> None:
    e = datos()["empresas"]["0"]
    iguales = sum(a["huella"] == b for a, b in zip(e["basic"], e["typescript"], strict=True))
    antes, ahora = lineas(CARPETA / "basic" / "CORTE.BAS"), lineas(CARPETA / "corte.ts")
    portada("Una refaccionaria que pasa de BASIC a TypeScript: primero idéntica, después corregida.",
            [(f"{iguales} de {len(e['basic'])}", "Semanas idénticas"), (f"{antes} → {ahora}", "Líneas de código"), (str(len(FICHAS)), "Errores que traía")], "BASIC", "TypeScript", diferencias())


def mas(cual: str) -> None:
    d = datos()
    if cual == "Decisiones":
        return decisiones("refacciones", "Refacciones El Pino", {r: (f[0], d["reglas"][r], f[1]) for r, f in FICHAS.items()})
    if cual == "El código":
        return el_codigo(d["reglas"])
    e = d["empresas"][st.selectbox("Datos", ["0", "1", "2", "-1"], format_func=lambda s: "Casos de frontera" if s == "-1" else f"Empresa al azar {int(s) + 1}", key="datos-pino")]
    if cual == "Los errores":
        reglas(e, d["semanas"], d["reglas"])
    else:
        una_pieza(e, d["semanas"])
