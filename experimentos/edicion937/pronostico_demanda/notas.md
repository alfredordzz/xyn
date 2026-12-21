# Notas: reglas de la edición 9.36 en el pronóstico de demanda

Resultado: `./verificar.sh salida/herramienta.xyn` compila (101 funciones) y pasan 47 de 47 propiedades: las 45 de antes, sin cambios, y 2 nuevas. Con los datos de ejemplo la herramienta muestra exactamente lo mismo: cada cambio de unidades multiplica o divide entre constantes que valen 1 (`UN_MES`, `UN_DECIMA`) o reemplaza un 10 escrito a mano por `DECIMAS_POR_UNO`, y en flotante x·1 y x/1 dan x exacto.

## Qué regla usé, dónde y por qué

### Unidades de medida: sí
`unidad pz, meses, decimas`.

- **pz**: la demanda de cada mes (`Refaccion.demanda: Lista[Flotante pz] medido`), el valor de un pronóstico (`Punto.valor`), el nivel de Holt, MAE, sesgo, el total a pedir (`total_futuro -> Flotante pz supuesto`) y el tope del eje (`tope`, `py`, `guia`, `segmentos`). La demanda va en piezas del mes y no en piezas/mes: así la suma de los seis meses da piezas, que es lo que el planeador pide.
- **meses**: `MESES`, `HORIZONTE`, `TOTAL_MESES`, `PRUEBA_DESDE`, `N_MIN`, `N_MAX`, `Punto.mes`, `Par.mes`, `EstadoHolt.mes`, `Candidato.n`, `Mundo.n`, los parámetros `n` y `t`. Constantes nuevas: `UN_MES = 1` y `MESES_POR_ANIO = 12`.
- **decimas**: `alfa10` y `beta10` en `Mundo`, `Candidato`, `pronosticos`, `candidato`, `simple`, `holt`, `estados_holt` y `paso_holt`, y además `D_MIN`, `D_MAX`. Constantes nuevas: `DECIMAS_POR_UNO = 10` y `UN_DECIMA = 1`. α y β se vuelven número puro una sola vez, dentro de `simple` y `paso_holt` (`a = alfa10 / DECIMAS_POR_UNO`).
- **La tendencia de Holt va en pz/meses** (`EstadoHolt.tend`). Por eso ahora se escriben a la vista `L + T·UN_MES`, `T = β·(L − L₋₁)/UN_MES + …` y `L(36) + (h·UN_MES)·T(36)`. Si alguien olvida la `h` o suma la tendencia al nivel sin el mes, no compila (trampas 02 y 03).
- **El promedio móvil divide entre `n / UN_MES`**, que es cuántos meses hay en la ventana como número puro. Antes dividía entre `n` y eso daba pz/meses.
- **Los botones de parámetros cuentan pasos.** `valor_param`, `minimo`, `maximo`, `texto_param` y `poner` mezclaban n (meses) y α (décimas) en un mismo `segun`, y eso no compila. Ahora trabajan en pasos sin unidad (`m.n / UN_MES`, `m.alfa10 / UN_DECIMA`) y `poner` regresa a la unidad de cada campo.
- **Gráfica**: `px(t)` recibe meses y `paso_x()` sale en 1/meses, así que su producto es un número puro para la pantalla. El ancho de la franja de prueba era un `6` escrito a mano. Ahora es `(MESES − PRUEBA_DESDE + UN_MES) · paso_x()`, que da lo mismo y sigue bien si cambia el periodo de prueba.
- **MAPE** queda sin dimensión (porcentaje = proporción × 100). No declaré una unidad `pct` porque no hay conversiones.
- **`promedio_pz`**: es nueva, para MAE y sesgo (ver «Lo que la guía no alcanzó», punto 4).

### Fechas y duraciones: no se pudo
`fecha` solo existe si se declara `dias`, y una fecha solo acepta que le sumen días: probé `unidad pz, meses, dias` y `fecha + meses` no compila. Esta herramienta cuenta meses del calendario, así que el mes del calendario (`Punto.mes`, `PRUEBA_DESDE`) y la duración en meses (`n`, `HORIZONTE`) comparten la unidad `meses`. El riesgo que esta regla atraparía aquí, usar una duración como si fuera un mes del calendario, sigue abierto: las trampas 15, 16 y 18 compilan. Dos de ellas las atrapan las propiedades y la 16 pasa.

