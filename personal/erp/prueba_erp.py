"""python prueba_erp.py: las reglas del ERP con operaciones al azar, y si estas pruebas atrapan errores sembrados a propósito."""
import random, sqlite3, sys, tempfile
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from xyn import Cantidad, ErrorXyn, corre

C = lambda v, u="pz": Cantidad(v, {u: 1})
D = "2027-01-04"


class Mal(Exception):
    pass


def bien(condicion, que):
    if not condicion:
        raise Mal(que)


def impide(erp, que, f):
    try:
        f()
    except erp["NoSePuede"]:
        return
    raise Mal("dejó pasar: " + que)


def cuadra(e):
    """Lo que tiene que ser cierto después de cualquier hecho."""
    s = e.estado
    bien(abs(sum(x.valor for x in s.cuentas.values())) < .005, "las cuentas no suman cero")
    bien(abs(sum(x.valor for x in s.valor.values()) - s.cuentas.get("Inventario", C(0, "MXN")).valor) < .005, "el almacén no vale lo que dice la cuenta Inventario")
    bien(all(x.valor >= 0 for x in s.existencias.values()), "hay existencias negativas")
    bien(all(x.valor >= 0 for x in s.valor.values()), "hay inventario con valor negativo")
    for que, cuenta, signo in (("vendido", "Ventas", -1), ("costo", "Costo de ventas", 1)):
        bien(abs(sum(p[que].valor for p in s.pedidos.values()) - signo * s.cuentas.get(cuenta, C(0, "MXN")).valor) < .005, f"lo {que} por pedido no cuadra con {cuenta}")
    for lista, cuenta, signo in ((s.compras, "Proveedores", -1), (s.pedidos, "Clientes", 1)):
        bien(abs(sum(d["debe_pesos"].valor for d in lista.values()) - signo * s.cuentas.get(cuenta, C(0, "MXN")).valor) < .005, f"lo que se debe no cuadra con {cuenta}")


def catalogo(e):
    e.articulo("Ana", D, "TUBO", "m", dias=7)
    e.articulo("Ana", D, "TORNILLO", dias=3)
    e.articulo("Ana", D, "CHASIS", receta={"TUBO": C(.7, "m"), "TORNILLO": C(4)}, dias=2)
    e.articulo("Ana", D, "CARRO", receta={"CHASIS": C(2), "TORNILLO": C(3)}, dias=1)


