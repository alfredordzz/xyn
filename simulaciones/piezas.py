"""Lo que comparten las pantallas de las simulaciones."""
import json
import re
from datetime import date
from pathlib import Path
from textwrap import dedent

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

AQUI = Path(__file__).parent
AZUL, NARANJA, GRIS, VERDE, ROJO = "#338ced", "#e76624", "#8a8a8a", "#0aac23", "#eb6263"
OPCIONES = ["Conservar", "Corregir al migrar", "Corregir después"]
dinero = lambda **k: st.column_config.NumberColumn(format="dollar", **k)


def pesos(x: float) -> str:
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def dibuja(fig: go.Figure, nombre: str, alto: int = 320, **mas) -> None:
    fig.update_layout(**{**dict(height=alto, margin=dict(l=0, r=10, t=10, b=0), separators=".,", hovermode="x unified", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0)), **mas})
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


def cuadros(iguales: list[bool], nombres: list[str], viejo: str, nuevo: str) -> None:
    """Un cuadro por archivo comparado."""
    if all(iguales):
        st.success(f"**{len(iguales)} de {len(iguales)} archivos idénticos.** {nuevo} da exactamente lo mismo que {viejo}, incluidos los errores.")
    else:
        st.error(f"**{iguales.count(False)} archivos distintos.** {nuevo} ya no da lo mismo que {viejo}. Revisa el último cambio.")
    st.html('<div style="display:flex;flex-wrap:wrap;gap:4px">' + "".join(
        f'<div title="{n}: {"idéntico" if ok else "distinto"}" style="width:30px;height:30px;border-radius:5px;background:{VERDE if ok else ROJO};color:#fff;font:600 13px sans-serif;display:flex;align-items:center;justify-content:center">{"✓" if ok else "✗"}</div>'
        for ok, n in zip(iguales, nombres)) + "</div>")
    st.caption(f"Un cuadro por archivo, de {nombres[0].lower()} a {nombres[-1].lower()}. Se compara cada byte.")


def codigo(regla: str, viejo: tuple, nuevo: tuple) -> None:
    """Las líneas que causan la regla y, aparte, el código completo. Cada lado es (título, lenguaje, código, pistas)."""
    for col, (titulo, lenguaje, texto, pistas) in zip(st.columns(2), (viejo, nuevo)):
        with col:
            st.caption(titulo)
            clave = [linea for linea in texto.splitlines() if any(p in linea for p in pistas)]
            st.code(dedent("\n".join(clave)), language=lenguaje, wrap_lines=True)
            with st.expander("Ver completo"):
                st.code(texto, language=lenguaje, wrap_lines=True)


def pedazo(texto: str, desde: str, hasta: str) -> str:
    return re.search(rf"^{desde}.*?(?=^(?:{hasta})|\Z)", texto, re.S | re.M)[0].rstrip()


def decisiones(clave: str, empresa: str, reglas: dict[str, tuple[str, str, str]]) -> None:
    """Lo que hay que preguntarle al cliente. Se guarda en mis_decisiones_*.json, que Git ignora."""
    archivo = AQUI / f"mis_decisiones_{clave}.json"
    try:
        guardado = json.loads(archivo.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        guardado = {}
    st.write("Lo que el cliente tiene que decidir antes de apagar el sistema viejo. Escribe tu recomendación con tus palabras: **se guarda sola** en tu computadora.")
    for r, (nombre, que, quien) in reglas.items():
        antes = guardado.get(r, {})
        with st.container(border=True):
            a, b = st.columns([2, 3])
            a.markdown(f"**{nombre}**")
            a.caption(f"{que}. Decide: {quien}.")
            eleccion = b.segmented_control("Tu recomendación", OPCIONES, default=antes.get("eleccion") if antes.get("eleccion") in OPCIONES else None, key=f"{clave}-{r}-que")
            razon = b.text_area("Por qué", antes.get("razon", ""), key=f"{clave}-{r}-razon", height=68, placeholder="¿A quién afecta? ¿Qué pasa si no se hace?")
        guardado[r] = {"eleccion": eleccion, "razon": razon.strip()}
    archivo.write_text(json.dumps(guardado, ensure_ascii=False, indent=1), encoding="utf-8")
    listas = [r for r in reglas if guardado[r]["eleccion"] and guardado[r]["razon"]]
    st.progress(len(listas) / len(reglas), f"{len(listas)} de {len(reglas)} con recomendación y razón")
    carta = [f"# {empresa}: decisiones antes de migrar", "", f"{date.today():%d/%m/%Y}", ""]
    for r in listas:
        carta += [f"## {reglas[r][0]}", "", f"**Qué pasa hoy.** {reglas[r][1]}.", "", f"**Recomendación: {guardado[r]['eleccion'].lower()}.** {guardado[r]['razon']}", "", f"Decide: {reglas[r][2]}.", ""]
    faltan = [reglas[r][0] for r in reglas if r not in listas]
    if faltan:
        carta += ["## Falta por decidir", ""] + [f"- {n}" for n in faltan]
    st.download_button("Descargar la carta para el cliente", "\n".join(carta), f"decisiones_{clave}.md", "text/markdown", disabled=not listas)


def tabla(filas: list[dict], **columnas) -> None:
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch", column_config=columnas)
