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

# Gráficas de velas

```
python -m streamlit run velas.py --theme.base dark -- ANT
```

`velas.py` es otra pantalla y no necesita Xyn ni tus datos. Después de los dos guiones van las acciones que quieres ver, hasta seis; también se cambian en la pantalla. Muestra el último precio, el de fuera de horario, las velas de 1 día a toda la historia y el volumen.

- **Hueca o llena:** la vela contra su propia apertura. Hueca si cerró arriba.
- **Verde o roja:** la vela contra el cierre de la anterior.
- **El 0%** es el cierre anterior al periodo. En «Todo», si Yahoo no lo da, es la primera apertura.

Yahoo no entrega velas de un minuto de hace más de una semana, así que cada periodo ofrece solo los intervalos que existen. Para probarla sin internet: `python prueba_velas.py`.
