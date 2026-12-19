"""Mide qué errores sembrados atrapan las propiedades propias de una herramienta y sus pruebas ocultas.

Uso: python3 scripts/medir_pruebas.py            (datos maestros, sus 20 errores sembrados)
     python3 scripts/medir_pruebas.py <otra_version.xyn>   (solo corre las pruebas ocultas sobre esa versión)
Las pruebas ocultas las escribió un agente que solo vio la especificación, la interfaz y la guía."""
import os, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import xyn, verificar_js

HERRAMIENTA = os.path.join(RAIZ, 'herramientas', 'datos_maestros.xyn')
OCULTAS = os.path.join(RAIZ, 'herramientas', 'pruebas_ocultas', 'datos_maestros.xyn')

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
    return sin_propiedades(src) + '\n\n# ===== pruebas ocultas =====\n' + open(OCULTAS).read()

def fallan(src):
    xyn.compilar(src)
    out, _, _ = verificar_js.revisar(src)
    return sum(1 for o in out if o[1]), len(out)

"""Veinte errores sembrados en la herramienta de datos maestros, uno por archivo."""
M = [
 ('M01', 'proveedor vacío con severidad Media', 'Revision { campo: "proveedor", falta: mt.proveedor == "", severidad: "Alta" }', 'Revision { campo: "proveedor", falta: mt.proveedor == "", severidad: "Media" }'),
 ('M02', 'no revisa el tiempo de entrega', 'falta: mt.entrega == 0,', 'falta: mt.entrega < 0,'),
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

if __name__ == '__main__':
    if len(sys.argv) > 1:
        f, n = fallan(con_ocultas(open(sys.argv[1]).read()))
        print(f'pruebas ocultas: fallan {f} de {n}'); sys.exit()
    s = open(HERRAMIENTA).read()
    f, n = fallan(con_ocultas(s)); print(f'herramienta sin errores: fallan {f} de {n} pruebas ocultas')
    corte = s.index('\nfn correr(')
    for nombre, desc, a, b in M:
        t = s[:corte].replace(a, b) + s[corte:]
        fp, np_ = fallan(t); fo, no = fallan(con_ocultas(t))
        print(f'{nombre} {desc}: propias {fp}/{np_} fallan · ocultas {fo}/{no} fallan')
