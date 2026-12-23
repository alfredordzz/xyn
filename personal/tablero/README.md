# Tablero de inversiones en pesos

```
python -m pip install streamlit plotly yfinance
python -m streamlit run tablero.py
```

Necesita Xyn instalado (`../README.md`) y tres archivos en la misma carpeta:

| Archivo | Qué tiene |
|---|---|
| `mis_compras.xyn` | Tus compras y el INPC. Es una copia de `../ejemplos/portafolio_yahoo.xyn` con tus datos; Git la ignora |
| `cuentas.xyn` | Las cuentas, en Xyn |
| `tablero.py` | La pantalla, en Python, porque Streamlit no abre archivos `.xyn` |

La ganancia se parte en dos. **Por la acción** es lo que habrías ganado si el dólar no se hubiera movido desde cada compra. **Por el dólar** es el resto. Las dos suman la ganancia total. La comisión cuenta en la primera.

No descuenta ventas, impuestos ni dividendos.
