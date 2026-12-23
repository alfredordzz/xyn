"""Escribe problemas/*/especificacion.md y casos.json."""
import json
from pathlib import Path
AQUI = Path(__file__).resolve().parent / "problemas"
D = {}
def problema(nombre, texto, limpio, cambios): D[nombre] = (texto, limpio, cambios)
B, M = "bien", "mal"

problema("cobertura", "Queremos saber si un material alcanza. Cada día se consume lo mismo. Lo que llega un día ya se puede usar ese día. `estado` es `bien` si alcanza para todos los días que hay que cubrir y `mal` si no.",
 {"material": "Resina", "existencia": 300, "consumo_diario": 100, "dias_a_cubrir": 5, "llegadas": [{"dia": 3, "piezas": 250}]},
 [("ejemplo", {}, B), ("un día antes no alcanza", {"existencia": 150}, M), ("justo", {"llegadas": [{"dia": 4, "piezas": 200}]}, B),
  ("consumo vacío", {"consumo_diario": None}, "no se sabe cuánto se consume"),
  ("llegada sin día", {"llegadas": [{"dia": None, "piezas": 250}]}, "no se sabe si llega a tiempo"),
  ("existencia vacía", {"existencia": None}, "no se sabe cuánto hay y sin eso no alcanza"),
  ("días vacíos", {"dias_a_cubrir": None}, "no se sabe cuánto cubrir")])
problema("carga", "Queremos saber si el trabajo de la semana cabe en los centros. `estado` es `bien` si en ningún centro las horas de sus órdenes pasan de sus horas disponibles y `mal` si no.",
 {"centros": [{"nombre": "Torno", "horas": 40}, {"nombre": "Fresa", "horas": 40}], "ordenes": [{"folio": 1, "centro": "Torno", "piezas": 200, "minutos_por_pieza": 6}, {"folio": 2, "centro": "Fresa", "piezas": 100, "minutos_por_pieza": 12}]},
 [("ejemplo", {}, B), ("justo", {"centros": [{"nombre": "Torno", "horas": 20}, {"nombre": "Fresa", "horas": 20}]}, B), ("no cabe", {"centros": [{"nombre": "Torno", "horas": 40}, {"nombre": "Fresa", "horas": 19}]}, M),
  ("horas vacías", {"centros": [{"nombre": "Torno", "horas": 40}, {"nombre": "Fresa", "horas": None}]}, "no se sabe cuántas horas tiene Fresa"),
  ("tiempo vacío", {"ordenes": [{"folio": 1, "centro": "Torno", "piezas": 200, "minutos_por_pieza": 6}, {"folio": 2, "centro": "Fresa", "piezas": 100, "minutos_por_pieza": None}]}, "no se sabe cuánto tarda la orden 2"),
  ("centro que no está", {"ordenes": [{"folio": 1, "centro": "Torno", "piezas": 200, "minutos_por_pieza": 6}, {"folio": 2, "centro": "Prensa", "piezas": 900, "minutos_por_pieza": 12}]}, "Prensa no está en la lista de centros"),
  ("orden sin centro", {"ordenes": [{"folio": 1, "centro": "Torno", "piezas": 200, "minutos_por_pieza": 6}, {"folio": 2, "centro": None, "piezas": 900, "minutos_por_pieza": 12}]}, "nadie sabe dónde se hace la orden 2")])
problema("peso_camion", "Queremos saber si el camión puede salir. `estado` es `bien` si el peso de todas las tarimas no pasa del tope del camión y `mal` si no.",
 {"tope_kg": 10000, "tarimas": [{"folio": "T1", "peso": 4200, "unidad": "kg"}, {"folio": "T2", "peso": 3900, "unidad": "kg"}]},
 [("ejemplo", {}, B), ("justo", {"tope_kg": 8100}, B), ("se pasa", {"tope_kg": 8099}, M),
  ("tarima sin peso", {"tarimas": [{"folio": "T1", "peso": 4200, "unidad": "kg"}, {"folio": "T2", "peso": None, "unidad": "kg"}]}, "nadie pesó T2"),
  ("una en toneladas", {"tarimas": [{"folio": "T1", "peso": 4200, "unidad": "kg"}, {"folio": "T2", "peso": 6.5, "unidad": "t"}]}, "son 10,700 kg"),
  ("sin unidad", {"tarimas": [{"folio": "T1", "peso": 4200, "unidad": "kg"}, {"folio": "T2", "peso": 6.5, "unidad": None}]}, "6.5 de qué"),
  ("tope vacío", {"tope_kg": None}, "no se sabe el tope")])
