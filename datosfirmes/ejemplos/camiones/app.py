"""La pantalla: solo dibuja y pasa acciones. Todo lo que decide está en reglas.py.

    pip install -e ".[ejemplo]"
    streamlit run ejemplos/camiones/app.py
"""
from __future__ import annotations

from typing import Literal, TypeVar

import streamlit as st

import reglas as R
from datosfirmes import Cantidad, Tabla, Unidad, cantidad

U = TypeVar("U", bound=Unidad)

st.set_page_config(page_title="Carga de camiones", layout="wide")
if "estado" not in st.session_state:
    st.session_state.estado = R.inicio()
e: R.Estado = st.session_state.estado


def hacer(a: R.Accion) -> None:
    st.session_state.estado = R.actualizar(st.session_state.estado, a)


def ver(c: Cantidad[U] | None) -> str:
    return "no se sabe" if c is None else str(c.redondear(2))


ORIGEN = {"bascula": "báscula", "vencida": "báscula, VENCIDA", "declarado": "declarado, sin pesar", "falta": "no se sabe"}
MOTIVO = {"VACIO": "va vacío", "SIN_PESAR": "falta pesar alguna", "PESADA_VENCIDA": "hay que volver a pesar alguna", "SOBREPESO": "pasa de su capacidad", "SIN_TARIFA": "no hay tarifa", "TARIFA_VENCIDA": "la tarifa ya venció"}

st.title("Carga de camiones")
st.caption(f"Hoy es {e.hoy:%Y-%m-%d}. Datos inventados: no cargues datos de la planta sin permiso.")
a, b, c, _ = st.columns([1, 1, 1, 5])
a.button("Avanzar un día", on_click=hacer, args=(R.AvanzarDia(),), use_container_width=True)
b.button("Deshacer", on_click=hacer, args=(R.Deshacer(),), use_container_width=True, disabled=e.antes is None)
c.button("Reiniciar", on_click=hacer, args=(R.Reiniciar(),), use_container_width=True)
if e.aviso:
    st.warning(e.aviso)

with st.expander("Cargar un archivo", expanded=not e.tarimas):
    tablas: dict[str, Tabla] = {"Tarimas": R.TARIMAS, "Pesadas, báscula en kilos": R.PESADAS, "Pesadas, báscula en libras": R.PESADAS_LB, "Tarifas": R.TARIFAS}
    que = tablas[str(st.selectbox("Qué trae", list(tablas)))]
    st.caption("Columnas: " + ", ".join(col.nombre + (" (puede ir vacía)" if col.vacia else "") for col in que.columnas))
    archivo = st.file_uploader("CSV o Excel", type=["csv", "txt", "xlsx"])
    izq, der = st.columns(2)
    decimales: dict[str, Literal[".", ","] | None] = {"no lo sé: rechaza lo dudoso": None, "punto: 1,234.5": ".", "coma: 1.234,5": ","}
    ordenes: dict[str, Literal["dma", "mda"] | None] = {"no lo sé: rechaza lo dudoso": None, "día primero": "dma", "mes primero": "mda"}
    decimal = decimales[str(izq.selectbox("Decimal", list(decimales)))]
    orden = ordenes[str(der.selectbox("Fechas", list(ordenes)))]
    if st.button("Cargar", type="primary", disabled=archivo is None) and archivo is not None:
        hacer(R.Cargar(que.leer(archivo.getvalue(), hoy=e.hoy, decimal=decimal, orden=orden)))
        st.rerun()

x = e.lectura
if x is not None:
    (st.error if x.rechazos else st.success)(x.resumen())
    for aviso in x.avisos:
        st.info(aviso)
    if x.rechazos:
        st.dataframe([{"Renglón": r.renglon, "Columna": r.columna, "Decía": r.valor, "Por qué no entró": r.motivo} for r in x.rechazos], hide_index=True, use_container_width=True)
    if e.ignoradas:
        st.info("Se ignoraron, porque ya salieron o no están en la lista: " + ", ".join(e.ignoradas))

st.subheader("Camiones")
for col, cam in zip(st.columns(len(R.CAMIONES)), R.CAMIONES.values()):
    with col.container(border=True):
        detienen, salio = R.motivos(e, cam.clave), cam.clave in e.salidas
        st.markdown(f"**{cam.clave} · {cam.destino}**" + (" · ya salió" if salio else ""))
        st.write(f"Peso: {ver(R.peso_de(e, cam.clave))} de {cam.capacidad}")
        st.write(f"Costo: {ver(R.costo_de(e, cam.clave))}")
        st.write(f"Posiciones: {len(R.van_en(e, cam.clave))} de {cam.posiciones}")
        st.button("Despachar", key=f"sale {cam.clave}", on_click=hacer, args=(R.Despachar(cam.clave),), disabled=salio or bool(detienen), use_container_width=True)
        if detienen:
            st.caption("No puede salir: " + "; ".join(MOTIVO[m] for m in detienen))

st.subheader("Tarimas")
if e.tarimas:
    st.dataframe([{"Tarima": t.clave, "Destino": t.destino, "Tipo": t.tipo, "Camión": t.camion or "", "Peso": ver(R.peso_para_planear(t, e.hoy)[0]) if not R.ya_salio(e, t) else ver(e.salidas[t.camion or ""].pesos[k]),
                   "De dónde sale": "salió" if R.ya_salio(e, t) else ORIGEN[R.peso_para_planear(t, e.hoy)[1]]} for k, t in e.tarimas.items()], hide_index=True, use_container_width=True)
    quedan = [t for t in e.tarimas.values() if not R.ya_salio(e, t)]
    if quedan:
        p, q, s, v = st.columns(4)
        cual = str(p.selectbox("Tarima", [t.clave for t in quedan]))
        t0 = next(t for t in quedan if t.clave == cual)
        a_cual = str(q.selectbox("Camión", [cam.clave for cam in R.CAMIONES.values() if cam.destino == t0.destino and cam.clave not in e.salidas] or ["ninguno va a ese destino"]))
        q.button("Asignar", on_click=hacer, args=(R.Asignar(cual, a_cual),), use_container_width=True)
        kg = s.number_input("Peso en la báscula (kg)", min_value=0.0, value=0.0, step=1.0)
        s.button("Pesar", on_click=hacer, args=(R.Pesar(cual, cantidad(kg, R.Kg)),), use_container_width=True, disabled=kg == 0)
        v.button("Quitar de su camión", on_click=hacer, args=(R.Quitar(cual),), use_container_width=True, disabled=t0.camion is None)
else:
    st.write("Todavía no hay tarimas: carga un archivo.")
