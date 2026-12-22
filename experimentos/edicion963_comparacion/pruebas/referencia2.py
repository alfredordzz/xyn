"""Implementacion minima para comprobar casos2.json (reglas con cambio.md). Uso: python3 referencia2.py"""
import copy, csv, datetime as dt, json, re, sys
from decimal import Decimal as D, ROUND_HALF_UP

CAM = {"C1": ("Laredo", D(9000), 12), "C2": ("Saltillo", D(3500), 6), "C3": ("Laredo", D(3500), 4)}
COLS = {"tarimas": ["Tarima", "Destino", "Peso", "Tipo"], "pesadas": ["Tarima", "Peso", "Fecha"], "pesadas_lb": ["Tarima", "Peso", "Fecha"], "tarifas": ["Destino", "Costo", "Minimo", "Cotizada"]}
LIBRA = D("0.45359237"); VALE = {"seca": 7, "refrigerada": 2}
BASE = dt.date(2026, 12, 20)

class Malo(Exception): pass

def numero(t, lo, hi, factor=D(1)):
    if re.fullmatch(r"\d+", t): v = D(t)
    elif re.fullmatch(r"[1-9]\d{0,2}[.,]\d{3}", t): raise Malo("dos lecturas")
    elif re.fullmatch(r"\d+[.,]\d+", t): v = D(t.replace(",", "."))
    elif re.fullmatch(r"[1-9]\d{0,2}(,\d{3})+\.\d+", t): v = D(t.replace(",", ""))
    elif re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+,\d+", t): v = D(t.replace(".", "").replace(",", "."))
    else: raise Malo("numero")
    v *= factor
    if not lo <= v <= hi: raise Malo("limites")
    return v

def fecha(t, hoy):
    try:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", t): f = dt.date.fromisoformat(t)
        else:
            m = re.fullmatch(r"(\d\d?)/(\d\d?)/(\d{4})", t)
            if not m: raise Malo("fecha")
            a, b, y = map(int, m.groups()); s = set()
            for d_, m_ in ((a, b), (b, a)):
                try: s.add(dt.date(y, m_, d_))
                except ValueError: pass
            if len(s) != 1: raise Malo("fecha")
            f = s.pop()
    except ValueError: raise Malo("fecha")
    n = (f - BASE).days
    if n > hoy: raise Malo("futura")
    return n

def leer(tabla, hoy, rs):
    """None si falla el encabezado; si no, (filas, rechazos)."""
    h = rs[0].lstrip("\ufeff") if rs else ""
    sep = max(",;\t", key=h.count)
    part = lambda r: [c.strip() for c in next(csv.reader([r], delimiter=sep), [])]
    h = part(h); cols = COLS[tabla]
    if any(h.count(c) != 1 for c in cols): return None
    filas, rech, claves = [], [], []
    for n, r in enumerate(rs[1:], 2):
        c = part(r)
        if not any(c): continue
        if len(c) != len(h): 
            rech.append(n); 
            i = h.index(cols[0]); claves.append(c[i] if i < len(c) else ""); continue
        f = dict(zip(h, c)); k = f[cols[0]]; claves.append(k)
        try:
            if not k or k.startswith("#"): raise Malo("clave")
            if tabla == "tarimas":
                if not f["Destino"] or f["Destino"].startswith("#"): raise Malo("destino")
                
                if f["Tipo"] not in VALE: raise Malo("tipo")
                v = (f["Destino"], numero(f["Peso"], 1, 2000) if f["Peso"] else None, f["Tipo"])
            elif tabla in ("pesadas", "pesadas_lb"): v = (numero(f["Peso"], 1, 2000, LIBRA if tabla == "pesadas_lb" else D(1)), fecha(f["Fecha"], hoy))
            else: v = (numero(f["Costo"], 0, 100) if f["Costo"] else None, fecha(f["Cotizada"], hoy), numero(f["Minimo"], 0, 50000) if f["Minimo"] else D(0))
            filas.append((n, k, v))
        except Malo: rech.append(n)
    rech += [n for n, k, _ in filas if claves.count(k) > 1]
    return [(k, v) for _, k, v in filas if claves.count(k) == 1], sorted(set(rech))

