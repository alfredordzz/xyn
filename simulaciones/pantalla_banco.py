"""Banco del Cerro: de COBOL a Python."""
import difflib
import json
import sys
from decimal import Decimal

import plotly.graph_objects as go
import streamlit as st
from piezas import AQUI, AZUL, NARANJA, cambia, codigo, decisiones, dibuja, dinero, lineas, pedazo, pesos, portada, saca, tabla

CARPETA = AQUI / "banco"
sys.path.insert(0, str(CARPETA))
import banco  # noqa: E402
import prueba_banco as prueba  # noqa: E402

TODAS = tuple(banco.REGLAS)
# regla: nombre, quién decide, (programa, párrafo, líneas clave), (función, líneas clave)
FICHAS = {
    "traspaso_sin_regreso": ("Traspaso sin regreso", "Banco", ("MOVDIA", "2400-TRASPASO", ["SUBTRACT", "WS-POS = 0", "DESTINO"]), ("aplica", ["c.saldo -=", "if invalido", '"DESTINO INVALIDO"'])),
    "saldo_se_desborda": ("Saldo que se desborda", "Banco", ("MOVDIA", "2200-DEPOSITO", ["ADD"]), ("abona", ["corta", "TOPE", "return False"])),
    "antiguedad_sin_signo": ("Antigüedad sin signo", "Banco y quien migra", ("CIERRE", "2000-INTERES", ["ANTIGUEDAD", "0.25"]), ("antiguedad", ["return", "if"])),
    "comision_7555": ("Comisión de 75.55", "Banco y Legal", ("CIERRE", "3000-COMISION", ["75."]), ("cierre_de_mes", ["75.55"])),
    "totales_se_desbordan": ("Totales que se desbordan", "Contabilidad", ("CIERRE", "1100-PROCESA", ["TO WS-TOT"]), ("cierre_de_mes", ["suma = ", "suma(t."])),
    "trunca_retencion": ("Retención cortada", "Fiscal", ("CIERRE", "2000-INTERES", ["RETENCION"]), ("cierre_de_mes", ["retencion = fino"])),
    "trunca_promedio": ("Promedio cortado", "Nadie: solo se copia", ("CIERRE", "1100-PROCESA", ["WS-PROMEDIO ="]), ("corta", ["ROUND_DOWN", "return"])),
    "redondea_mitad_arriba": ("Medio centavo hacia afuera", "Nadie: solo se copia", ("CIERRE", "2000-INTERES", ["ROUNDED", "WS-PROMEDIO *"]), ("redondea", ["return"])),
}


@st.cache_data(show_spinner="Corriendo el mes en Python...")
def corre(semilla: int, reglas: tuple) -> list | None:
    return prueba.en_python(semilla, reglas)


@st.cache_data
def perdido(semilla: int, reglas: tuple) -> list[float]:
    return [float(x) for x in prueba.perdido(semilla, reglas)]


@st.cache_data(show_spinner="Quitando cada regla...")
def impactos(semilla: int) -> dict:
    """Cuentas y pesos que cambian al quitar cada regla. None si el cierre se detiene."""
    viejo = corre(semilla, TODAS)
    nuevos = {r: corre(semilla, tuple(x for x in TODAS if x != r)) for r in FICHAS}
    return {r: None if n is None else (*map(float, prueba.diferencias(viejo, n)), viejo[-1][1] != n[-1][1]) for r, n in nuevos.items()}


@st.cache_data
def grabado() -> dict:
    return json.loads((CARPETA / "grabado.json").read_text(encoding="utf-8"))


@st.cache_data
def movimientos(semilla: int) -> list[str]:
    dias = []
    prueba.mes(semilla, lambda m, v, f: (dias.append(v), banco.movimientos_del_dia(m, v, f))[1], lambda *a: (b"", ""))
    return dias


