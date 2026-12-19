# Lo que la herramienta ofrece a las pruebas

No vas a ver el código de la herramienta. Tus pruebas se pegan al final de ella (sin sus propias propiedades) y se revisan juntas. Puedes usar estos tipos y funciones, que existen tal como se escriben aquí:

```
tipo Material = { clave: Texto, descripcion: Texto, unidad: Texto, proveedor: Texto, parte: Texto,
                  precio: Flotante, entrega: Flotante, dueno: Texto, estado: Texto }
tipo Proveedor = { codigo: Texto, nombre: Texto, estado: Texto }
tipo Hallazgo = { regla: Flotante, clave: Texto, campo: Texto, otro: Texto, severidad: Texto, dueno: Texto }

fn materiales_base() -> Lista[Material]        # los 24 materiales de la especificación, en su orden
fn proveedores_base() -> Lista[Proveedor]      # los 8 proveedores de la especificación, en su orden
fn normalizar(t: Texto) -> Texto               # la normalización de la especificación
fn hallazgos_de(ms: Lista[Material], ps: Lista[Proveedor]) -> Lista[Hallazgo]   # todos, ya ordenados
fn indice_de(ms: Lista[Material], ps: Lista[Proveedor]) -> Flotante             # sin redondear; 0 si no hay materiales
```

El archivo es `# numeros: flotante`. Los campos de un hallazgo: `regla` es el número de la regla; `clave` la clave del material o el código del proveedor; `campo` y `otro` son `""` cuando no aplican; `severidad` es "Alta", "Media" o "Baja"; `dueno` es el área o "Sin dueño" o "Compras". Los nombres de campo de la regla 1 están en la especificación.

No declares tipos ni funciones con esos nombres. Todos tus nombres propios deben empezar con `o_` para que no choquen con los de la herramienta.
