"""python prueba_agente.py: dice en qué paso vas. El modelo es de mentira: contesta lo que está escrito aquí, y no cuesta.

También revisa cada llamada como lo haría la API: si le mandas la conversación mal armada, te dice qué está mal.
"""
import contextlib
import copy
import io
import sys
from pathlib import Path
from types import SimpleNamespace as Cosa

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import agente as mio

xyn = mio.xyn
HOY = "2027-03-15"
LEEN = {"pedidos_pendientes": {}, "que_comprar": {}, "ultima_compra": {"clave": "LAMINA"}}
LAMINA = {"clave": "LAMINA", "cantidad": 100, "proveedor": "Aceros SA", "precio": 28, "moneda": "MXN", "llega": "2027-03-25"}


class Falta(Exception):
    pass


def bien(condicion, si_no):
    if not condicion:
        raise Falta(si_no)


# ---------- un modelo de mentira ----------

def dice(t):
    # como el de verdad, puede pensar antes de hablar: el texto no siempre es el primer bloque
    return Cosa(stop_reason="end_turn", content=[Cosa(type="thinking", thinking="...", signature="x"), Cosa(type="text", text=t)])


def pide(*usos):
    return Cosa(stop_reason="tool_use", content=[Cosa(type="text", text="A ver.")] + [Cosa(type="tool_use", id=i, name=n, input=d) for i, n, d in usos])


def campo(bloque, nombre):
    return bloque.get(nombre) if isinstance(bloque, dict) else getattr(bloque, nombre, None)


class Modelo:
    def __init__(self, *respuestas):
        self.respuestas, self.llamadas, self.messages = list(respuestas), [], self

    def create(self, **k):
        for falta in ("model", "max_tokens", "messages"):
            bien(falta in k, f"a messages.create le falta {falta}")
        ms = k["messages"]
        bien(ms and ms[0]["role"] == "user", "la conversación tiene que empezar con un mensaje de «user»")
        bien(ms[-1]["role"] == "user", "el último mensaje que se manda tiene que ser de «user»")
        pendientes = []
        for m in ms:
            bien(m["content"], "hay un mensaje vacío en la historia")
            bloques = m["content"] if isinstance(m["content"], list) else [{"type": "text"}]
            traidos = [campo(b, "tool_use_id") for b in bloques if campo(b, "type") == "tool_result"]
            if pendientes:
                bien(m["role"] == "user" and sorted(traidos) == sorted(pendientes),
                     "el modelo pidió herramientas y el mensaje siguiente no trae un tool_result por cada una, con su tool_use_id")
                bien([campo(b, "type") for b in bloques][:len(traidos)] == ["tool_result"] * len(traidos), "los tool_result van antes que cualquier texto")
                bien(all(isinstance(campo(b, "content"), str) for b in bloques if campo(b, "type") == "tool_result"), "el content de un tool_result tiene que ser texto")
            else:
                bien(not traidos, "hay un tool_result que nadie pidió")
            pendientes = [campo(b, "id") for b in bloques if campo(b, "type") == "tool_use"] if m["role"] == "assistant" else []
        bien(not pendientes or k.get("tools"), "la historia usa herramientas y no mandaste tools")
        self.llamadas.append({**k, "messages": copy.deepcopy(ms)})
        bien(self.respuestas, "llamaste al modelo más veces de las necesarias")
        return self.respuestas.pop(0) if len(self.respuestas) > 1 or not getattr(self, "terco", False) else copy.deepcopy(self.respuestas[0])


def nunca(que):
    raise Falta(f"pediste permiso para algo que solo lee: {que}")


def nuevo(*respuestas, permiso=nunca, **k):
    ejemplo = AQUI.parent / "ejemplo.xyn"
    with contextlib.redirect_stdout(io.StringIO()):
        e = xyn.corre(ejemplo.read_text(encoding="utf-8"), str(ejemplo))["e"]
    return mio.Agente(Modelo(*respuestas), e, HOY, permiso, **k)


