# Avanzar día suma una constante negativa
CAMBIOS = [("constante ULTIMO_DIA: Flotante = 5", "constante ULTIMO_DIA: Flotante = 5\nconstante AJUSTE_DIA: Flotante = -1"),
 ("            hoy: m.hoy + 1,\n            cambios: m.cambios ++ [cambio],", "            hoy: m.hoy + AJUSTE_DIA,\n            cambios: m.cambios ++ [cambio],")]
