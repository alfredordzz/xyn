"""El banco, en Python. Hace lo mismo que cobol/MOVDIA.cbl y cobol/CIERRE.cbl, centavo por centavo.

Cada regla heredada tiene un nombre en REGLAS. Quitar una es una decisión del banco, no del programador.
"""
from dataclasses import dataclass, field
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

LARGO = 73
CENTAVO = Decimal("0.01")
TOPE = Decimal("999999999.99")   # lo que cabe en el saldo del maestro
REGLAS = {
    "trunca_promedio": "El saldo promedio se corta en centavos, no se redondea",
    "redondea_mitad_arriba": "El interés y la comisión redondean el medio centavo hacia afuera de cero",
    "trunca_retencion": "La retención se corta en centavos",
    "antiguedad_sin_signo": "La antigüedad resta años de dos dígitos y pierde el signo",
    "comision_7555": "La comisión es 75.55 antes de IVA, aunque el comentario diga 75.50",
    "totales_se_desbordan": "Los totales del reporte pierden los dígitos que no caben; el de comisiones, lo que pasa de 9,999.99",
    "saldo_se_desborda": "Un saldo que pasa de 999,999,999.99 pierde el primer dígito y casi todo el dinero, sin avisar",
    "traspaso_sin_regreso": "Si el destino de un traspaso no es válido, el dinero sale y no regresa",
}


def corta(x: Decimal, enteros: int) -> Decimal:
    """Guarda en un campo de COBOL: dos decimales sin redondear, y se pierden los dígitos de la izquierda que no caben."""
    x = x.quantize(CENTAVO, ROUND_DOWN)
    return (abs(x) % Decimal(10) ** enteros).copy_sign(x)


def redondea(x: Decimal) -> Decimal:
    return x.quantize(CENTAVO, ROUND_HALF_UP)


# ---------------------------------------------------------------- archivo maestro

def lee_comp3(b: bytes) -> Decimal:
    """Decimal empacado: un dígito por medio byte, y el último medio byte es el signo."""
    h = b.hex()
    return (Decimal(h[:-1]) / 100).copy_sign(Decimal(-1 if h[-1] == "d" else 1))


def escribe_comp3(x: Decimal, bytes_: int) -> bytes:
    digitos = f"{int(abs(x) * 100):0{bytes_ * 2 - 1}d}"
    return bytes.fromhex(digitos[-(bytes_ * 2 - 1):] + ("d" if x < 0 else "c"))


@dataclass
class Cuenta:
    numero: str
    nombre: bytes
    tipo: str        # A ahorro, C cheques, N nómina
    estado: str      # A activa, B bloqueada, C cancelada
    saldo: Decimal
    acumulado: Decimal
    apertura: str    # AAMMDD
    ultimo: str
    datos: bytes     # lo que significa depende del tipo

    @property
    def activa(self) -> bool:
        return self.estado == "A"

    @property
    def tasa(self) -> Decimal:
        return Decimal(self.datos[:6].decode()) / 10000

    def disponible(self, reglas) -> Decimal:
        x = self.saldo + (Decimal(self.datos[:7].decode()) if self.tipo == "C" else 0)
        return corta(x, 9) if "saldo_se_desborda" in reglas else x

    @classmethod
    def lee(cls, r: bytes) -> "Cuenta":
        t = lambda a, b: r[a:b].decode("latin-1")
        return cls(t(0, 8), r[8:38], t(38, 39), t(39, 40), lee_comp3(r[40:46]), lee_comp3(r[46:53]), t(53, 59), t(59, 65), r[65:73])

    def escribe(self) -> bytes:
        return (self.numero.encode() + self.nombre + (self.tipo + self.estado).encode() + escribe_comp3(self.saldo, 6)
                + escribe_comp3(self.acumulado, 7) + (self.apertura + self.ultimo).encode() + self.datos)


def lee_maestro(b: bytes) -> list[Cuenta]:
    return [Cuenta.lee(b[i:i + LARGO]) for i in range(0, len(b), LARGO)]


def escribe_maestro(cuentas: list[Cuenta]) -> bytes:
    return b"".join(c.escribe() for c in cuentas)


# ---------------------------------------------------------------- movimientos del día

def movimientos_del_dia(maestro: bytes, movimientos: str, fecha: str, reglas=REGLAS) -> tuple[bytes, str]:
    """Regresa el maestro nuevo y los rechazos."""
    cuentas = lee_maestro(maestro)
    por_numero: dict[str, Cuenta] = {}
    for c in cuentas:
        por_numero.setdefault(c.numero, c)
    rechazos = []
    for m in movimientos.splitlines():
        secuencia, numero, tipo, importe, destino = m[:6], m[6:14], m[14], Decimal(m[15:26]) / 100, m[26:34]
        motivo = aplica(por_numero, numero, tipo, importe, destino, fecha, reglas)
        if motivo:
            rechazos.append(f"{secuencia} {numero} {importe:>14,.2f} {motivo}\n")
    for c in cuentas:
        c.acumulado += c.saldo
    return escribe_maestro(cuentas), "".join(rechazos)


