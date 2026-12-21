# Calibración de instrumentos de medición (datos inventados)

Una planta tiene 8 instrumentos de medición en 3 celdas (Torneado, Rectificado, Inspección final). Antes de usar un instrumento para liberar piezas, el metrólogo revisa si está apto. La herramienta muestra un tablero con todos los instrumentos y dice cuáles se pueden usar hoy.

## Datos de cada instrumento

- Clave (por ejemplo «CAL-01»), tipo (calibrador, micrómetro o indicador) y celda.
- **Tolerancia** del instrumento: el error máximo permitido. Los calibradores e indicadores la tienen en milímetros (mm); los micrómetros, en micras (µm; 1 mm = 1000 µm).
- **Error medido** en la última calibración: lo que el laboratorio midió contra el patrón, en la misma unidad que su tolerancia. Vale **90 días** desde el día en que se calibró.
- **Incertidumbre** del certificado del laboratorio: la reporta el laboratorio en el certificado. A veces el certificado todavía no llega y la incertidumbre **no se sabe** (no es cero).

## Regla

Un instrumento está **APTO** si:
- su calibración está vigente (no han pasado más de 90 días), y
- se conoce la incertidumbre, y
- el error medido (en valor absoluto) más la incertidumbre no pasa de la tolerancia.

Si no, su estado es, en este orden:
1. **VENCIDO**: la calibración tiene más de 90 días. No se usa su error viejo para nada.
2. **SIN CERTIFICADO**: falta la incertidumbre. No se puede decidir.
3. **RETIRAR**: el error más la incertidumbre pasa de la tolerancia.

## Eventos

- **Seleccionar** un instrumento: muestra su detalle.
- **Calibrar** el instrumento seleccionado: el laboratorio lo mide hoy. El nuevo error medido sale de una tabla del laboratorio (inventada) por instrumento; la fecha de calibración es hoy. Calibrar no cambia la incertidumbre del certificado.
- **Llegó certificado** del instrumento seleccionado: el laboratorio reporta su incertidumbre (de una tabla inventada).
- **Avanzar día** y **Avanzar semana**: el reloj de días avanza 1 o 7.
- **Deshacer** el último cambio y **Reiniciar** a los datos iniciales.

## Datos iniciales (hoy es el día 1)

Inventa 8 instrumentos de forma que al empezar haya al menos: 4 aptos, 1 vencido, 1 sin certificado y 1 para retirar, y que al menos uno venza dentro de los próximos 14 días. Al menos 2 son micrómetros (en µm).

## Pantalla

- Una tarjeta por instrumento con su clave, celda, estado con color (apto verde, vencido gris, sin certificado morado, retirar rojo) y los días que le quedan de vigencia.
- Un indicador por celda: cuántos instrumentos aptos tiene.
- El detalle del seleccionado: su cuenta («error 0.012 mm + incertidumbre 0.005 mm = 0.017 mm, tolerancia 0.020 mm»), de dónde viene cada número (medido, reportado) y si algo está vencido o falta.