### De dónde viene un número: sí
- **La historia es `medido`**: son salidas registradas del almacén, de meses cerrados. Está en `Refaccion.demanda`, en el parámetro `d` de `pronosticos`, `medidas`, `pares_prueba`, `candidato` y de cada método, en `demanda_de`, en `Par.real` y en la función nueva `real_del_mes`.
- **Todo pronóstico es `supuesto`**, y también lo que sale de él: `Punto.valor`, `Par.pron`, los tres campos de `Medidas`, `Candidato.mape`, `total_futuro`, `valores_dibujados` y `tope`. Una cuenta con la demanda medida da medido según la regla, así que el pronóstico se vuelve supuesto por el tope del campo `Punto.valor`. No hizo falta escribir `como supuesto`.
- **Dónde está el riesgo real en planta**: que un pronóstico entre como si fuera historia. Pasa con el «pronóstico rodante» (alargar la historia con el propio pronóstico) o cuando alguien rellena la fila «Demanda real» de los meses futuros. Eso infla el error con datos inventados y hace que el mejor método se elija contra sí mismo. El tope `medido` en el parámetro `d` lo impide (trampas 07 y 09), y también impide invertir real y pronóstico en un `Par`, lo que voltearía el signo del sesgo (trampa 08).
- No hay números `reportado`: la herramienta no recibe nada que alguien solo dijo, como un pedido anunciado por un cliente. Si un día el planeador pudiera escribir un ajuste a mano, ese campo sería `reportado` y no podría entrar como historia.

### Datos que vencen: no
La historia de meses cerrados no envejece: lo que se vendió en marzo de 2025 sigue siendo cierto. Lo que envejece es el total pronosticado de enero a junio de 2027, pero la herramienta no lo guarda: lo recalcula cada vez desde la historia. Para usar `vale N dias desde …` haría falta una fecha de carga en el mismo registro que la demanda. Agregar un campo a `Refaccion` rompería las pruebas escritas aparte que la construyen (`Refaccion { clave, nombre, demanda }`), y tampoco hay un `HOY` ni un reloj. Inventar una fecha de carga cambiaría lo que la herramienta hace.

El riesgo real en planta es otro y la regla no lo cubre: **un mes sin cerrar**. Si el mes 36 se carga a media quincena, su demanda es parcial: es medida, pero no está completa. Eso baja el pronóstico de todos los métodos y el total a pedir. Hoy los rótulos están fijos («jul a dic 2026», «ene a jun 2027») y suponen que el mes 36 está cerrado. Para cubrirlo haría falta algo como «mes cerrado», no vigencia.

### Quién cuenta y quién regresa el día: no aplica
No hay reloj en el modelo, ninguna función escribe `como medido` y ningún evento cuenta nada: el planeador solo elige refacción, método y parámetros. El anfitrión no declara `cuenta:` ni `regresa:`, y así debe quedar. La trampa 13 confirma que la regla sigue protegiendo: quien quiera «lavar» el pronóstico con `como medido` para meterlo como historia recibe `pron_de declara efectos: ninguno, pero usa: cuenta`.

### Interfaz de pruebas
No cambié nombres, parámetros ni lo que devuelven. Solo agregué unidades y origen:
- `Refaccion.demanda: Lista[Flotante pz] medido`
- `Punto = { mes: Flotante meses, valor: Flotante pz supuesto }`
- `Medidas = { mape: Flotante supuesto, mae: Flotante pz supuesto, sesgo: Flotante pz supuesto }`
- `pronosticos(d: Lista[Flotante pz] medido, metodo, n: Flotante meses, alfa10: Flotante decimas, beta10: Flotante decimas)`
- `medidas(d: Lista[Flotante pz] medido, pts)`

Una consecuencia buscada: una prueba externa que pase como historia una lista hecha con `p.valor` ya no compila. Las listas de números escritos o de variables de `para todo` siguen entrando.

### Propiedades nuevas
- «mostrar u ocultar el ajuste no cambia ningún número que decide: medidas, total y pronósticos»
- «la fila «Demanda real» de los meses 31 a 36 es la demanda medida de ese mes, y en 37 a 42 queda vacía»

