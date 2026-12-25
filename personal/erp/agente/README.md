# Un agente chico que vive en el ERP

El esqueleto, las pruebas y esta guía los preparó Claude. **El agente lo escribe Alfredo.** Sigue la idea del taller de Tejas Kumar: empezar con un bucle vacío y agregar cada pieza solo cuando algo falla.

```
python prueba_agente.py
```
Dice en qué paso vas. El modelo de esas pruebas es de mentira: no usa internet, no cuesta y revisa que cada llamada esté bien armada.

Todo se escribe en `agente.py`, donde dice «esto lo escribes tú». Son unas 60 líneas. En cada paso, primero corre la prueba y lee la falla.

## Paso 1. Platica y se acuerda
**La falla:** el modelo no recuerda nada. Cada llamada empieza de cero.

**Lo que escribes:** `dile`. Agrega el mensaje a `self.historia`, llama a `self.cliente.messages.create(...)`, guarda la respuesta en la historia y regresa su texto.

- La llamada lleva `model`, `max_tokens`, `system` y `messages`.
- Un mensaje es `{"role": "user", "content": "hola"}`. Lo que contesta el modelo se guarda con `"role": "assistant"` y `"content": respuesta.content`, sin tocarlo.
- `respuesta.content` es una lista de bloques. Los de texto tienen `bloque.type == "text"` y `bloque.text`.

**Para explicarlo:** si la memoria no está en el modelo, ¿dónde está? ¿Qué pasa con el costo cuando la plática crece?

## Paso 2. Tiene ojos
**La falla:** pregúntale qué falta comprar y lo inventa, porque no ve el ERP.

**Lo que escribes:** tres diccionarios en `HERRAMIENTAS` y el método `usa`, que las corre.

| Herramienta | Recibe | De dónde sale |
|---|---|---|
| `pedidos_pendientes` | nada | `self.empresa.pendientes()` y `self.empresa.estado.pedidos[folio]` |
| `que_comprar` | nada | `self.empresa.que_comprar()` |
| `ultima_compra` | `clave` | `self.empresa.estado.compras`, un diccionario de folio a compra |

- Cada herramienta tiene `name`, `description` e `input_schema`. El esquema de una que recibe `clave` es `{"type": "object", "properties": {"clave": {"type": "string"}}, "required": ["clave"]}`.
- `texto(...)` convierte lo que sea en texto. No mandes todo: elige lo que sirve para decidir.
- `usa` regresa dos cosas: el texto y si fue un error. Nunca se cae.

**Para explicarlo:** ¿por qué el error le sirve más al modelo que a ti? ¿Qué cosa no puede ver este agente, y cómo se notaría?

## Paso 3. Da vueltas
**La falla:** el modelo pide una herramienta y ahí se queda.

**Lo que escribes:** el bucle dentro de `dile`. Mientras `respuesta.stop_reason == "tool_use"`, corre lo que pidió, mándale los resultados y vuelve a llamar.

- Un bloque de herramienta tiene `bloque.type == "tool_use"`, `bloque.id`, `bloque.name` y `bloque.input`.
- Los resultados van juntos en **un solo** mensaje de `user`: una lista con un `{"type": "tool_result", "tool_use_id": ..., "content": ..., "is_error": ...}` por cada herramienta que pidió.
- Ahora la llamada también lleva `tools=HERRAMIENTAS`.

**Para explicarlo:** ¿en qué renglón exacto dejó de ser un chat y se volvió un agente?

## Paso 4. Tiene manos, y pide permiso
**La falla:** sabe qué falta, pero no puede anotarlo. Y si pudiera, nadie lo detendría.

**Lo que escribes:** la herramienta `comprar`, que recibe `clave`, `cantidad`, `proveedor`, `precio`, `moneda`, `llega` y, si es en dólares, `dolar`. Antes de anotar llama a `self.permiso(...)` con un texto que una persona entienda.

- Se anota con `self.empresa.compra(quien, fecha, proveedor, clave, cantidad, precio, llega, dolar=...)`. En `quien` pon que fue el agente.
- La unidad del artículo está en `self.empresa.estado.articulos[clave]["unidad"]`. `cantidad(100, "kg")` arma la cantidad.
- Si la persona dice que no, el modelo tiene que saberlo.
- No hagas una herramienta para autorizar. El ERP pide que las compras grandes las autorice otra persona, y así debe seguir.

**Para explicarlo:** hay dos frenos, tu permiso y la regla del ERP. ¿Cuál es muleta y cuál es amarra? ¿Qué pasaría si quitas cada uno?

## Paso 5. Sabe detenerse
**La falla:** un modelo que se atora puede dar vueltas para siempre, y cada vuelta cuesta.

**Lo que escribes:** al llegar a `self.tope` llamadas, `dile` se detiene y se lo dice a la persona. La plática tiene que poder seguir después.

**Para explicarlo:** ¿por qué el tope está en tu código y no en las instrucciones del modelo?

## Paso 6. Con el modelo de verdad
```
python -m pip install anthropic
python agente.py
```
Necesitas una clave de la API de Claude en la variable de entorno `ANTHROPIC_API_KEY`. **La clave no va en el código, ni en GitHub, ni en un chat.** Ponle un límite de gasto bajo en la consola.

Trabaja sobre `mis_agente.db`, una copia de la planta inventada que Git ignora. Bórrala para empezar de nuevo. Para ver lo que anota, desde `personal/erp`:
```
python -m streamlit run pantallas.py -- agente/mis_agente.db
```
Pídele «¿qué hay que comprar esta semana?» y «compra lo más urgente». Mejora `INSTRUCCIONES` con lo que veas fallar. Después haz una tabla con diez preguntas, lo que esperabas y lo que hizo: esa es tu evaluación, y es lo que más vale para enseñar.

**Para explicarlo:** ¿en qué se equivocó, cómo te diste cuenta y qué pieza lo arregló?
