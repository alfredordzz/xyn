"""Mide qué errores sembrados atrapan las propiedades propias de una herramienta y sus pruebas ocultas.

Uso: python3 scripts/medir_pruebas.py datos_maestros|pronostico_demanda [otra_version.xyn]
Las pruebas ocultas las escribió un agente que solo vio la especificación, la interfaz y la guía."""
import os, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import xyn, verificar_js


def sin_propiedades(src):
    out, dentro = [], False
    for l in src.split('\n'):
        if l.startswith('propiedad '):
            dentro = True; continue
        if dentro and (l.strip() == '' or l[0] in ' \t'):
            continue
        dentro = False; out.append(l)
    return '\n'.join(out)

def con_ocultas(src):
    return xyn.unir_pruebas(src, open(OCULTAS).read())

def fallan(src):
    xyn.compilar(src)
    out, _, _ = verificar_js.revisar(src)
    return sum(1 for o in out if o[1] is not None), len(out)

"""Veinte errores sembrados en la herramienta de datos maestros, uno por archivo."""
DATOS = [
 ('M01', 'proveedor vacío con severidad Media', 'Revision { campo: "proveedor", falta: mt.proveedor == "", severidad: "Alta" }', 'Revision { campo: "proveedor", falta: mt.proveedor == "", severidad: "Media" }'),
 ('M02', 'no revisa el tiempo de entrega', 'falta: mt.entrega == ENTREGA_FALTA, severidad', 'falta: mt.entrega < ENTREGA_FALTA, severidad'),
 ('M03', 'campo «parte» en lugar de «parte del proveedor»', 'Revision { campo: "parte del proveedor"', 'Revision { campo: "parte"'),
 ('M04', 'proveedor vacío cuenta como inexistente', 'si mt.proveedor != "" y no existe(ps, mt.proveedor)]', 'si no existe(ps, mt.proveedor)]'),
 ('M05', 'duplicado seguro con parte vacía', 'a.proveedor != "" y a.parte != "" y a.proveedor == b.proveedor', 'a.proveedor != "" y a.proveedor == b.proveedor'),
 ('M06', 'posible duplicado aunque sea seguro', 'na != "" y na == normalizar(b.descripcion) y no duplicado_seguro(a, b)', 'na != "" y na == normalizar(b.descripcion)'),
 ('M07', 'posible duplicado con descripción vacía', 'na != "" y na == normalizar(b.descripcion) y no duplicado_seguro(a, b)', 'na == normalizar(b.descripcion) y no duplicado_seguro(a, b)'),
 ('M08', 'normalizar sin mayúsculas', 'juntar(palabras(mayusculas(t)), " ")', 'juntar(palabras(t), " ")'),
 ('M09', 'normalizar sin quitar espacios', 'juntar(palabras(mayusculas(t)), " ")', 'mayusculas(t)'),
 ('M10', 'unidad válida sin contar mayúsculas', 'u es "PZA" | "KG" | "M" | "LT"', 'mayusculas(u) es "PZA" | "KG" | "M" | "LT"'),
 ('M11', 'proveedor bloqueado también en materiales no activos', 'si mt.estado == "Activo" y bloqueado(ps, mt.proveedor)]', 'si bloqueado(ps, mt.proveedor)]'),
 ('M12', 'proveedor repetido con dueño «Sin dueño»', '"Media", "Compras")', '"Media", "Sin dueño")'),
 ('M13', 'duplicado seguro en las dos direcciones', 'si a.clave < b.clave y duplicado_seguro(a, b)]', 'si a.clave != b.clave y duplicado_seguro(a, b)]'),
 ('M14', 'dueño vacío sin «Sin dueño»', 'si mt.dueno == "" entonces "Sin dueño" sino mt.dueno', 'mt.dueno'),
 ('M15', 'orden sin el orden de campos', 'h.clave, h.regla, rango_campo(h.campo), h.otro]', 'h.clave, h.regla, h.otro]'),
 ('M16', 'Media después de Baja en el orden', '"Media" -> 1\n', '"Media" -> 2.5\n'),
 ('M17', 'índice: la pareja cuenta solo para la clave menor', 'h.regla != 7 y (h.clave == clave o ((h.regla == 3 o h.regla == 4) y h.otro == clave))', 'h.regla != 7 y h.clave == clave'),
 ('M18', 'posible duplicado con severidad Baja', 'hallazgo(4, a.clave, "", b.clave, "Media", dueno_de(a))', 'hallazgo(4, a.clave, "", b.clave, "Baja", dueno_de(a))'),
 ('M19', 'regla 1 sin «Sin dueño»', 'r.severidad, dueno_de(mt)) para r en revisiones(mt)', 'r.severidad, mt.dueno) para r en revisiones(mt)'),
 ('M20', 'proveedor repetido sin normalizar', 'si a.codigo < b.codigo y normalizar(a.nombre) == normalizar(b.nombre)]', 'si a.codigo < b.codigo y a.nombre == b.nombre]'),
]