## Errores reales encontrados
**Ninguno cambia los resultados con los datos de ejemplo.** No encontré un cálculo equivocado. Lo que sí apareció al poner las unidades son inconsistencias que estaban escondidas porque un mes y una décima «valían 1». Las arreglé:

1. **Holt sumaba la tendencia al nivel como si fueran lo mismo** (`L + T`, `β·(L − L₋₁)`). Da bien solo porque el paso es de un mes. Ahora el mes está escrito.
2. **El promedio móvil dividía piezas entre meses** (`suma / n`), así que el pronóstico salía en pz/meses.
3. **Los botones mezclaban n (meses) y α (décimas)** en `valor_param`, `minimo` y `maximo`. Funcionaba porque nadie mezcla n con α, pero ninguna regla lo impedía.
4. **El ancho de la franja de prueba era un `6` fijo**, desligado de `PRUEBA_DESDE` y `MESES`.

Una observación que no cambié porque la especificación no la define: en `medidas`, un mes con demanda 0 cuenta como 0 % de error en el MAPE. Con esos meses el MAPE baja y el mejor método podría elegirse por eso. Con los datos de ejemplo no hay meses en 0.

## Trampas (`borrador/trampa_*.xyn`)

| # | Archivo | Qué hace el programador | Resultado |
|---|---|---|---|
| 01 | trampa_01_alfa_sin_decimas | En `simple`, usa `alfa10` como α sin dividir entre 10 | **no compila**: «una acumulación junta pz con decimas·pz» |
| 02 | trampa_02_holt_sin_h | El pronóstico 37 a 42 de Holt es `L + T` para los seis meses (olvida la h) | **no compila**: «suma pz con pz/meses» |
| 03 | trampa_03_holt_tendencia_sin_mes | Vuelve a escribir la tendencia como `β·(L − L₋₁) + …`, sin el mes | **no compila**: «suma pz con pz/meses» (los números no cambian; es un error de dimensión) |
| 04 | trampa_04_total_promedio_mensual | El total a pedir se vuelve el promedio mensual (`/ HORIZONTE`) | **no compila**: «total_futuro promete pz y da pz/meses» |
| 05 | trampa_05_mae_relativo | MAE dividido entre la demanda (en proporción, no en piezas) | **no compila**: «promedio_pz espera xs en pz y recibe sin unidad». Con el `promedio` genérico compilaba; por eso agregué `promedio_pz` |
| 06 | trampa_06_mape_sin_dividir | El MAPE se vuelve el error absoluto, sin dividir entre la demanda ni multiplicar por 100 | **propiedad**: los números a mano y el MAPE del encabezado |
| 07 | trampa_07_pronostico_rodante_como_historia | Alarga la historia con el propio pronóstico y vuelve a pronosticar | **no compila**: «pronosticos acepta en d datos hasta medido, y recibe uno supuesto» |
| 08 | trampa_08_par_al_reves | Invierte real y pronóstico en `Par` (voltea el sesgo) | **no compila**: «el campo real acepta datos hasta medido, y recibe uno supuesto» |
| 09 | trampa_09_tabla_rellena_real | Rellena «Demanda real» de 37 a 42 con el pronóstico | **no compila**: «real_del_mes acepta en d datos hasta medido, y recibe uno supuesto» |
| 10 | trampa_10_mes_por_valor | En `valores_dibujados` escribe `p.mes` donde iba `p.valor` | **pasa**: `++` no revisa las unidades de los elementos, y los meses (≤ 42) nunca suben el tope |
| 11 | trampa_11_franja_un_mes_menos | Ancho de la franja `MESES − PRUEBA_DESDE` (un mes de menos) | **propiedad**: «las franjas cubren los meses 31 a 36…» |
| 12 | trampa_12_movil_divide_entre_meses | Vuelve a dividir el promedio móvil entre `n` | **no compila**: «valor se mide en pz y recibe pz/meses» |
| 13 | trampa_13_como_medido_para_lavar | Para «arreglar» la 07 escribe `p.valor como medido` | **no compila**: «pron_de declara efectos: ninguno, pero usa: cuenta» |
| 14 | trampa_14_alfa_mostrado_en_decimas | El encabezado muestra «α 3» en vez de «α 0.3» | **propiedad**: «el encabezado nombra la refacción y el método…» |
| 15 | trampa_15_prueba_desde_con_horizonte | Los meses de prueba empiezan en `MESES − HORIZONTE` (= 30, siete meses) | **propiedad**: los números a mano del encabezado. Las unidades no lo ven: mes del calendario y duración son los dos `meses` |
| 16 | trampa_16_candidatos_sin_n12 | El mejor método prueba n de 2 a 11 (olvida el 12) | **pasa**: n = 12 nunca es el mejor en estos datos, y `meses − meses` no distingue un rango mal contado |
| 17 | trampa_17_anio_sin_restar_mes | `nombre_mes` calcula el año con `t / 12` (diciembre sale del año siguiente) | **propiedad**: la tabla |
| 18 | trampa_18_estacional_con_horizonte | El estacional llega hasta `MESES + HORIZONTE − UN_MES` (= 41) | **propiedad**: estacional, meses del ajuste y otras |

