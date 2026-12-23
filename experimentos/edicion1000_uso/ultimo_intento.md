# El último intento

Escrito el 22 de diciembre de 2026, antes de cambiar el lenguaje y de lanzar a nadie.

**Qué se cambia.** En el ensayo, el agente de Xyn resolvió cada problema otra vez en Python para comprobarlo. Ahora el programa lleva un `ejemplo` y las reglas que el resultado debe cumplir (`cumple`), y el motor las prueba con cientos de entradas. El optimizador se revisa solo, contra todas las combinaciones, cuando son pocas.

- **Problemas:** 5 de los 15 visibles que no salieron en el ensayo, uno de cada grupo de 3 en orden, con la semilla `4cf2bb2`: distribucion__central_y_regionales, eficiencia_de_equipo__un_turno, periodo_unico__compra_que_caduca, secuencia__dos_centros_orden_optimo, tiempo_de_ciclo__linea_con_variacion.
- **Quiénes:** 4 agentes nuevos, 2 con Xyn y 2 con Python. Mismo encargo que en el ensayo. Los de Python también tienen Hypothesis, que prueba reglas con entradas al azar. Otro agente que no hace nada mide el arranque.
- **Medida:** el promedio de tokens de cada lado, sin el arranque, y los casos graves que fallan.
- **Qué se decide:** si Xyn gasta 65 % o menos de lo que gasta Python y no falla más casos graves, se sigue a la comparación con los 10 ocultos. Con más de 65 %, o con más fallas graves, **se cierra Xyn 10 y no se hace otro intento**. Los ocultos no se abren.
- **Límite:** los cinco problemas se usaron para diseñar el vocabulario, y eso favorece a Xyn.

# Resultado

| | Xyn, agente 1 | Xyn, agente 2 | Python, agente 1 | Python, agente 2 |
|---|---:|---:|---:|---:|
| Casos que pasan, de 48 (29 graves) | 48 | 48 | 48 | 48 |
| Tokens totales | 85,035 | 82,103 | 82,445 | 76,891 |
| Tokens sin el arranque (56,270) | 28,765 | 25,833 | 26,175 | 20,621 |
| Llamadas a herramientas | 5 | 4 | 4 | 3 |
| Minutos | 2.7 | 2.4 | 1.7 | 1.1 |
| Bytes del programa | 3,817 | 3,718 | 5,682 | 6,126 |
| Bytes de `ejemplo`, `donde` y `cumple` | 3,788 | 3,410 | | |

**Xyn gastó 27,299 tokens en promedio y Python 23,398: 117 %.** La regla pedía 65 % o menos. **Xyn 10 se cierra.** Los 10 problemas ocultos quedan sin abrir.

**Qué pasó**
1. **El motor nuevo parece haber ayudado, y no alcanzó.** En el ensayo Xyn gastó 196 % de lo que gastó Python; aquí, 117 %. Son otros problemas y otros agentes, así que no toda la diferencia es del motor.
2. **El programa salió más corto, y comprobarlo se comió la ventaja.** Los programas ocupan 64 % de los bytes de los de Python. Con las reglas de prueba, 125 %. Los bytes de las pruebas de Python no se guardaron, así que esa segunda cifra no compara lo mismo de los dos lados.
3. **Los dos agentes de Xyn volvieron a comprobar en Python.** Uno repitió por fuera cuatro de los cinco problemas y el otro uno. Los dos dejaron distribución sin ningún `cumple`: la entrada y el resultado comparten llaves y la guía no dice cuál gana.
4. **Faltó una pieza.** La demanda de Poisson se tuvo que escribir a mano en los dos programas de Xyn. El vocabulario la había dejado fuera porque solo la pedían 2 problemas, y la regla pedía 3.
5. **Leer la guía no lo explica.** La de Xyn pesa 3.4 KB; la hoja de `datosfirmes` que recibieron los de Python, 8.6 KB, y no la usaron. No se guardó en qué se fue cada token, así que el reparto entre pensar, escribir y comprobar no se conoce.

**Límites.** Son cuatro agentes, cinco problemas cortos y un solo modelo. No prueba que ningún lenguaje chico pueda ahorrar tokens, ni dice qué pasaría con programas largos o con un modelo entrenado en Xyn. Sí contesta la pregunta que se puso: en los problemas que se usaron para diseñarlo, Xyn 10 acierta igual que Python y no ahorra.
