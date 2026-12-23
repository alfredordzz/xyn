# Tablero de inversiones en pesos

```
python -m pip install streamlit plotly yfinance
python -m streamlit run tablero.py
```

Necesita Xyn instalado (`../README.md`) y tres archivos en la misma carpeta:

| Archivo | Qué tiene |
|---|---|
| `mis_compras.xyn` | Tus compras, tus ventas y el INPC. Es una copia de `../ejemplos/portafolio_yahoo.xyn` con tus datos; Git la ignora |
| `cuentas.xyn` | Las cuentas, en Xyn |
| `tablero.py` | La pantalla, en Python, porque Streamlit no abre archivos `.xyn` |

La ganancia se parte en dos. **Por la acción** es lo que habrías ganado si el dólar no se hubiera movido desde cada compra. **Por el dólar** es el resto. Las dos suman la ganancia total. La comisión cuenta en la primera.

## Las secciones
- **Portafolio:** de dónde viene la ganancia, cuánto pesa cada acción, cómo ha cambiado y la comparación con haber puesto el mismo dinero, los mismos días, en el S&P 500.
- **Valuación:** P/E, márgenes, beta, dividendo y precio objetivo de los analistas.
- **Resultados:** próximos reportes y último estado de resultados de cada empresa.
- **Noticias:** las últimas de cada acción.

## Ventas
En `mis_compras.xyn`, junto a `TRANSACCIONES`:
```
VENTAS = [
    {"ticker": "XXX", "fecha": date(2026, 11, 10), "precio": 50.00, "titulos": 0.5, "comision": 0.10},
]
```
Se descuentan de lo que tienes, con costo promedio.

## El INPC sin escribirlo a mano
Si `INPC` está vacío y hay un token gratuito del INEGI, el tablero lo pide solo. El token va en `.streamlit/secrets.toml`, en la carpeta desde donde se abre el tablero, y nunca en el código:
```
INEGI_TOKEN = "tu-token"
```
Git ignora ese archivo.

No descuenta impuestos ni dividendos. No muestra el rendimiento anualizado ni el índice de Sharpe: con pocos meses de datos, esos números exageran.
