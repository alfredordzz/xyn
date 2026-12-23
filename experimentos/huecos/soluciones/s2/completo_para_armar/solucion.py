from fractions import Fraction


def numero(valor):
    """Número exacto y no negativo, o None si el dato falta o no sirve."""
    if isinstance(valor, bool):
        return None
    try:
        n = Fraction(str(valor))
    except (ValueError, ZeroDivisionError):
        return None
    return n if n >= 0 else None


def resolver(entrada: dict) -> dict:
    avisos = []
    producto = entrada["orden"]["producto"]
    piezas = numero(entrada["orden"].get("piezas"))
    if piezas is None:
        avisos.append("piezas de la orden no válidas")
        piezas = Fraction(0)

    necesario = {}
    for r in entrada["lista_de_materiales"]:
        if r["producto"] != producto:
            continue
        cantidad = numero(r.get("cantidad"))
        if cantidad is None:
            avisos.append(f"cantidad no válida de {r['componente']}")
            cantidad = Fraction(0)
        necesario[r["componente"]] = necesario.get(r["componente"], 0) + cantidad * piezas
    if not necesario:
        avisos.append(f"{producto} no tiene lista de materiales")

    # Solo cuenta lo disponible; lo retenido, en inspección, etc. no se puede usar.
    disponible = {}
    no_contado = []
    for r in entrada["inventario"]:
        if r["componente"] not in necesario:
            continue
        cantidad = numero(r.get("piezas"))
        situacion = str(r.get("situacion") or "").strip().lower()
        if situacion != "disponible" or cantidad is None:
            no_contado.append(r)
            continue
        disponible[r["componente"]] = disponible.get(r["componente"], 0) + cantidad

    faltantes = {
        c: float(n - disponible.get(c, 0))
        for c, n in necesario.items()
        if disponible.get(c, 0) < n
    }
    return {
        "estado": "mal" if faltantes or avisos else "bien",
        "faltantes": faltantes,
        "inventario_no_contado": no_contado,
        "avisos": avisos,
    }