def y_si(semilla: int, viejo: list) -> None:
    st.write("Cada regla heredada, y qué pasaría **si se corrige solo esa**. Apaga una o varias para ver el resultado juntas.")
    puestas, efecto = [], impactos(semilla)
    columnas = st.columns(2)
    for i, (r, (nombre, *_)) in enumerate(FICHAS.items()):
        with columnas[i % 2].container(border=True, gap="small"):
            if st.toggle(f"**{nombre}**", value=True, key=f"regla-{r}"):
                puestas.append(r)
            st.caption(banco.REGLAS[r])
            if efecto[r] is None:
                st.badge("El cierre se detiene", color="orange")
            elif efecto[r][0]:
                st.badge(f"{efecto[r][0]:.0f} {'cuenta' if efecto[r][0] == 1 else 'cuentas'}, {pesos(efecto[r][1])}".replace("$", "\\$"), color="red" if efecto[r][1] > 100 else "gray")
            else:
                st.badge("Solo cambia el reporte" if efecto[r][2] else "Sin efecto con estos datos", color="gray")
    if len(puestas) == len(FICHAS):
        st.info("Todas las reglas están puestas: los dos bancos son iguales. Apaga una para empezar.")
        return
    reglas = tuple(puestas)
    nuevo = corre(semilla, reglas)
    st.subheader("Con tus cambios", anchor=False)
    if nuevo is None:
        st.warning("El cierre se detuvo: el saldo de una cuenta ya no cabe en el archivo. El banco viejo seguía de largo y borraba el dinero. Detenerse es mejor, pero alguien tiene que ampliar el campo.")
        return
    cuantas, suma = prueba.diferencias(viejo, nuevo)
    falta, antes = sum(perdido(semilla, reglas)), sum(perdido(semilla, TODAS))
    a, b, c = st.columns(3)
    a.metric("Cuentas con otro saldo", cuantas)
    b.metric("Suma de las diferencias", pesos(suma), help="Sin signo: lo que sube y lo que baja se suman.")
    c.metric("Dinero que desaparece al mes", pesos(falta), pesos(falta - antes) if falta != antes else None, delta_color="inverse")
    filas = [{"Cuenta": x.numero, "Tipo": {"A": "Ahorro", "C": "Cheques", "N": "Nómina"}[x.tipo], "Abierta": f"{x.apertura[4:]}/{x.apertura[2:4]}/{x.apertura[:2]}",
              "Banco viejo": float(x.saldo), "Con tus cambios": float(y.saldo), "Diferencia": float(y.saldo - x.saldo)}
             for x, y in zip(banco.lee_maestro(viejo[-1][0]), banco.lee_maestro(nuevo[-1][0])) if x.saldo != y.saldo]
    if filas:
        tabla(sorted(filas, key=lambda f: -abs(f["Diferencia"])), **{k: dinero() for k in ("Banco viejo", "Con tus cambios", "Diferencia")})
    else:
        st.write("Ningún saldo cambia con estos datos.")
    cambios = [x for x in difflib.unified_diff(viejo[-1][1].splitlines(), nuevo[-1][1].splitlines(), "banco viejo", "con tus cambios", n=0, lineterm="") if not x.startswith("@@")]
    if cambios:
        with st.expander(f"Lo que cambia en el reporte del cierre ({sum(x[0] == '+' for x in cambios) - 1} líneas)"):
            st.code("\n".join(cambios), language="diff")


def una_cuenta(semilla: int, viejo: list) -> None:
    dias = movimientos(semilla)
    bien = corre(semilla, tuple(r for r in TODAS if r != "traspaso_sin_regreso"))
    lados = [{c.numero: c for c in reversed(banco.lee_maestro(m[-2][0]))} for m in (viejo, bien)]
    danadas = sorted((n for n in lados[0] if lados[0][n].saldo != lados[1][n].saldo), key=lambda n: -abs(lados[0][n].saldo - lados[1][n].saldo))
    numero = st.selectbox("Cuenta", danadas + [n for n in lados[0] if n not in set(danadas)], help="Primero, las que más dinero perdieron en traspasos.")
    series = [[float(next(c.saldo for c in banco.lee_maestro(d[0]) if c.numero == numero)) for d in m[:-1]] for m in (viejo, bien)]
    fig = go.Figure()
    for y, nombre, estilo in ((series[1], "Si los traspasos fallidos regresaran", dict(color=AZUL, dash="dot")), (series[0], "Banco viejo", dict(color=NARANJA))):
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
                filas.append({"Día": d, "Movimiento": que, "Importe": float(Decimal(m[15:26]) / 100), "Resultado": "⚠️ Salió y no llegó" if motivo == "DESTINO INVALIDO" else motivo.capitalize() or "Aplicado"})
    tabla(filas, Importe=dinero())


