"""Un agente chico que vive en el ERP. El bucle, las herramientas y los límites los escribe Alfredo.

    python prueba_agente.py     dice en qué paso vas; no usa internet ni cuesta
    python agente.py            platicar con él; necesita ANTHROPIC_API_KEY en el entorno

La guía está en README.md.
"""
import json
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.append(str(AQUI.parents[1]))
import xyn

MODELO = "claude-haiku-5-5"
INSTRUCCIONES = "Eres el ayudante de compras de una planta inventada. Contesta en español, breve."      # la mejoras tú en el paso 6

# Cada herramienta es un diccionario con name, description e input_schema. Paso 2: las tres que leen. Paso 4: comprar.
HERRAMIENTAS = []


# ---------- esto ya está hecho ----------

def texto(x) -> str:
    """Lo que el modelo recibe es texto. Convierte listas, diccionarios y cantidades con unidad."""
    return json.dumps(x, ensure_ascii=False, default=str)


def cantidad(valor: float, unidad: str):
    """cantidad(100, "kg") son 100 kg; cantidad(28, "MXN") son 28 pesos."""
    return xyn._en(valor, unidad)


# ---------- esto lo escribes tú ----------

class Agente:
    def __init__(self, cliente, empresa, hoy: str, permiso, tope: int = 15):
        self.cliente = cliente      # el que habla con el modelo: cliente.messages.create(...)
        self.empresa = empresa      # el ERP: empresa.que_comprar(), empresa.pendientes(), empresa.compra(...)
        self.hoy = hoy              # la fecha con la que se anota
        self.permiso = permiso      # permiso("texto") pregunta a una persona y regresa True o False
        self.tope = tope            # cuántas veces, como mucho, se llama al modelo por cada mensaje
        self.historia = []

    def dile(self, mensaje: str) -> str:
        """Le manda un mensaje al agente y regresa lo que contesta."""
        raise NotImplementedError("paso 1")

    def usa(self, nombre: str, datos: dict) -> tuple[str, bool]:
        """Corre una herramienta. Regresa (lo que pasó, en texto; si fue un error)."""
        raise NotImplementedError("paso 2")


# ---------- para platicar con él; ya está hecho ----------

def pregunta(que: str) -> bool:
    return input(f"\n  El agente quiere: {que}\n  ¿Lo permites? (si/no) ").strip().lower() in ("si", "sí", "s")


def abre(archivo: Path):
    """La empresa del agente. La primera vez copia las once semanas inventadas."""
    import contextlib, io
    erp = xyn.corre((AQUI.parent / "erp.xyn").read_text(encoding="utf-8"), "erp.xyn")
    if not archivo.exists():
        ejemplo = AQUI.parent / "ejemplo.xyn"
        with contextlib.redirect_stdout(io.StringIO()):
            e = xyn.corre(ejemplo.read_text(encoding="utf-8"), str(ejemplo))["e"]
        copia = erp["sqlite3"].connect(archivo)
        e.db.backup(copia)
        copia.close()
        e.db.close()
    return erp["Empresa"](archivo)


if __name__ == "__main__":
    import anthropic
    empresa = abre(AQUI / "mis_agente.db")
    hoy = max([date.today().isoformat()] + [h[1] for h in empresa.hechos()])
    agente = Agente(anthropic.Anthropic(), empresa, hoy, pregunta)
    print(f"Hoy es {hoy}. Escribe «salir» para terminar.")
    while (mensaje := input("\nTú: ").strip()) != "salir":
        if mensaje:
            print("\nAgente:", agente.dile(mensaje))
