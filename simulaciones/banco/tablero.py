"""La migración del Banco del Cerro, en pantalla. El banco y todos sus datos son inventados.

    python -m pip install streamlit plotly
    python -m streamlit run tablero.py

No necesita COBOL: compara contra lo que el programa original dejó en grabado.json.
"""
import difflib
import json
import re
from decimal import Decimal
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import banco
import genera
import prueba_banco as prueba

AQUI = Path(__file__).parent
AZUL, NARANJA, GRIS, VERDE, ROJO = "#338ced", "#e76624", "#8a8a8a", "#0aac23", "#eb6263"
# regla: (nombre corto, quién decide, párrafo de COBOL, función de Python)
FICHAS = {
    "traspaso_sin_regreso": ("Traspaso sin regreso", "Banco", ("MOVDIA", "2400-TRASPASO"), "aplica"),
    "saldo_se_desborda": ("Saldo que se desborda", "Banco", ("MOVDIA", "2200-DEPOSITO"), "abona"),
    "antiguedad_sin_signo": ("Antigüedad sin signo", "Banco y migración", ("CIERRE", "2000-INTERES"), "antiguedad"),
    "comision_7555": ("Comisión de 75.55", "Banco y Legal", ("CIERRE", "3000-COMISION"), "cierre_de_mes"),
    "totales_se_desbordan": ("Totales que se desbordan", "Contabilidad", ("CIERRE", "1100-PROCESA"), "cierre_de_mes"),
    "trunca_retencion": ("Retención cortada", "Fiscal", ("CIERRE", "2000-INTERES"), "cierre_de_mes"),
    "trunca_promedio": ("Promedio cortado", "Solo se copia", ("CIERRE", "1100-PROCESA"), "corta"),
    "redondea_mitad_arriba": ("Medio centavo hacia afuera", "Solo se copia", ("CIERRE", "2000-INTERES"), "redondea"),
}
SECCIONES = ["Resumen", "¿Y si lo arreglo?", "Una cuenta", "El código", "Decisiones"]


# ---------------------------------------------------------------- datos

@st.cache_data(show_spinner="Corriendo el mes en Python...")
def corre(semilla: int, reglas: tuple) -> list | None:
    return prueba.en_python(semilla, reglas)


@st.cache_data
def perdido(semilla: int, reglas: tuple) -> list:
    return [float(x) for x in prueba.perdido(semilla, reglas)]


@st.cache_data
def grabado() -> dict:
    return json.loads((AQUI / "grabado.json").read_text(encoding="utf-8"))


@st.cache_data
def movimientos(semilla: int) -> list[str]:
    """Los movimientos de cada día del mes."""
    dias = []
    prueba.mes(semilla, lambda m, v, f: (dias.append(v), banco.movimientos_del_dia(m, v, f))[1], lambda *a: (b"", ""))
    return dias