PRONOSTICO = [
 ('P01', 'promedio móvil entre n + 1', 'suma(ventana(d, min(k, MESES), n)) / (n / UN_MES) }', 'suma(ventana(d, min(k, MESES), n)) / (n / UN_MES + 1) }'),
 ('P02', 'promedio móvil empieza un mes tarde', '     si k >= n]', '     si k > n]'),
 ('P03', 'suavizamiento con α y 1 − α al revés', 'a * x + (1 - a) * f para x en resto', '(1 - a) * x + a * f para x en resto'),
 ('P04', 'Holt con tendencia inicial 0', 'tend: (d2 - d1) / UN_MES }', 'tend: 0 pz/meses }'),
 ('P05', 'Holt futuro sin multiplicar por h', 'valor: e.nivel + (h * UN_MES) * e.tend }', 'valor: e.nivel + UN_MES * e.tend }'),
 ('P06', 'Holt con tendencia contra la demanda', 'tend: b * (nivel - e.nivel)', 'tend: b * (x - e.nivel)'),
 ('P07', 'estacional desfasado un mes', 'Punto { mes: k + 13, valor: x }', 'Punto { mes: k + 12, valor: x }'),
 ('P08', 'sesgo con el signo al revés', 'promedio_pz([q.pron - q.real para q en ps])', 'promedio_pz([q.real - q.pron para q en ps])'),
 ('P09', 'MAPE sin pasar a porcentaje', 'para q en ps]) * 100', 'para q en ps])'),
 ('P10', 'meses de prueba desde el 32', 'p.mes >= PRUEBA_DESDE', 'p.mes > PRUEBA_DESDE'),
 ('P11', 'MAPE dividido entre el pronóstico', 'abs(q.real - q.pron) / q.real)', 'abs(q.real - q.pron) / q.pron)'),
 ('P12', 'promedio móvil futuro con una ventana vieja', 'ventana(d, min(k, MESES), n)', 'ventana(d, min(k, MESES - 1), n)'),
]

HERRAMIENTAS = {'datos_maestros': DATOS, 'pronostico_demanda': PRONOSTICO}

if __name__ == '__main__':
    # Uso: medir_pruebas.py <datos_maestros|pronostico_demanda> [otra_version.xyn]
    nombre = sys.argv[1] if len(sys.argv) > 1 else 'datos_maestros'
    HERRAMIENTA = os.path.join(RAIZ, 'herramientas', nombre + '.xyn')
    OCULTAS = os.path.join(RAIZ, 'herramientas', 'pruebas_ocultas', nombre + '.xyn')
    if len(sys.argv) > 2:
        f, n = fallan(con_ocultas(open(sys.argv[2]).read())); print(f'pruebas ocultas: fallan {f} de {n}'); sys.exit()
    s = open(HERRAMIENTA).read()
    f, n = fallan(con_ocultas(s)); print(f'herramienta sin errores: fallan {f} de {n} pruebas ocultas')
    corte = s.index('\nfn correr(')
    for clave, desc, a, b in HERRAMIENTAS[nombre]:
        assert s[:corte].count(a) == 1, clave
        t = s[:corte].replace(a, b) + s[corte:]
        fp, np_ = fallan(t); fo, no = fallan(con_ocultas(t))
        print(f'{clave} {desc}: propias {fp}/{np_} fallan · ocultas {fo}/{no} fallan')
