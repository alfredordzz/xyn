# Ensayo antes de abrir los ocultos

Escrito el 22 de diciembre de 2026, antes de lanzarlo.

- **Problemas:** 5 de los 20 visibles, uno de cada grupo de 4 en orden, con la semilla `1dc1bff`: capacidad__estacion_con_retrabajo, explosion_materiales__reprogramar_recepciones, plan_maestro__lotes_y_disponible_para_prometer, secuencia__taller_con_rutas_distintas, tamano_lote__plan_costo_minimo.
- **Quiénes:** un agente nuevo con Xyn 10 y su guía, y otro con Python y cualquier biblioteca. Reciben la misma especificación, sin casos, fuentes ni referencias. Un tercer agente que no hace nada mide lo que cuesta solo arrancar.
- **Medidas:** tokens totales y casos que fallan.
- **Qué se hace después:** con 50 % o menos de los tokens de Python y sin más fallas graves, se abren los ocultos. Entre 50 % y 65 %, primero se mejora la guía o el motor. Con más de 65 %, se piensa de nuevo antes de gastarlos.
- **Límites:** son dos agentes, y Xyn se diseñó viendo estos problemas. El ensayo favorece a Xyn: si aquí sale mal, afuera saldrá peor.

# Resultado

| | Xyn 10 | Python |
|---|---:|---:|
| Casos que pasan, de 50 (27 graves) | 50 | 50 |
| Tokens totales | 96,743 | 76,523 |
| Tokens sin el arranque (55,487) | 41,256 | 21,036 |
| Llamadas a herramientas | 9 | 3 |
| Minutos | 22 | 1.3 |
| Renglones / piezas de las soluciones | 62 / 1,243 | 162 / 1,756 |

**Xyn gastó 126 % del total, o 196 % sin contar el arranque.** Pasa de 65 %: con la regla de arriba, no se abren los ocultos.

**Por qué, según lo que hizo cada agente**
1. **Comprobó en Python.** El agente de Xyn escribió además una referencia en Python de cada problema para comparar con entradas al azar. Resolvió todo dos veces. El de Python solo comprobó a fondo los dos difíciles.
2. **Dudó del optimizador, con razón.** Con decimales dio 293.749999 en vez de 293.75, y a veces ensuciaba la salida. Cambió esa solución por una cuenta exacta.
3. **Tropezó con el lenguaje.** `a, b = lista`, leer con punto un registro propio y el lugar de `continua`.
4. **Esperó.** El motor corría una entrada por proceso. Eso cuesta tiempo, no tokens.

Los puntos 2, 3 y 4 se corrigieron en el motor después del ensayo. No se ha medido cuánto ayudan.

**Una falla del criterio.** `criterio.md` compara tokens totales, y solo arrancar un agente cuesta 55 mil. Con problemas tan cortos, llegar a la mitad del total es imposible aunque Xyn no gastara nada. Si se llega a la comparación final, la medida principal será sin el arranque. Se anota antes de abrir los ocultos.

**Límites.** Es un agente por lado, y cuánto comprueba cada uno cambia mucho de una vez a otra. No prueba que Xyn cueste el doble; sí que no se ve ningún ahorro, en problemas que se usaron para diseñarlo.
