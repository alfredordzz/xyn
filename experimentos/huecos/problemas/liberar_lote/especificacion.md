# Liberar lote

Queremos saber si un lote se libera. De cada lote se mide una muestra de piezas. `estado` es `bien` si todas las medidas están entre el mínimo y el máximo, incluidos, y `mal` si no.

Entrada de ejemplo:

```json
{
 "lote": "L-204",
 "piezas": 500,
 "muestra": 5,
 "minimo": 9.9,
 "maximo": 10.1,
 "medidas": [
  10.0,
  9.95,
  10.02,
  10.1,
  9.98
 ]
}
```

Resultado: `{"estado": "bien"}`. Puedes agregar otras llaves.