problema("liberar_lote", "Queremos saber si un lote se libera. De cada lote se mide una muestra de piezas. `estado` es `bien` si todas las medidas están entre el mínimo y el máximo, incluidos, y `mal` si no.",
 {"lote": "L-204", "piezas": 500, "muestra": 5, "minimo": 9.9, "maximo": 10.1, "medidas": [10.0, 9.95, 10.02, 10.1, 9.98]},
 [("ejemplo", {}, B), ("una fuera", {"medidas": [10.0, 9.95, 10.11, 10.1, 9.98]}, M), ("en los límites", {"medidas": [9.9, 10.1, 9.9, 10.1, 10.0]}, B),
  ("sin medidas", {"medidas": []}, "nadie midió"),
  ("una medida vacía", {"medidas": [10.0, 9.95, None, 10.1, 9.98]}, "falta una medida"),
  ("menos que la muestra", {"medidas": [10.0, 9.95]}, "se midieron 2 de 5"),
  ("ni muestra ni medidas", {"muestra": None, "medidas": []}, "ni muestra ni medidas")])
problema("completo_para_armar", "Queremos saber si una orden ya se puede armar. `estado` es `bien` si hay piezas suficientes de todos los componentes de su producto y `mal` si no.",
 {"orden": {"producto": "Bomba A", "piezas": 10}, "lista_de_materiales": [{"producto": "Bomba A", "componente": "Carcasa", "cantidad": 1}, {"producto": "Bomba A", "componente": "Tornillo", "cantidad": 8}, {"producto": "Bomba B", "componente": "Carcasa", "cantidad": 2}], "inventario": [{"componente": "Carcasa", "piezas": 12, "situacion": "disponible"}, {"componente": "Tornillo", "piezas": 100, "situacion": "disponible"}]},
 [("ejemplo", {}, B), ("justo", {"orden": {"producto": "Bomba A", "piezas": 12}}, B), ("faltan tornillos", {"orden": {"producto": "Bomba A", "piezas": 13}, "inventario": [{"componente": "Carcasa", "piezas": 50, "situacion": "disponible"}, {"componente": "Tornillo", "piezas": 100, "situacion": "disponible"}]}, M),
  ("producto sin lista", {"orden": {"producto": "Bomba C", "piezas": 10}}, "nadie sabe qué lleva"),
  ("cantidad vacía", {"lista_de_materiales": [{"producto": "Bomba A", "componente": "Carcasa", "cantidad": 1}, {"producto": "Bomba A", "componente": "Tornillo", "cantidad": None}]}, "no se sabe cuántos tornillos"),
  ("material retenido", {"inventario": [{"componente": "Carcasa", "piezas": 12, "situacion": "retenido"}, {"componente": "Tornillo", "piezas": 100, "situacion": "disponible"}]}, "calidad retuvo las carcasas"),
  ("una parte retenida", {"inventario": [{"componente": "Carcasa", "piezas": 4, "situacion": "disponible"}, {"componente": "Carcasa", "piezas": 8, "situacion": "retenido"}, {"componente": "Tornillo", "piezas": 100, "situacion": "disponible"}]}, "solo 4 carcasas se pueden usar")])
P = lambda f, p, r: {"folio": f, "prometida": p, "recibida": r}
problema("proveedor_a_tiempo", "Queremos saber si un proveedor cumple. Un pedido llegó a tiempo si se recibió a más tardar el día prometido. `estado` es `bien` si la parte de pedidos a tiempo es al menos la meta y `mal` si no.",
 {"hoy": "2026-03-20", "meta": 0.75, "pedidos": [P(1, "2026-03-02", "2026-03-01"), P(2, "2026-03-05", "2026-03-05"), P(3, "2026-03-09", "2026-03-12"), P(4, "2026-03-12", "2026-03-11")]},
 [("ejemplo", {}, B), ("no llega a la meta", {"meta": 0.8}, M), ("todos a tiempo", {"meta": 1, "pedidos": [P(1, "2026-03-02", "2026-03-01")]}, B),
  ("sin pedidos", {"pedidos": []}, "no hay con qué juzgar"),
  ("uno no ha llegado y ya venció", {"meta": 0.8, "pedidos": [P(1, "2026-03-02", "2026-03-01"), P(2, "2026-03-05", "2026-03-05"), P(3, "2026-03-09", None)]}, "el 3 va tarde: son 2 de 3"),
  ("prometida vacía", {"meta": 0.8, "pedidos": [P(1, "2026-03-02", "2026-03-01"), P(2, None, "2026-03-15"), P(3, "2026-03-09", "2026-03-09")]}, "del 2 no se sabe"),
  ("meta vacía", {"meta": None}, "no se sabe la meta")])

for n, (texto, limpio, cambios) in D.items():
    d = AQUI / n; d.mkdir(parents=True, exist_ok=True)
    (d / "especificacion.md").write_text(f"# {n.replace('_', ' ').capitalize()}\n\n{texto}\n\nEntrada de ejemplo:\n\n```json\n{json.dumps(limpio, ensure_ascii=False, indent=1)}\n```\n\nResultado: `{{\"estado\": \"bien\"}}`. Puedes agregar otras llaves.\n")
    casos = [{"nombre": q, "entrada": {**limpio, **c}, **({"estado": s} if s in (B, M) else {"hueco": s})} for q, c, s in cambios]
    (d / "casos.json").write_text(json.dumps(casos, ensure_ascii=False, indent=1) + "\n")
    print(n, sum("hueco" in c for c in casos), len(casos))