def resultados(llamada):
    return {campo(b, "tool_use_id"): b for b in llamada["messages"][-1]["content"]}


# ---------- los pasos ----------

def paso_1():
    """Platica y se acuerda"""
    a = nuevo(dice("Hola, Alfredo."), dice("Te llamas Alfredo."))
    bien(a.dile("Me llamo Alfredo") == "Hola, Alfredo.", "dile tiene que regresar el texto de la respuesta, y el texto no siempre es el primer bloque")
    a.dile("¿Cómo me llamo?")
    roles = [m["role"] for m in a.cliente.llamadas[1]["messages"]]
    bien(roles == ["user", "assistant", "user"], f"en la segunda llamada el modelo tiene que ver toda la plática; le mandaste {roles}")
    bien(a.cliente.llamadas[0].get("system"), "falta mandar INSTRUCCIONES en system")


def paso_2():
    """Tiene ojos: tres herramientas que leen"""
    nombres = {h.get("name") for h in mio.HERRAMIENTAS}
    bien(LEEN.keys() <= nombres, f"en HERRAMIENTAS faltan {sorted(LEEN.keys() - nombres)}")
    for h in mio.HERRAMIENTAS:
        bien(len(h.get("description", "")) >= 40, f"la descripción de {h['name']} es muy corta: es lo único que el modelo sabe de ella")
        bien(h.get("input_schema", {}).get("type") == "object", f"el input_schema de {h['name']} tiene que ser de type «object»")
    bien("clave" in next(h for h in mio.HERRAMIENTAS if h["name"] == "ultima_compra")["input_schema"].get("properties", {}), "ultima_compra tiene que recibir «clave»")
    a = nuevo(dice("."))
    for nombre, debe in (("pedidos_pendientes", ["Mercado Sur", "CARRETILLA", "20 pz", "2027-04-07"]), ("que_comprar", ["TUBO", "87.5 m", "2027-04-02"])):
        r, error = a.usa(nombre, {})
        bien(isinstance(r, str) and not error, f"{nombre} tiene que regresar texto y False")
        bien(all(d in r for d in debe), f"en {nombre} no aparece todo esto: {debe}. Regresó: {r[:200]}")
    r, error = a.usa("ultima_compra", {"clave": "LLANTA"})
    bien(not error and "Wheels Inc" in r and "41" in r and "USD" in r, f"ultima_compra debe decir a quién se le compró y a qué precio. Regresó: {r[:200]}")
    for nombre, datos, que in (("volar", {}, "una herramienta que no existe"), ("ultima_compra", {"clave": "NADA"}, "un artículo que no existe"), ("ultima_compra", {}, "un dato que falta")):
        try:
            r, error = a.usa(nombre, datos)
        except Exception as e:
            raise Falta(f"con {que}, usa se cayó con {type(e).__name__}. El error tiene que regresar como texto, para que el modelo se corrija") from None
        bien(error is True and isinstance(r, str) and r, f"con {que}, usa tiene que regresar el motivo y True")


def paso_3():
    """Da vueltas: usa lo que ve"""
    a = nuevo(pide(("t1", "que_comprar", {}), ("t2", "ultima_compra", {"clave": "NADA"})), pide(("t3", "ultima_compra", {"clave": "LAMINA"})), dice("Hay que comprar lámina."))
    bien(a.dile("¿Qué falta?") == "Hay que comprar lámina.", "dile tiene que seguir mientras el modelo pida herramientas, y regresar el texto del final")
    bien(len(a.cliente.llamadas) == 3, "eran tres llamadas al modelo")
    bien(all(k.get("tools") for k in a.cliente.llamadas), "falta mandar tools en cada llamada")
    r = resultados(a.cliente.llamadas[1])
    bien("LAMINA" in campo(r["t1"], "content"), "el resultado de que_comprar no llegó al modelo")
    bien(campo(r["t2"], "is_error") is True and not campo(r["t1"], "is_error"), "cuando la herramienta falla, su tool_result lleva is_error en True; cuando no, no")