def reglas(erp):
    e = erp["Empresa"]()
    catalogo(e)
    e.capital("Ana", D, C(1_000_000, "MXN"))
    impide(erp, "un hecho sin nombre", lambda: e.capital(" ", D, C(1, "MXN")))
    impide(erp, "una fecha que no existe", lambda: e.capital("Ana", "2027-02-30", C(1, "MXN")))
    impide(erp, "tubo contado en piezas", lambda: e.compra("Luis", D, "P", "TUBO", C(5), C(1, "MXN"), D))
    impide(erp, "una receta con una parte que no existe", lambda: e.articulo("Ana", D, "X", receta={"Y": C(1)}))
    impide(erp, "comprar algo que se produce", lambda: e.compra("Luis", D, "P", "CHASIS", C(5), C(1, "MXN"), D))
    grande = e.compra("Luis", D, "P", "TUBO", C(1000, "m"), C(3, "USD"), D, dolar=18)
    bien(e.por_autorizar() == [grande], "una compra grande no pidió autorización")
    impide(erp, "recibir sin autorización", lambda: e.recibe("Eva", D, grande, C(1, "m"), dolar=18))
    impide(erp, "autorizarse uno mismo", lambda: e.autoriza("Luis", D, grande))
    e.autoriza("Ana", D, grande)
    impide(erp, "dólares sin tasa", lambda: e.recibe("Eva", D, grande, C(1, "m")))
    impide(erp, "recibir de más", lambda: e.recibe("Eva", D, grande, C(1001, "m"), dolar=18))
    recibo = e.recibe("Eva", D, grande, C(1000, "m"), dolar=18)
    impide(erp, "producir sin material", lambda: e.produce("Eva", D, "CHASIS", C(1)))
    bien(e.estado.existencias["TUBO"].valor == 1000, "un hecho rechazado se quedó a medias")
    e.paga("Ana", D, grande, dolar=17)
    bien(e.utilidad().valor == 3000, "la ganancia por tipo de cambio está mal")
    impide(erp, "cancelar algo de lo que depende otro hecho", lambda: e.cancela("Ana", D, recibo))
    chica = e.compra("Luis", D, "P", "TORNILLO", C(100), C(1, "MXN"), D)
    r = e.recibe("Eva", D, chica, C(100))
    p = e.pedido("Luis", D, "K", "CARRO", C(1), C(9, "USD"), D)
    e.produce("Eva", D, "CHASIS", C(2))
    e.produce("Eva", D, "CARRO", C(1))
    # 2 chasis: 1.4 m a 54 y 8 tornillos a 1; el carro, 3 tornillos más
    bien(e.estado.valor["CARRO"].valor == 86.6, "el costo de lo producido está mal")
    impide(erp, "embarcar de más", lambda: e.embarca("Eva", D, p, C(2), dolar=18))
    e.embarca("Eva", D, p, C(1), dolar=18)
    e.produce("Eva", D, "CHASIS", C(2))
    e.produce("Eva", D, "CARRO", C(1))
    impide(erp, "embarcar más de lo pedido, habiendo en el almacén", lambda: e.embarca("Eva", D, p, C(1), dolar=18))
    e.cobra("Ana", D, p, dolar=20)
    bien(e.balance()["Ventas"].valor == -162 and e.utilidad().valor == 3000 + 162 + 18 - 86.6, "la utilidad está mal")
    cuadra(e)
    antes = repr(e.balance())
    otra = e.compra("Luis", D, "P", "TORNILLO", C(5), C(1, "MXN"), D)
    x = e.recibe("Eva", D, otra, C(5))
    e.cancela("Ana", D, x)
    bien(repr(e.balance()) == antes and e.estado.compras[otra]["recibido"].valor == 0, "cancelar no dejó las cosas como estaban")
    impide(erp, "cancelar dos veces", lambda: e.cancela("Ana", D, x))
    for orden in ("UPDATE hechos SET quien = 'Z'", "DELETE FROM hechos"):
        try:
            e.db.execute(orden)
        except sqlite3.IntegrityError:
            continue
        raise Mal("se pudo cambiar el pasado")
    # la historia va por fecha, aunque se anote en desorden
    e = erp["Empresa"]()
    e.capital("Ana", "2027-01-10", C(5, "MXN"))
    e.capital("Ana", "2027-01-05", C(2, "MXN"))
    e.cancela("Ana", D, e.capital("Ana", "2027-01-07", C(9, "MXN")))
    bien([(f, c["Caja"].valor) for f, c in e.historia().items()] == [("2027-01-05", 2), ("2027-01-10", 7)], "la historia no va por fecha")
    # prioridad: hay material para uno solo de los dos, y decide quien manda
    e = erp["Empresa"]()
    e.articulo("Ana", D, "A")
    e.recibe("Eva", D, e.compra("Luis", D, "P", "A", C(5), C(1, "MXN"), D), C(5))
    uno, dos = e.pedido("Luis", D, "K", "A", C(4), C(2, "MXN"), "2027-02-01"), e.pedido("Luis", D, "J", "A", C(3), C(2, "MXN"), "2027-01-20")
    bien([bool(f) for f in e.que_se_puede_armar().values()] == [False, True] and list(e.que_se_puede_armar()) == [dos, uno], "no va primero el más urgente")
    bien(not e.que_se_puede_armar([uno, dos])[uno], "no respetó el orden que se le dio")
    enorme = e.pedido("Luis", D, "L", "A", C(6), C(2, "MXN"), "2027-01-10")
    bien(e.que_se_puede_armar()[enorme]["A"].valor == 1 and not e.que_se_puede_armar()[dos], "un pedido incompleto le quitó material a otro")
    e.cancela("Luis", D, enorme)
    comprar, tarde = e.que_comprar()
    bien([(c["clave"], c["cantidad"].valor) for c in comprar] == [("A", 2)], "que_comprar no resta lo que hay")
    e.compra("Luis", D, "P", "A", C(2), C(1, "MXN"), "2027-02-09")
    bien([(m["hace_falta"].valor, m["hay"].valor, m["viene"].valor) for m in e.materiales().values()] == [(7, 5, 2)], "materiales está mal")
    comprar, tarde = e.que_comprar()
    bien(not comprar and [(t["pedido"], t["cantidad"].valor) for t in tarde] == [(uno, 2)], "no avisó de lo que llega tarde")


