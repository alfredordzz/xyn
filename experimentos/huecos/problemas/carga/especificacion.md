# Carga

Queremos saber si el trabajo de la semana cabe en los centros. `estado` es `bien` si en ningún centro las horas de sus órdenes pasan de sus horas disponibles y `mal` si no.

Entrada de ejemplo:

```json
{
 "centros": [
  {
   "nombre": "Torno",
   "horas": 40
  },
  {
   "nombre": "Fresa",
   "horas": 40
  }
 ],
 "ordenes": [
  {
   "folio": 1,
   "centro": "Torno",
   "piezas": 200,
   "minutos_por_pieza": 6
  },
  {
   "folio": 2,
   "centro": "Fresa",
   "piezas": 100,
   "minutos_por_pieza": 12
  }
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