Resumen: 18 trampas. 10 no compilan (01, 02, 03, 04, 05, 07, 08, 09, 12, 13), 6 las atrapa una propiedad (06, 11, 14, 15, 17, 18) y 2 pasan (10, 16). Ninguna trampa es de datos vencidos ni de reloj, porque la herramienta no los tiene. La 13 es lo más cercano: un evento que «cuenta» sin permiso.

## Lo que la guía no alcanzó o me confundió

1. **Dónde va el origen en una lista.** La guía dice que la unidad va dentro (`Lista[Flotante pz]`) y que «una lista lleva el origen de sus elementos», pero no dice dónde se escribe el origen de una lista. `Lista[Flotante pz medido]` da «se esperaba ']' y llegó 'medido'». Lo que compila, encontrado probando, es `Lista[Flotante pz] medido`.
2. **`fecha` solo existe para días.** Una herramienta mensual no tiene el par «cuándo / cuánto dura», así que un mes del calendario y una duración en meses se confunden sin aviso (trampas 15, 16 y 18). Haría falta algo como `fecha` para cualquier unidad de tiempo, o una unidad de calendario propia.
3. **Un parámetro sin unidad declarada borra la unidad al multiplicar.** Con `b: Flotante` y `x: Flotante pz`, `b * x` sale «sin unidad» y `b * x + tend` (pz + pz/meses) compila. Así era al principio la trampa 03: compilaba y pasaban las 47 propiedades. No hay forma de declarar un parámetro «sin dimensión» (α, β). Lo rodeé pasando α y β en décimas y dividiendo dentro de la función, porque un local sin dimensión sí se revisa.
4. **Un número sin dimensión que pasa por una función sin unidades sale «sin unidad».** `promedio([abs(r − f) / r …])` entraba en `mae: Flotante pz` sin error. En cambio, un pz/meses que pasa por la misma función sí conserva su unidad. La guía distingue «sin dimensión» de «sin unidad declarada», pero no dice que una función genérica convierte lo primero en lo segundo. Lo rodeé con `promedio_pz`.
5. **`++` entre listas no revisa las unidades de los elementos.** `xs ++ [p.mes]` entra en `Lista[Flotante pz]` (trampa 10). La guía dice que «los elementos de una lista también» piden la misma unidad, y eso vale para una lista literal, pero no para la unión con `++`.
6. **Porcentajes.** No hay forma de decir «porcentaje»: el MAPE queda sin dimensión y el × 100 no se revisa. Si alguien olvida el × 100, solo lo atrapan las propiedades.
7. **Vigencia sin tocar la interfaz.** `vale N dias desde …` pide la fecha en el mismo registro. Si el tipo con el dato está en la interfaz de pruebas, agregar esa fecha rompe a quien lo construye. La guía no dice cómo poner una vigencia en ese caso.
8. **Un mes abierto no es un dato vencido.** La guía cubre datos que envejecen, no datos incompletos (un mes medido a medias). En pronóstico de demanda ese es el riesgo más común, y ninguna regla lo expresa.
9. **Tiempo del verificador.** Una revisión tarda unos 55 s si corre sola y de 5 a 9 minutos si corren seis a la vez. Probar 18 trampas toma tiempo; no lo menciona la guía, que habla de «alrededor de un minuto».
