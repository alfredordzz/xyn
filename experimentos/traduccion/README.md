# Dos pruebas de traducción

1. **Prosa:** un capítulo corto original en español (`prosa/original_es.md`), con rasgos que se asocian con Nabokov, traducido a 10 lenguas y retrotraducido al español a ciegas. La novela de Nabokov que se pidió sigue protegida por derechos de autor, así que el capítulo es propio.
2. **Código:** el punto de reorden de Xyn 9.25 (`codigo/punto_de_reorden.xyn`) traducido a 10 lenguajes, corrido contra la misma salida (`codigo/esperado.txt`), con tres trampas sembradas en cada uno (`codigo/trampas.py`) y retrotraducido a Xyn a ciegas.

| Archivo | Qué es |
|---|---|
| `prosa/rasgos.md` | Los 15 rasgos que se miden, escritos antes de traducir |
| `prosa/calificacion.md` | La calificación de las diez retrotraducciones |
| `codigo/resultado_trampas.txt` | Qué lenguaje rechaza cada trampa, y cuándo |
| `codigo/resultado_retro.txt` | Las diez retrotraducciones a Xyn: misma revisión y qué marcas usan |
| `retro/aN/` | Lo que recibió y escribió cada retrotraductor |
