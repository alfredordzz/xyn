# Peso camion

Queremos saber si el camión puede salir. `estado` es `bien` si el peso de todas las tarimas no pasa del tope del camión y `mal` si no.

Entrada de ejemplo:

```json
{
 "tope_kg": 10000,
 "tarimas": [
  {
   "folio": "T1",
   "peso": 4200,
   "unidad": "kg"
  },
  {
   "folio": "T2",
   "peso": 3900,
   "unidad": "kg"
  }
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
