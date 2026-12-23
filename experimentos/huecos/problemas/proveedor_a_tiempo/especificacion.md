# Proveedor a tiempo

Queremos saber si un proveedor cumple. Un pedido llegó a tiempo si se recibió a más tardar el día prometido. `estado` es `bien` si la parte de pedidos a tiempo es al menos la meta y `mal` si no.

Entrada de ejemplo:

```json
{
 "hoy": "2026-03-20",
 "meta": 0.75,
 "pedidos": [
  {
   "folio": 1,
   "prometida": "2026-03-02",
   "recibida": "2026-03-01"
  },
  {
   "folio": 2,
   "prometida": "2026-03-05",
   "recibida": "2026-03-05"
  },
  {
   "folio": 3,
   "prometida": "2026-03-09",
   "recibida": "2026-03-12"
  },
  {
   "folio": 4,
   "prometida": "2026-03-12",
   "recibida": "2026-03-11"
  }
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
