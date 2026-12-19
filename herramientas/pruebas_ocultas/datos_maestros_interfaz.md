# Interfaz de pruebas

Las pruebas se pegan al final de la herramienta, sin sus propiedades. Solo pueden usar esto. El archivo es `numeros: flotante`.

```
tipo Material = {
    clave: Texto,
    descripcion: Texto,
    unidad: Texto,
    proveedor: Texto,
    parte: Texto,
    precio: Flotante,
    entrega: Flotante,
    dueno: Texto,
    estado: Texto,
}
tipo Proveedor = { codigo: Texto, nombre: Texto, estado: Texto }
tipo Hallazgo = { regla: Flotante, clave: Texto, campo: Texto, otro: Texto, severidad: Texto, dueno: Texto }

fn materiales_base() -> Lista[Material]
    efectos: ninguno

fn proveedores_base() -> Lista[Proveedor]
    efectos: ninguno

# ---- normalizar textos
# Como dice la especificación: mayúsculas (con acento si lo tienen), sin espacios en las orillas y un solo
# espacio donde había varios. Funciona con cualquier texto (guía 9.18: mayusculas, palabras y juntar).
fn normalizar(t: Texto) -> Texto
    efectos: ninguno

fn hallazgos_de(ms: Lista[Material], ps: Lista[Proveedor]) -> Lista[Hallazgo]
    efectos: ninguno

# Sin materiales el índice es 0 (la especificación no dice; ver notas.md).
fn indice_de(ms: Lista[Material], ps: Lista[Proveedor]) -> Flotante
    efectos: ninguno
    asegura: resultado >= 0 y resultado <= 100

```
