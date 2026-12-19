"""Comprueba las búsquedas del pronóstico contra la referencia en Python, probando todas las combinaciones."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(RAIZ, 'herramientas', 'referencias'))
import pronostico_referencia as R
m = lambda d, met, **k: R.errores(d, R.un_paso(d, met, **k)[0])[0]
print('α simple con MAPE < 5 % en FX-10:', [i for i in range(1, 10) if m(R.D['FX-10'], 'SES', a=i / 10) < 5])
print('n del móvil con MAPE < 10 % en las tres:', [n for n in range(2, 13) if all(m(R.D[c], 'PM', n=n) < 10 for c in R.D)])
print('Holt con MAPE < 12.5 % en BD-22:', [(i, j) for i in range(1, 10) for j in range(1, 10) if m(R.D['BD-22'], 'Holt', a=i / 10, b=j / 10) < 12.5])