def aplica(cuentas: dict[str, Cuenta], numero: str, tipo: str, importe: Decimal, destino: str, fecha: str, reglas) -> str | None:
    """Mueve el dinero, o regresa el motivo del rechazo."""
    c = cuentas.get(numero)
    if c is None:
        return "CUENTA NO EXISTE"
    if not c.activa:
        return "CUENTA NO ACTIVA"
    if tipo not in "DRT":
        return "TIPO DESCONOCIDO"
    if tipo == "D":
        if not abona(c, importe, reglas):
            return "EXCEDE EL MAXIMO"
        c.ultimo = fecha
        return None
    if importe > c.disponible(reglas):
        return "FONDOS INSUFICIENTES"
    d = cuentas.get(destino)
    invalido = tipo == "T" and (d is None or not d.activa)
    if invalido and "traspaso_sin_regreso" not in reglas:
        return "DESTINO INVALIDO"
    if tipo == "T" and d is not c and not invalido and "saldo_se_desborda" not in reglas and d.saldo + importe > TOPE:
        return "EXCEDE EL MAXIMO"
    c.saldo -= importe
    c.ultimo = fecha
    if invalido:
        return "DESTINO INVALIDO"
    if tipo == "T":
        abona(d, importe, reglas)
    return None


def abona(c: Cuenta, importe: Decimal, reglas) -> bool:
    nuevo = c.saldo + importe
    if nuevo > TOPE and "saldo_se_desborda" not in reglas:
        return False
    c.saldo = corta(nuevo, 9)
    return True


# ---------------------------------------------------------------- cierre de mes

@dataclass
class Totales:
    interes: Decimal = field(default_factory=Decimal)
    retencion: Decimal = field(default_factory=Decimal)
    comision: Decimal = field(default_factory=Decimal)
    saldo: Decimal = field(default_factory=Decimal)


def antiguedad(c: Cuenta, hoy: str, reglas) -> int:
    if "antiguedad_sin_signo" in reglas:
        return abs(int(hoy[:2]) - int(c.apertura[:2]))
    return int(hoy[:2]) - int(c.apertura[:2])


def cierre_de_mes(maestro: bytes, hoy: str, dias: int, reglas=REGLAS) -> tuple[bytes, str]:
    """Regresa el maestro nuevo y el reporte."""
    cuentas, t, lineas = lee_maestro(maestro), Totales(), []
    fino = lambda x, regla: corta(x, 9) if regla in reglas else redondea(x)
    centavos = redondea if "redondea_mitad_arriba" in reglas else lambda x: x.quantize(CENTAVO)   # Python redondea el medio al par
    # los totales no guardan signo ni lo que pasa de su tamaño
    suma = (lambda a, b, enteros: abs(corta(a + b, enteros))) if "totales_se_desbordan" in reglas else (lambda a, b, enteros: a + b)
    for c in cuentas:
        promedio = fino(c.acumulado / dias, "trunca_promedio")
        interes = retencion = comision = Decimal(0)
        if c.activa and c.tipo == "A":
            tasa = c.tasa + (Decimal("0.25") if antiguedad(c, hoy, reglas) > 10 else 0)
            interes = centavos(promedio * tasa * dias / 36000)
            retencion = fino(interes * Decimal("0.20"), "trunca_retencion")
        if c.activa and c.tipo == "C" and promedio < 2000:
            comision = centavos(Decimal("75.55" if "comision_7555" in reglas else "75.50") * Decimal("1.16"))
        nuevo = c.saldo + interes - retencion - comision
        if abs(nuevo) > TOPE and "saldo_se_desborda" not in reglas:
            raise OverflowError(f"el saldo de la cuenta {c.numero} ya no cabe: {nuevo:,.2f}")
        c.saldo = corta(nuevo, 9)
        c.acumulado = Decimal(0)
        t.interes = suma(t.interes, interes, 7)
        t.retencion = suma(t.retencion, retencion, 7)
        t.comision = suma(t.comision, comision, 4)
        t.saldo += c.saldo
        lineas.append(f"{c.numero} {con_signo(promedio, 14)}{con_signo(interes, 12)}{con_signo(retencion, 12)}{comision:>9,.2f}{con_signo(c.saldo, 14)}")
    lineas += [f"INTERES     {t.interes:>12,.2f}", f"RETENCION   {t.retencion:>12,.2f}", f"COMISION    {t.comision:>12,.2f}", f"SALDO       {con_signo(t.saldo, 17)}"]
    return escribe_maestro(cuentas), "".join(x.rstrip() + "\n" for x in lineas)


def con_signo(x: Decimal, ancho: int) -> str:
    """Los números negativos de COBOL llevan el signo al final."""
    return f"{abs(x):>{ancho},.2f}{'-' if x < 0 else ' '}"