def en_disco(erp):
    with tempfile.TemporaryDirectory() as d:
        f = str(Path(d) / "x.db")
        a, b = erp["Empresa"](f), erp["Empresa"](f)     # dos ventanas abiertas
        catalogo(a)
        c = b.compra("Luis", D, "P", "TORNILLO", C(10), C(1, "MXN"), D)
        a.recibe("Eva", D, c, C(10))
        impide(erp, "recibir lo mismo desde otra ventana", lambda: b.recibe("Eva", D, c, C(10)))
        n = erp["Empresa"](f)
        bien(repr(n.balance()) == repr(a.balance()) and n.estado.existencias["TORNILLO"].valor == 10, "al abrir de nuevo no quedó igual")
        for x in (a, b, n):
            x.db.close()


def al_azar(erp, semilla, pasos=60):
    z = random.Random(semilla)
    e = erp["Empresa"](limite=C(400, "MXN"))
    catalogo(e)
    e.capital("Ana", D, C(z.randint(1, 5000), "MXN"))
    hechos = 0
    for _ in range(pasos):
        s = e.estado
        dolar = z.choice([None, 17.35, 18.2])
        compra, pedido = z.choice(list(s.compras) or [0]), z.choice(list(s.pedidos) or [0])
        parte, hecho = z.choice(["TUBO", "TORNILLO"]), z.choice(["CHASIS", "CARRO"])
        cuanto = C(round(z.uniform(.1, 30), 1), "m") if parte == "TUBO" else C(z.randint(1, 60))
        f = (date(2027, 1, 4) + timedelta(days=z.randint(0, 60))).isoformat()
        precio = C(round(z.uniform(.05, 20), 2), z.choice(["MXN", "USD"]))
        ultimo = e.ultimo
        try:
            z.choice([
                lambda: e.compra("Luis", D, "P", parte, cuanto, precio, f, dolar=dolar),
                lambda: e.autoriza(z.choice(["Ana", "Luis"]), D, compra),
                lambda: e.recibe("Eva", D, compra, s.compras[compra]["cantidad"] * z.choice([.5, 1]) if compra else C(1), dolar=dolar),
                lambda: e.paga("Ana", D, compra, dolar=dolar),
                lambda: e.pedido("Luis", D, "K", hecho, C(z.randint(1, 4)), precio, f),
                lambda: e.produce("Eva", D, hecho, C(z.randint(1, 3))),
                lambda: e.embarca("Eva", D, pedido, C(z.randint(1, 3)), dolar=dolar),
                lambda: e.cobra("Ana", D, pedido, dolar=dolar),
                lambda: e.cancela("Ana", D, z.randint(1, max(1, ultimo))),
            ])()
            hechos += 1
        except erp["NoSePuede"]:
            bien(e.ultimo == ultimo, "se anotó algo que no se podía")
        cuadra(e)
    vivo = repr((e.balance(), e.estado.existencias, e.estado.valor))
    e.cuenta()
    bien(vivo == repr((e.balance(), e.estado.existencias, e.estado.valor)), "contar de nuevo da otra cosa")

    # si se compra lo que dice que_comprar y llega todo lo pedido, los pedidos salen, y no sobra lo que se compró
    e.limite = C(10 ** 9, "MXN")
    comprar, _ = e.que_comprar()
    for c in comprar:
        e.compra("Luis", D, "P", c["clave"], c["cantidad"], C(1, "MXN"), c["para"])
    bien(not e.que_comprar()[0], "después de comprar lo que pidió, pide más")
    for f in e.por_autorizar():
        e.autoriza("Ana", D, f)
    for f, c in list(e.estado.compras.items()):
        resta = round(c["cantidad"] - c["recibido"], 6)
        if resta > 0:
            e.recibe("Eva", D, f, resta, dolar=18)
    bien(not any(e.que_se_puede_armar().values()), "se compró lo que pidió y aun así falta material")

    for k, m in e.materiales().items():
        bien(m["hace_falta"] <= m["hay"], "materiales dice que falta algo que ya llegó")
    for f, clave, x, _ in e.pendientes():
        for paso in e.que_producir(f):
            e.produce("Eva", D, *paso)
        e.embarca("Eva", D, f, x, dolar=18)
        cuadra(e)
    bien(not e.materiales(), "sin pedidos no hace falta material")
    bien(repr(e.historia()[D]) == repr(e.estado.cuentas), "la historia no termina en el saldo de hoy")
    if comprar:
        usadas = {c["clave"] for c in comprar}
        bien(all(e.estado.existencias[k].valor < 1e-6 for k in usadas), "mandó comprar de más")
    return hechos