class Ref:
    def __init__(s): s.hist = []; s.e = s.cero()
    def cero(s): return dict(dia=1, t={}, p={}, f={}, cam={}, sal={}, rech=[], ign=[], aviso=False)
    def paso(s, ev):
        antes = copy.deepcopy(s.e)
        n, *a = ev
        if n == "Deshacer":
            if s.hist: s.e = s.hist.pop(); s.e["aviso"] = False
            else: s.e["aviso"] = True
            return
        if n == "Reiniciar": s.hist = []; s.e = s.cero(); return
        ok = s.hacer(n, a)
        if ok: s.hist.append(antes); s.e["aviso"] = False
        else: s.e["aviso"] = True
    def fuera(s, t): return s.e["cam"].get(t) in s.e["sal"]
    def en(s, c): return [t for t, x in s.e["cam"].items() if x == c]
    def hacer(s, n, a):
        e = s.e
        if n.startswith("cargar_"):
            tb = n[7:]; r = leer(tb, e["dia"], a[0]); e["ign"] = []
            if r is None: e["rech"] = [1]; return False
            filas, e["rech"] = r
            if not filas: return False
            if tb == "tarimas":
                e["ign"] = [k for k, _ in filas if s.fuera(k)]
                nv = {k: v for k, v in e["t"].items() if s.fuera(k)}
                nv.update({k: v for k, v in filas if k not in nv})
                for k in list(e["cam"]):
                    if k not in nv or nv[k][0] != e["t"][k][0]: del e["cam"][k]
                e["t"] = nv
            elif tb in ("pesadas", "pesadas_lb"):
                for k, (w, f) in filas:
                    if k not in e["t"] or s.fuera(k): e["ign"].append(k)
                    elif k not in e["p"] or f >= e["p"][k][1]: e["p"][k] = (w, f)
            else:
                for k, (c, f, mi) in filas:
                    if k not in e["f"] or f >= e["f"][k][1]: e["f"][k] = (c, f, mi)
            return True
        if n == "AvanzarDia": e["dia"] += 1; return True
        if n == "Despachar":
            c = a[0]
            if c not in CAM or c in e["sal"]: return False
            r = s.camion(c)
            if r["motivos"]: return False
            e["sal"][c] = (r["peso"], r["costo"], {t: s.plan(t)[0] for t in s.en(c)}); return True
        t = a[0]
        if t not in e["t"] or s.fuera(t): return False
        if n == "Asignar":
            c = a[1]
            if c not in CAM or c in e["sal"] or CAM[c][0] != e["t"][t][0] or len(s.en(c)) >= CAM[c][2]: return False
            e["cam"][t] = c; return True
        if n == "Quitar": return e["cam"].pop(t, None) is not None
        if n == "Pesar":
            w = D(str(a[1]))
            if not 1 <= w <= 2000: return False
            e["p"][t] = (w, e["dia"]); return True
        raise ValueError(n)
    def plan(s, t):
        e = s.e
        if s.fuera(t): return e["sal"][e["cam"][t]][2][t], "bascula"
        if t in e["p"]:
            w, f = e["p"][t]; return [w], "bascula" if e["dia"] - f <= VALE[e["t"][t][2]] else "vencida"
        w = e["t"][t][1]; return ([w], "declarado") if w is not None else ([], "falta")
    def camion(s, c):
        e = s.e; ts = s.en(c); r = dict(camion=c, despachado=c in e["sal"], posiciones=len(ts))
        if c in e["sal"]: return r | dict(peso=e["sal"][c][0], costo=e["sal"][c][1], motivos=[])
        ps = [s.plan(t) for t in ts]
        peso = [] if any(not p for p, _ in ps) else [sum((p[0] for p, _ in ps), D(0))]
        co, f, mi = e["f"].get(CAM[c][0], (None, 0, 0)); m = []
        if not ts: m.append("VACIO")
        if any(o in ("declarado", "falta") for _, o in ps): m.append("SIN_PESAR")
        if any(o == "vencida" for _, o in ps): m.append("PESADA_VENCIDA")
        if peso and peso[0] > CAM[c][1]: m.append("SOBREPESO")
        if co is None: m.append("SIN_TARIFA")
        elif e["dia"] - f > 30: m.append("TARIFA_VENCIDA")
        costo = [(max(peso[0] * co, mi) if ts else D(0)).quantize(D("0.01"), ROUND_HALF_UP)] if peso and co is not None and e["dia"] - f <= 30 else []
        return r | dict(peso=peso, costo=costo, motivos=m)
    def ver(s, sel):
        e = s.e; p = sel.split(".")
        if sel in ("dia", "aviso"): return e[sel]
        if sel == "ignoradas": return e["ign"]
        if sel == "rechazos": return e["rech"]
        if sel == "tarimas": return list(e["t"])
        if p[0] == "camiones": return s.camion(p[1])[p[2]]
        if len(p) == 2: return p[1] in e["t"]
        w, o = s.plan(p[1])
        return dict(tipo=e["t"][p[1]][2], destino=e["t"][p[1]][0], camion=e["cam"].get(p[1], ""), peso=w, de=o, despachada=s.fuera(p[1]))[p[2]]

def igual(sel, a, b):
    if sel.endswith("motivos"): return set(a) == set(b)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(igual("", x, y) for x, y in zip(a, b))
    if isinstance(a, (str, bool)) or isinstance(b, (str, bool)): return type(a) is type(b) and a == b
    return abs(D(str(a)) - D(str(b))) <= D("0.005")

def main():
    casos = json.load(open(__file__.rsplit("/", 1)[0] + "/casos2.json" if "/" in __file__ else "casos2.json", encoding="utf-8"))
    mal = 0; por = {}
    assert len({c["nombre"] for c in casos}) == len(casos), "nombres repetidos"
    for c in casos:
        r = Ref()
        for ev in c["pasos"]: r.paso(ev)
        por[c["regla"]] = por.get(c["regla"], 0) + 1
        for sel, v in c["espera"].items():
            try: x = r.ver(sel)
            except KeyError as k: x = f"no existe {k}"
            if not igual(sel, x, v): mal += 1; print("MAL", c["nombre"], sel, "referencia:", x, "caso:", v)
    print(len(casos), "casos;", sum(c["grave"] for c in casos), "graves;", mal, "diferencias")
    print(dict(sorted(por.items(), key=lambda q: (q[0][0], int(q[0][1:])))))
    return mal

if __name__ == "__main__": sys.exit(1 if main() else 0)
