# Completo para armar

Queremos saber si una orden ya se puede armar. `estado` es `bien` si hay piezas suficientes de todos los componentes de su producto y `mal` si no.

Entrada de ejemplo:

```json
{
 "orden": {
  "producto": "Bomba A",
  "piezas": 10
 },
 "lista_de_materiales": [
  {
   "producto": "Bomba A",
   "componente": "Carcasa",
   "cantidad": 1
  },
  {
   "producto": "Bomba A",
   "componente": "Tornillo",
   "cantidad": 8
  },
  {
   "producto": "Bomba B",
   "componente": "Carcasa",
   "cantidad": 2
  }
 ],
 "inventario": [
  {
   "componente": "Carcasa",
   "piezas": 12,
   "situacion": "disponible"
  },
  {
   "componente": "Tornillo",
   "piezas": 100,
   "situacion": "disponible"
  }
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
