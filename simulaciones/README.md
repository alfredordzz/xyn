# Simulaciones de migración

Empresas inventadas con programas viejos que sí corren. Cada una se pasa a un lenguaje moderno sin que cambie un byte, y después se busca qué errores traía el original y quién tiene que decidir sobre ellos.

| Carpeta | Empresa | De | A |
|---|---|---|---|
| `banco/` | Banco del Cerro | COBOL | Python |
| `refacciones/` | Refacciones El Pino | GW-BASIC | TypeScript |

## Verlas en pantalla
```
python -m pip install streamlit plotly
python -m streamlit run tablero.py --theme.base dark
```
No necesita COBOL, BASIC ni Node. Lo que escribas en «Decisiones» se guarda en `mis_decisiones_*.json`, en esta carpeta, y Git lo ignora.
