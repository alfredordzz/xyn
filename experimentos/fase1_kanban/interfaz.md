# Interfaz de pruebas

Las pruebas se pegan al final de la herramienta, sin sus propiedades. Solo pueden usar esto. El archivo es `numeros: flotante`.

```
# numeros: flotante
unidad h, pz, cont, u
constante ANCHO: Flotante = 1300
constante ALTO: Flotante = 880
constante HORA_INICIO: Flotante = 0
constante HORA_FIN: Flotante = 8
constante VIGENCIA_CONTEO: Flotante = 2
constante VIGENCIA_CONSUMO: Flotante = 8
constante CAMBIO_PLAN: Flotante = 4
constante HORA_PARO: Flotante = 2
constante UNA_HORA: Flotante h = 1
constante FONDO: Texto = "#f4f1ea"
constante TINTA: Texto = "#22313f"
constante GRIS: Texto = "#7a8590"
constante GRIS_CLARO: Texto = "#dfe3e6"
constante BLANCO: Texto = "#ffffff"
constante VERDE: Texto = "#3f7d4e"
constante AMBAR: Texto = "#c98a1b"
constante ROJO: Texto = "#b23a30"
constante MORADO: Texto = "#6a4c93"
constante AZUL: Texto = "#2f5d8a"
constante PIZARRA: Texto = "#55606b"
# Lo que de verdad hay en el anaquel: piezas (con el contenedor abierto),
# contenedores que el almacén ya mandó y llegan en la siguiente hora, y las
# piezas que de verdad trae cada contenedor (el sistema puede no saberlo).
tipo Anaquel = { pz: Flotante pz, por_llegar: Flotante cont, pzc: Flotante pz/cont }

tipo Ubicacion = {
    clave: Texto,
    parte: Texto,
    pzc: Flotante pz/cont reportado o falta,
    maximo: Flotante cont,
    reorden: Flotante cont,
    llenos: Flotante cont medido vale VIGENCIA_CONTEO dias desde contado,
    contado: Flotante,
    por_unidad: Flotante pz/u,
    consumo: Flotante pz/h supuesto vale VIGENCIA_CONSUMO dias desde calculado,
    calculado: Flotante,
    en_camino: Flotante cont reportado,
    real: Anaquel
}

tipo Seleccion =
    | Ninguna
    | Elegida(Texto)

tipo Foto = { hora: Flotante reloj, ubicaciones: Lista[Ubicacion], aviso: Texto }

tipo Mundo = {
    hora: Flotante reloj,
    ubicaciones: Lista[Ubicacion],
    sel: Seleccion,
    historial: Lista[Foto],
    aviso: Texto
}

tipo Evento =
    | Seleccionar(Texto)
    | Avanzar
    | Contar
    | Surtir
    | Recalcular
    | Deshacer
    | Reiniciar

# Proyectados ahora y en la siguiente vuelta, o por qué no se pueden calcular.
tipo Proyeccion =
    | Proy(Flotante cont supuesto, Flotante cont supuesto)
    | ConteoVencido
    | ConsumoVencido
    | SinPiezas

tipo Estado =
    | EnOrden(Flotante cont supuesto)
    | Reponer(Flotante cont supuesto, Flotante cont supuesto)
    | Urgente(Flotante cont supuesto, Flotante cont supuesto)
    | Recontar
    | SinConsumo
    | SinDato

fn ubicaciones_iniciales() -> Lista[Ubicacion]
    efectos: ninguno

fn mundo_inicial() -> Mundo
    efectos: ninguno

# El plan de producción en unidades por hora: cambia en la hora 4.
fn plan_unidades(hora: Flotante) -> Flotante u/h supuesto
    efectos: ninguno

# Lo que de verdad produce la línea: sigue el plan, salvo un paro en la hora 2.
fn produccion_real(hora: Flotante) -> Flotante u/h
    efectos: ninguno

fn proyeccion(m: Mundo, ub: Ubicacion) -> Proyeccion
    efectos: ninguno

fn a_pedir(ub: Ubicacion, p: Flotante cont supuesto) -> Flotante cont supuesto
    efectos: ninguno
    asegura: resultado >= 1 cont

fn estado(m: Mundo, ub: Ubicacion) -> Estado
    efectos: ninguno

fn estados(m: Mundo) -> Lista[Estado]
    efectos: ninguno

fn pide(e: Estado) -> Bool
    efectos: ninguno

fn foto(m: Mundo) -> Foto
    efectos: ninguno

fn elegida(m: Mundo) -> Lista[Ubicacion]
    efectos: ninguno

# Lo que pasa en el anaquel durante una hora: llega lo que venía en camino y la
# línea consume lo que de verdad produjo.
fn consumir(ub: Ubicacion, hora: Flotante) -> Ubicacion
    efectos: ninguno

fn avanzar(m: Mundo) -> Mundo
    efectos: ninguno

# El surtidor cuenta los contenedores llenos del anaquel y pregunta al almacén
# lo que todavía viene en camino.
fn contar_ub(m: Mundo, ub: Ubicacion) -> Ubicacion
    efectos: cuenta

fn contar(m: Mundo) -> Mundo
    efectos: cuenta

# Lo que de verdad cabe para llegar al máximo, visto en el anaquel: con un
# consumo bien estimado es igual a lo que pide el sistema.
fn entregados(ub: Ubicacion) -> Flotante cont
    efectos: ninguno

fn surtir_ub(m: Mundo, ub: Ubicacion) -> Ubicacion
    efectos: cuenta

fn surtir(m: Mundo) -> Mundo
    efectos: cuenta

fn recalcular_ub(m: Mundo, ub: Ubicacion) -> Ubicacion
    efectos: recalcula

fn recalcular(m: Mundo) -> Mundo
    efectos: recalcula

fn deshacer(m: Mundo) -> Mundo
    efectos: regresa

fn actualizar(m: Mundo, e: Evento) -> Mundo
    efectos: cuenta, recalcula, regresa

fn nombre_estado(e: Estado) -> Texto
    efectos: ninguno

fn color_estado(e: Estado) -> Texto
    efectos: ninguno

# Los renglones de texto que la tarjeta muestra debajo del estado.
fn renglones(ub: Ubicacion, e: Estado) -> Lista[Texto]
    efectos: ninguno

fn nivel(e: Estado) -> Lista[Flotante cont supuesto]
    efectos: ninguno

fn barra(ub: Ubicacion, e: Estado, x: Flotante, y: Flotante) -> Lista[Figura]
    efectos: ninguno

fn tarjeta(m: Mundo, ub: Ubicacion, k: Flotante) -> Lista[Figura]
    efectos: ninguno

fn boton(x: Flotante, y: Flotante, ancho: Flotante, txt: Texto, ev: Evento, color: Texto) -> Lista[Figura]
    efectos: ninguno

fn botones(m: Mundo) -> Lista[Figura]
    efectos: ninguno

fn texto_pzc(ub: Ubicacion) -> Texto
    efectos: ninguno

fn texto_conteo(m: Mundo, ub: Ubicacion) -> Texto
    efectos: ninguno

fn texto_consumo(m: Mundo, ub: Ubicacion) -> Texto
    efectos: ninguno

fn texto_resultado(e: Estado) -> Texto
    efectos: ninguno

fn detalle(m: Mundo) -> Lista[Figura]
    efectos: ninguno

fn cuantos(es: Lista[Estado], nombre: Texto) -> Flotante
    efectos: ninguno

fn encabezado(m: Mundo) -> Lista[Figura]
    efectos: ninguno

fn dibujar(m: Mundo) -> Lista[Figura]
    efectos: ninguno

anfitrion
    modelo: Mundo
    evento: Evento
    inicio: mundo_inicial
    actualizar: actualizar
    dibujar: dibujar
    cuenta: Contar, Surtir
    recalcula: Recalcular
    regresa: Deshacer, Reiniciar

```
