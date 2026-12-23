# Cobertura

Queremos saber si un material alcanza. Cada día se consume lo mismo. Lo que llega un día ya se puede usar ese día. `estado` es `bien` si alcanza para todos los días que hay que cubrir y `mal` si no.

Entrada de ejemplo:

```json
{
 "material": "Resina",
 "existencia": 300,
 "consumo_diario": 100,
 "dias_a_cubrir": 5,
 "llegadas": [
  {
   "dia": 3,
   "piezas": 250
  }
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