def todo(fuente, semillas):
    erp = corre(fuente, "erp.xyn")
    reglas(erp)
    en_disco(erp)
    return sum(al_azar(erp, s) for s in range(semillas))


SEMBRADOS = [   # (qué se rompe, cómo estaba, cómo queda)
    ("autorizarse uno mismo", 'exige(quien != c["pidio"]', 'exige(True'),
    ("recibir sin autorización", 'exige(c["autorizo"], f"la', 'exige(True, f"la'),
    ("el límite de compra, al revés", "None if total > limite else quien", "None if total < limite else quien"),
    ("recibir de más", 'exige(cantidad <= exacto(c["cantidad"] - c["recibido"])', "exige(True"),
    ("embarcar de más", 'exige(cantidad <= exacto(p["cantidad"] - p["embarcado"])', "exige(True"),
    ("existencias negativas", "exige(x <= hay,", "exige(True,"),
    ("el costo no sale del almacén", "self.valor[clave] = centavos(self.valor[clave] - costo)", "pass"),
    ("se olvida la diferencia cambiaria al pagar", 'self.asiento("Proveedores", "Diferencia cambiaria", c["debe_pesos"] - pesos)', "pass"),
    ("la diferencia cambiaria al cobrar, con el signo cambiado", 'p["debe_pesos"] - pesos)\n', 'pesos - p["debe_pesos"])\n'),
    ("un asiento con un solo lado", 'self.cuentas[haber] = centavos(self.cuentas.get(haber, 0 en MXN) - monto)', "pass"),
    ("no cuenta lo que hay al calcular compras", 'lotes = {k: [["", x, None]] for k, x in e.existencias.items()}', "lotes = {k: [] for k in e.existencias}"),
    ("no cuenta lo ya pedido a proveedores", 'lotes[c["clave"]].append(', "[].append("),
    ("la receta no se multiplica", "exacto(por_uno * x.valor), antes)", "por_uno, antes)"),
    ("un pedido incompleto aparta material", "if not faltan:\n                hay = prueba", "if True:\n                hay = prueba"),
    ("no avisa lo que llega tarde", "if lote[0] > para:", "if lote[0] > '9999':"),
    ("cancelar sin revisar quién depende", "self.cuenta(sin=[folio])", "pass"),
    ("no ve lo que se anotó en otra ventana", "if ultimo != self.ultimo:", "if False:"),
    ("un rechazo deja la memoria a medias", "self.cuenta()       # el hecho pudo", "pass       # el hecho pudo"),
    ("se puede corregir el pasado", "BEFORE UPDATE ON hechos BEGIN SELECT RAISE(ABORT, 'los hechos no se corrigen: se cancelan'); END;", "BEFORE UPDATE ON hechos BEGIN SELECT 1; END;"),
    ("la historia, en el orden en que se anotó", "for fecha in sorted(cambios):", "for fecha in cambios:"),
    ("la historia cuenta lo cancelado", "e, cambios = Estado(), {}", "e, cambios, cancelados = Estado(), {}, ()"),
    ("materiales no cuenta lo que viene", 'exacto(viene[c["clave"]] + c["cantidad"] - c["recibido"])', "viene[c['clave']]"),
    ("que_producir olvida lo que ya está hecho", "            usa = min(x, hay[clave])\n            hay[clave], x = exacto(hay[clave] - usa), exacto(x - usa)\n            if x > 0:\n                receta", "            if x > 0:\n                receta"),
    ("el costo no se apunta en el pedido", 'centavos(p["costo"] + costo)', 'p["costo"]'),
    ("el polvo de los decimales", "return round(x, 6)", "return x"),
]

if __name__ == "__main__":
    fuente = (AQUI / "erp.xyn").read_text(encoding="utf-8")
    hechos = todo(fuente, 150)
    print(f"bien: las reglas, dos ventanas a la vez y {hechos:,} hechos al azar en 150 empresas")
    vivos = []
    for que, antes, despues in SEMBRADOS:
        assert fuente.count(antes) == 1, f"ya no está el renglón de «{que}» ({fuente.count(antes)})"
        roto = fuente.replace(antes, despues)
        corre(roto, "erp.xyn")      # tiene que seguir siendo un programa: si no, atraparlo no tiene mérito
        try:
            todo(roto, 40)
            vivos.append(que)
        except Exception:
            pass
    print(f"errores sembrados que las pruebas atrapan: {len(SEMBRADOS) - len(vivos)} de {len(SEMBRADOS)}")
    for que in vivos:
        print("NO SE ATRAPA:", que)
    sys.exit(bool(vivos))
