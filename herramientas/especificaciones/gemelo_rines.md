# Gemelo digital: estado de máquinas de una planta de maquinado de rines

Todos los datos son inventados: planta, máquinas, tiempos y cantidades. No uses nombres de empresas reales.

## Qué es
Una herramienta con interfaz que muestra, sobre un plano 2D de la planta, el estado de cada máquina durante un turno de 8 horas, y simula hora por hora lo que producen. Sirve al supervisor de manufactura y al de mantenimiento para ver qué máquina está parada, por qué, cuánto rinde cada una (OEE) y cuál tiene el mantenimiento vencido.

## La planta
Dos líneas de maquinado de rines de aluminio, Línea A y Línea B. Cada línea tiene cinco operaciones en este orden, cada una con una máquina:
- OP10 Torno CNC: cara exterior
- OP20 Torno CNC: cara interior
- OP30 Centro de maquinado: barrenos de birlos y de válvula
- OP40 Prueba de fugas
- OP50 Balanceo y medición final

Clave de máquina: "A-OP10", "B-OP30", etc. Cada máquina tiene: ciclo ideal (segundos por rin), ciclo real (segundos por rin, igual o mayor al ideal), un scrap normal (cada cuántas piezas sale una mala), horas de husillo desde el último mantenimiento y un límite de horas para el preventivo. Inventa valores razonables y distintos por máquina (por ejemplo, ciclos de 60 a 150 s; límites de 160 a 400 h; alguna máquina que ya empiece cerca o por encima de su límite).

## Estados
Una máquina está en uno de estos estados:
- Corriendo
- Parada, con un motivo: falta de material, cambio de herramienta, falla mecánica o problema de calidad
- En mantenimiento, preventivo o correctivo

## El tiempo
El turno empieza en la hora 0 y termina en la hora 8. El botón «Avanzar 1 hora» simula una hora:
- Una máquina corriendo produce piso(3600 / ciclo real) rines en la hora. De ellos, son scrap piso(producidos / cada cuántas sale una mala); si su mantenimiento está vencido (horas de husillo mayores que su límite), su scrap se duplica. El resto son buenos. Suma 1 hora de husillo y 60 minutos corriendo.
- Una máquina parada o en mantenimiento no produce y suma 60 minutos detenida.
- Hay fallas programadas en los datos (por ejemplo: en la hora 3, B-OP30 se detiene por falla mecánica; en la hora 5, A-OP40 por problema de calidad). Se aplican al empezar esa hora, antes de producir, solo si la máquina está corriendo.
- En la hora 8 ya no se puede avanzar: la herramienta lo dice en un aviso.

## Lo que el usuario puede hacer
- Hacer clic en una máquina del plano para verla en un panel de detalle.
- En el panel: parar la máquina con uno de los cuatro motivos, arrancarla, mandarla a mantenimiento preventivo o correctivo, y terminar el mantenimiento. Terminar un mantenimiento pone las horas de husillo en 0 y deja la máquina corriendo.
- Reglas: no se puede arrancar una máquina que está en mantenimiento (hay que terminarlo); no se puede mandar a mantenimiento una máquina que ya está en mantenimiento; no se puede terminar un mantenimiento que no existe; arrancar una que ya corre no hace nada. Cuando una acción no se permite, el modelo no cambia y la herramienta muestra un aviso con el motivo.
- Avanzar 1 hora y reiniciar el turno (vuelve todo al estado inicial).
- Toda acción permitida queda en una bitácora (las más recientes arriba; se muestran las últimas 6).

## Lo que muestra
- Encabezado con indicadores de la planta: OEE de la planta, rines buenos del turno, scrap del turno, máquinas paradas, máquinas en mantenimiento, mantenimientos vencidos, y la hora del turno.
- El plano: las dos líneas, cada una como una fila de cinco máquinas unidas por flechas, cada máquina con su clave, su estado con color (verde corriendo, rojo parada, azul en mantenimiento), su OEE y una marca si su mantenimiento está vencido.
- El panel de la máquina elegida: nombre, estado y motivo, ciclo ideal y real, buenos y scrap, horas de husillo contra su límite, disponibilidad, rendimiento, calidad y OEE, y los botones de acción.

## OEE
Para una máquina, después de al menos una hora del turno:
- disponibilidad = minutos corriendo / minutos transcurridos del turno
- rendimiento = (rines producidos × ciclo ideal) / (minutos corriendo × 60); si no ha corrido, 0
- calidad = buenos / producidos; si no ha producido, 0
- OEE = disponibilidad × rendimiento × calidad
En la hora 0 todo vale 0 y se muestra como «sin datos». El OEE de la planta es el promedio del OEE de las diez máquinas. Los porcentajes se muestran redondeados a un decimal.