def pesos(x) -> str:
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def dibuja(fig: go.Figure, nombre: str, alto: int = 340) -> None:
    fig.update_layout(height=alto, margin=dict(l=0, r=10, t=10, b=0), separators=".,", hovermode="x unified", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    st.plotly_chart(fig, width="stretch", key=nombre, config={"displayModeBar": False})


def parrafo(programa: str, nombre: str) -> str:
    texto = (AQUI / "cobol" / f"{programa}.cbl").read_text(encoding="utf-8")
    return re.search(rf"^       {nombre}\.\n.*?(?=^       \d{{4}}-|\Z)", texto, re.S | re.M)[0]


def funcion(nombre: str) -> str:
    texto = (AQUI / "banco.py").read_text(encoding="utf-8")
    return re.search(rf"^def {nombre}\(.*?(?=^(?:def|class|@|# -)|\Z)", texto, re.S | re.M)[0].rstrip()


# ---------------------------------------------------------------- secciones

def resumen(semilla: int, viejo: list) -> None:
    original = grabado()[str(semilla)]
    iguales = [a == prueba.huella(b) for a, b in zip(original["huellas"], viejo, strict=True)]
    falta = perdido(semilla, tuple(banco.REGLAS))
    a, b, c, d = st.columns(4)
    a.metric("Archivos idénticos", f"{sum(iguales)} de {len(iguales)}", help="31 días y el cierre de mes. Se compara cada byte del archivo que escribió COBOL.")
    b.metric("Cuentas", f"{len(banco.lee_maestro(viejo[-1][0])):,}")
    c.metric("Reglas heredadas", len(banco.REGLAS))
    d.metric("Dinero que desaparece al mes", pesos(sum(falta)))
    if all(iguales):
        st.success("La versión en Python da exactamente lo mismo que la de COBOL, incluidos los errores.")
    else:
        st.error("Python ya no da lo mismo que COBOL. Revisa el último cambio.")

    st.subheader("El dinero que el banco viejo pierde", anchor=False)
    st.write("Lo que había, más los depósitos, menos los retiros, contra lo que queda al final de cada día. Debería ser cero.")
    acumulado = pd.Series(falta).cumsum()
    fig = go.Figure(go.Scatter(x=list(range(1, len(falta) + 1)), y=acumulado, mode="lines", line=dict(color=NARANJA, width=2, shape="hv"), fill="tozeroy",
                               fillcolor="rgba(231,102,36,.15)", hovertemplate="$%{y:,.2f}<extra></extra>"))
    fig.update_xaxes(title="Día de diciembre", dtick=5)
    fig.update_yaxes(tickprefix="$", tickformat=",.0f", rangemode="tozero")
    dibuja(fig, "perdido")

    st.subheader("El reporte del cierre, en los dos", anchor=False)
    encabezado = f"{'CUENTA':<9}{'PROMEDIO':>14}{'INTERES':>13}{'RETENCION':>13}{'COMISION':>10}{'SALDO':>14}"
    for pestana, texto in zip(st.tabs(["COBOL", "Python"]), (original["reporte"], viejo[-1][1])):
        lineas = texto.splitlines()
        pestana.code("\n".join([encabezado] + lineas[:8] + ["..."] + lineas[-4:]), language=None)


def y_si(semilla: int, viejo: list) -> None:
    st.write("Apaga una regla heredada y mira qué cambia contra el banco viejo. Cada interruptor es una decisión que alguien del banco tiene que tomar.")
    columnas = st.columns(2)
    puestas = []
    for i, r in enumerate(FICHAS):
        with columnas[i % 2].container(gap=None):
            if st.toggle(f"**{FICHAS[r][0]}**", value=True, key=f"regla-{r}"):
                puestas.append(r)
            st.caption(banco.REGLAS[r])
    reglas = tuple(puestas)
    nuevo = corre(semilla, reglas)
    if len(reglas) == len(FICHAS):
        st.info("Todas las reglas están puestas, así que los dos bancos son iguales. Apaga la primera para empezar.")
        return
    if nuevo is None:
        st.warning("El cierre se detuvo: el saldo de una cuenta ya no cabe en el archivo. El banco viejo seguía de largo y borraba el dinero. Detenerse es mejor, pero alguien tiene que ampliar el campo.")
        return
    cuantas, suma = prueba.diferencias(viejo, nuevo)
    falta = sum(perdido(semilla, reglas))
    a, b, c = st.columns(3)
    a.metric("Cuentas con otro saldo", cuantas)
    b.metric("Suma de las diferencias", pesos(suma), help="Sin signo: lo que sube y lo que baja se suman.")
    c.metric("Dinero que desaparece al mes", pesos(falta), pesos(baja) if (baja := falta - sum(perdido(semilla, tuple(banco.REGLAS)))) else None, delta_color="inverse")
    filas = [{"Cuenta": x.numero, "Tipo": {"A": "Ahorro", "C": "Cheques", "N": "Nómina"}[x.tipo], "Abierta": f"{x.apertura[4:]}/{x.apertura[2:4]}/{x.apertura[:2]}",
              "Banco viejo": float(x.saldo), "Con tus cambios": float(y.saldo), "Diferencia": float(y.saldo - x.saldo)}
             for x, y in zip(banco.lee_maestro(viejo[-1][0]), banco.lee_maestro(nuevo[-1][0])) if x.saldo != y.saldo]
    if filas:
        dinero = st.column_config.NumberColumn(format="dollar")
        tabla = pd.DataFrame(filas).sort_values("Diferencia", key=abs, ascending=False)
        st.dataframe(tabla, hide_index=True, width="stretch", column_config={k: dinero for k in ("Banco viejo", "Con tus cambios", "Diferencia")})
    else:
        st.write("Ningún saldo cambia en este banco. Prueba con los casos de frontera, o revisa el reporte aquí abajo.")
    cambios = [x for x in difflib.unified_diff(viejo[-1][1].splitlines(), nuevo[-1][1].splitlines(), "banco viejo", "con tus cambios", n=0, lineterm="") if not x.startswith("@@")]
    if cambios:
        with st.expander(f"Lo que cambia en el reporte del cierre ({sum(x[0] == '+' for x in cambios) - 1} líneas)"):
            st.code("\n".join(cambios), language="diff")


def una_cuenta(semilla: int, viejo: list) -> None:
    dias = movimientos(semilla)
    bien = corre(semilla, tuple(r for r in banco.REGLAS if r != "traspaso_sin_regreso"))
    lados = [{c.numero: c for c in reversed(banco.lee_maestro(m[-2][0]))} for m in (viejo, bien)]
    danadas = sorted((n for n in lados[0] if lados[0][n].saldo != lados[1][n].saldo), key=lambda n: -abs(lados[0][n].saldo - lados[1][n].saldo))
    numero = st.selectbox("Cuenta", danadas + [n for n in lados[0] if n not in set(danadas)], help="Primero, las que más dinero perdieron en traspasos.")
    serie = [[float(next(c.saldo for c in banco.lee_maestro(d[0]) if c.numero == numero)) for d in m[:-1]] for m in (viejo, bien)]
    fig = go.Figure()
    for y, nombre, estilo in ((serie[1], "Si los traspasos fallidos regresaran", dict(color=AZUL, dash="dot")), (serie[0], "Banco viejo", dict(color=NARANJA))):
        fig.add_scatter(x=list(range(1, len(y) + 1)), y=y, name=nombre, mode="lines", line=dict(width=2, shape="hv", **estilo), hovertemplate="$%{y:,.2f}")
    fig.update_xaxes(title="Día de diciembre", dtick=5)
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    dibuja(fig, "cuenta")
    filas = []
    for d, (texto, salida) in enumerate(zip(dias, viejo), 1):
        motivos = {r[:6]: r[31:].strip() for r in salida[1].splitlines()}
        for m in texto.splitlines():
            if numero in (m[6:14], m[26:34]):
                que = {"D": "Depósito", "R": "Retiro", "T": "Traspaso"}.get(m[14], "Tipo desconocido")
                if m[14] == "T":
                    que += f" a {m[26:34]}" if m[6:14] == numero else f" desde {m[6:14]}"
                motivo = motivos.get(m[:6], "")
                filas.append({"Día": d, "Movimiento": que, "Importe": float(Decimal(m[15:26]) / 100), "Resultado": "Salió y no llegó" if motivo == "DESTINO INVALIDO" else motivo.capitalize() or "Aplicado"})
    st.dataframe(pd.DataFrame(filas, columns=["Día", "Movimiento", "Importe", "Resultado"]), hide_index=True, width="stretch", column_config={"Importe": st.column_config.NumberColumn(format="dollar")})


def codigo() -> None:
    regla = st.selectbox("Regla", list(FICHAS), format_func=lambda r: FICHAS[r][0])
    _, _, (programa, nombre), python = FICHAS[regla]
    st.write(f"{banco.REGLAS[regla]}.")
    iz, de = st.columns(2)
    iz.caption(f"COBOL, {programa}, párrafo {nombre}")
    iz.code(parrafo(programa, nombre), language="cobol", line_numbers=True)
    de.caption(f"Python, banco.py, función {python}")
    de.code(funcion(python), language="python", line_numbers=True)


def decisiones() -> None:
    st.write("Lo que el banco tiene que decidir antes de apagar el sistema viejo. Escribe tu recomendación y por qué. **Descárgala antes de cerrar la pestaña del navegador:** no se guarda sola.")
    tabla = pd.DataFrame([{"Regla": n, "Qué pasa": banco.REGLAS[r], "Quién decide": q, "Tu recomendación": "Sin decidir", "Por qué": ""} for r, (n, q, *_) in FICHAS.items()])
    if "decisiones" not in st.session_state:   # al cambiar de sección, Streamlit olvida la tabla; aquí se recupera
        st.session_state["base"] = st.session_state.get("hecha", tabla)
    hecha = st.session_state["hecha"] = st.data_editor(st.session_state["base"], hide_index=True, width="stretch", disabled=["Regla", "Qué pasa", "Quién decide"], key="decisiones",
                           column_config={"Tu recomendación": st.column_config.SelectboxColumn(options=["Sin decidir", "Conservar", "Corregir al migrar", "Corregir después"]), "Por qué": st.column_config.TextColumn(width="large")})
    listas = int((hecha["Tu recomendación"] != "Sin decidir").sum())
    st.progress(listas / len(hecha), f"{listas} de {len(hecha)} decididas")
    st.download_button("Descargar", hecha.to_csv(index=False).encode("utf-8-sig"), "decisiones.csv", "text/csv")


def principal() -> None:
    st.set_page_config(page_title="De COBOL a Python", page_icon="🏦", layout="wide")
    st.title("Banco del Cerro: de COBOL a Python", anchor=False)
    st.caption("Banco ficticio. Las cuentas y los movimientos son inventados.")
    a, b = st.columns([3, 1], vertical_alignment="bottom")
    seccion = a.segmented_control("Sección", SECCIONES, default=SECCIONES[0], label_visibility="collapsed") or SECCIONES[0]
    semilla = b.selectbox("Datos", [s for s in prueba.GRABADOS if s >= 0] + [-1], format_func=lambda s: "Casos de frontera" if s < 0 else f"Banco al azar {s + 1}")
    viejo = corre(semilla, tuple(banco.REGLAS))
    if seccion == "Resumen":
        resumen(semilla, viejo)
    elif seccion == "¿Y si lo arreglo?":
        y_si(semilla, viejo)
    elif seccion == "Una cuenta":
        una_cuenta(semilla, viejo)
    elif seccion == "El código":
        codigo()
    else:
        decisiones()


if __name__ == "__main__":
    principal()