def el_codigo() -> None:
    regla = st.selectbox("Regla", list(FICHAS), format_func=lambda r: FICHAS[r][0])
    st.write(f"{banco.REGLAS[regla]}.")
    _, _, (programa, parrafo, viejas), (funcion, nuevas) = FICHAS[regla]
    cobol = pedazo((CARPETA / "cobol" / f"{programa}.cbl").read_text(encoding="utf-8"), f"       {parrafo}\\.", r"       \d{4}-")
    python = pedazo((CARPETA / "banco.py").read_text(encoding="utf-8"), f"def {funcion}\\(", "def |class |@|# -")
    codigo(regla, (f"COBOL: {programa}, {parrafo}", "cobol", cobol, viejas), (f"Python: {funcion}", "python", python, nuevas))


def diferencias() -> list[tuple[str, str, str, str]]:
    lee = lambda *p: (CARPETA.joinpath(*p)).read_text(encoding="utf-8")
    cuenta, movdia, python = lee("cobol", "CUENTA.cpy"), lee("cobol", "MOVDIA.cbl"), lee("banco.py")
    return [
        ("Un traspaso que falla", f"Antes el dinero salía y no regresaba: {pesos(sum(perdido(0, TODAS)))} al mes. Ahora primero se revisa el destino.",
         saca(movdia[movdia.index("2400-TRASPASO."):], ["SUBTRACT MOV-IMPORTE", "IF WS-POS = 0", "DESTINO INVALIDO"]), cambia(saca(python, ['invalido and "traspaso_sin_regreso"']), ' and "traspaso_sin_regreso" not in reglas', "") + '\n    return "DESTINO INVALIDO"'),
        ("El dinero", "Antes cada saldo tenía un tamaño fijo, y al pasarse se borraba sin avisar. Ahora el límite está escrito y se puede revisar.",
         saca(cuenta, ["CTA-SALDO "]), saca(python, ["    saldo: Decimal"]) + "\n" + saca(python, ["TOPE = "]).split("   #")[0]),
        ("Encontrar una cuenta", "Antes se recorría la tabla completa en cada movimiento. Ahora se llega directo.",
         saca(movdia[movdia.index("2900-BUSCA."):], ["PERFORM VARYING WS-POS", "UNTIL WS-POS", "OR T-REG (WS-POS)", "END-PERFORM"]), saca(python, ["c = cuentas.get(numero)"])),
        ("Un campo con tres significados", "Antes los mismos ocho bytes eran tasa, línea de crédito o empresa, según la cuenta. Ahora cada dato tiene nombre.",
         saca(cuenta, ["CTA-AHORRO  REDEFINES", "AHO-TASA", "CTA-CHEQUES REDEFINES", "CHE-LINEA"]), saca(python, ["def tasa(self)", "return Decimal(self.datos[:6]"])),
    ]


def principal() -> None:
    viejo = corre(0, TODAS)
    iguales = sum(a == prueba.huella(b) for a, b in zip(grabado()["0"]["huellas"], viejo, strict=True))
    antes, ahora = lineas(*(CARPETA / "cobol").iterdir()), lineas(CARPETA / "banco.py")
    portada("Un banco que pasa de COBOL a Python: primero idéntico, después corregido.",
            [(f"{iguales} de {len(viejo)}", "Archivos idénticos"), (f"{antes} → {ahora}", "Líneas de código"), (str(len(TODAS)), "Errores y rarezas que traía")], "COBOL", "Python", diferencias())


def mas(cual: str) -> None:
    if cual == "Decisiones":
        return decisiones("banco", "Banco del Cerro", {r: (f[0], banco.REGLAS[r], f[1]) for r, f in FICHAS.items()})
    if cual == "El código":
        return el_codigo()
    semilla = st.selectbox("Datos", [s for s in prueba.GRABADOS if s >= 0] + [-1], format_func=lambda s: "Casos de frontera" if s < 0 else f"Banco al azar {s + 1}", key="datos-banco")
    (y_si if cual == "Los errores" else una_cuenta)(semilla, corre(semilla, TODAS))
