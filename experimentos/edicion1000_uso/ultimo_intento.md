# El último intento

Escrito el 22 de diciembre de 2026, antes de cambiar el lenguaje y de lanzar a nadie.

**Qué se cambia.** En el ensayo, el agente de Xyn resolvió cada problema otra vez en Python para comprobarlo. Ahora el programa lleva un `ejemplo` y las reglas que el resultado debe cumplir (`cumple`), y el motor las prueba con cientos de entradas. El optimizador se revisa solo, contra todas las combinaciones, cuando son pocas.

- **Problemas:** 5 de los 15 visibles que no salieron en el ensayo, uno de cada grupo de 3 en orden, con la semilla `4cf2bb2`: distribucion__central_y_regionales, eficiencia_de_equipo__un_turno, periodo_unico__compra_que_caduca, secuencia__dos_centros_orden_optimo, tiempo_de_ciclo__linea_con_variacion.
- **Quiénes:** 4 agentes nuevos, 2 con Xyn y 2 con Python. Mismo encargo que en el ensayo. Los de Python también tienen Hypothesis, que prueba reglas con entradas al azar. Otro agente que no hace nada mide el arranque.
- **Medida:** el promedio de tokens de cada lado, sin el arranque, y los casos graves que fallan.
- **Qué se decide:** si Xyn gasta 65 % o menos de lo que gasta Python y no falla más casos graves, se sigue a la comparación con los 10 ocultos. Con más de 65 %, o con más fallas graves, **se cierra Xyn 10 y no se hace otro intento**. Los ocultos no se abren.
- **Límite:** los cinco problemas se usaron para diseñar el vocabulario, y eso favorece a Xyn.