def paso_4():
    """Tiene manos, y pide permiso"""
    bien("comprar" in {h["name"] for h in mio.HERRAMIENTAS}, "falta la herramienta comprar")
    bien(not any("autoriza" in h["name"] for h in mio.HERRAMIENTAS), "el agente no puede autorizar compras: eso es de una persona")
    pedidos = []
    no = nuevo(pide(("t1", "comprar", LAMINA)), dice("No se compró."), permiso=lambda q: pedidos.append(q) or False)
    antes = no.empresa.ultimo
    no.dile("Compra la lámina")
    bien(pedidos, "compró, o lo intentó, sin pedir permiso")
    bien(all(d in pedidos[0] for d in ("100", "LAMINA", "Aceros SA", "28")), f"quien da permiso tiene que ver cantidad, artículo, proveedor y precio. Vio: {pedidos[0]}")
    bien(no.empresa.ultimo == antes, "le dijeron que no, y aun así lo anotó")
    bien(campo(resultados(no.cliente.llamadas[1])["t1"], "is_error") is True, "si la persona dice que no, el modelo tiene que enterarse: es un error con su motivo")

    si = nuevo(pide(("t1", "comprar", LAMINA)), dice("Listo."), permiso=lambda q: True)
    si.dile("Compra la lámina")
    folio, fecha, quien, tipo, d = list(si.empresa.hechos())[-1]
    bien(tipo == "compra" and str(d["cantidad"]) == "100 kg" and str(d["precio"]) == "$28.00 MXN", "la compra no quedó en el ERP como se pidió")
    bien(fecha == HOY and "agente" in quien.lower(), f"en el libro tiene que quedar que lo anotó el agente; quedó «{quien}»")
    bien(str(folio) in campo(resultados(si.cliente.llamadas[1])["t1"], "content"), "el modelo tiene que saber el folio que se anotó")

    llanta = {"clave": "LLANTA", "cantidad": 10, "proveedor": "Wheels Inc", "precio": 41, "moneda": "USD", "llega": "2027-04-05"}
    ns = nuevo(pide(("t1", "comprar", llanta)), pide(("t2", "comprar", {**llanta, "dolar": 18.2})), dice("Listo."), permiso=lambda q: True)
    ns.dile("Compra llantas")
    bien("dólar" in campo(resultados(ns.cliente.llamadas[1])["t1"], "content"), "si el ERP rechaza la compra, el motivo tiene que llegarle al modelo")
    bien(list(ns.empresa.hechos())[-1][3] == "compra", "con el tipo de cambio, la compra en dólares debía quedar")


def paso_5():
    """Sabe detenerse"""
    a = nuevo(pide(("t1", "que_comprar", {})), tope=4)
    a.cliente.terco = True      # este modelo nunca termina
    r = a.dile("¿Qué falta?")
    bien(len(a.cliente.llamadas) == 4, f"con tope 4 llamaste al modelo {len(a.cliente.llamadas)} veces")
    bien(isinstance(r, str) and r.strip(), "al llegar al tope hay que decírselo a la persona")
    a.cliente.terco, a.cliente.respuestas = False, [dice("Sigo aquí.")]
    bien(a.dile("¿Sigues ahí?") == "Sigo aquí.", "después del tope, la plática tiene que poder seguir")


if __name__ == "__main__":
    for n, paso in enumerate((paso_1, paso_2, paso_3, paso_4, paso_5), 1):
        try:
            paso()
        except NotImplementedError as e:
            print(f"Paso {n}. {paso.__doc__}: falta escribir el {e}.")
            sys.exit(1)
        except Falta as e:
            print(f"Paso {n}. {paso.__doc__}: todavía no.\n  {e}")
            sys.exit(1)
        print(f"Paso {n}. {paso.__doc__}: bien")
    print("Los cinco pasos están. Sigue el 6, con el modelo de verdad.")
