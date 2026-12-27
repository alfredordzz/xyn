# Simulaciones de migración

Empresas inventadas con programas viejos que sí corren. Cada una se pasa a un lenguaje moderno sin que cambie un byte, y después se busca qué errores traía el original y quién tiene que decidir sobre ellos.

| Carpeta | Empresa | De | A |
|---|---|---|---|
| `banco/` | Banco del Cerro | COBOL | Python |
| `refacciones/` | Refacciones El Pino | GW-BASIC | TypeScript |

## Verlas en pantalla
```
python -m pip install streamlit plotly
python -m streamlit run tablero.py
```
Cada empresa cabe en una página: qué tanto coinciden las dos versiones y las cuatro diferencias principales. Abajo, en «Ver más», están los errores, el código completo y las decisiones.

Corre los comandos dentro de esta carpeta, para que tome los colores de `.streamlit/config.toml`. No necesita COBOL, BASIC ni Node. Lo que escribas en «Decisiones» se guarda en `mis_decisiones_*.json`, en esta carpeta, y Git lo ignora.
