# Simulación 1: sacar un banco de COBOL

El Banco del Cerro no existe. Sus cuentas, clientes y movimientos son inventados. Lo que sí es real es el tipo de problema: un programa viejo que mueve dinero, que nadie ha documentado bien y que hay que pasar a Python sin que cambie un centavo.

## Correrla
```
python prueba_banco.py
```
Necesita GnuCOBOL (`sudo apt install gnucobol` en Linux o en WSL). Python no necesita nada más.

| Archivo | Qué es |
|---|---|
| `cobol/MOVDIA.cbl` | Cada noche aplica depósitos, retiros y traspasos |
| `cobol/CIERRE.cbl` | Cada mes paga intereses, retiene, cobra comisiones y hace el reporte |
| `cobol/CUENTA.cpy` | Cómo se guarda una cuenta: 73 bytes, con decimales empacados y campos que cambian de significado según el tipo |
| `banco.py` | Lo mismo, en Python |
| `genera.py` | Los bancos inventados: al azar y con casos de frontera |
| `prueba_banco.py` | Corre meses completos en los dos y compara los archivos byte por byte |

## Verla en pantalla
```
python -m pip install streamlit plotly
python -m streamlit run tablero.py
```
No necesita COBOL. `grabado.json` guarda la huella de cada archivo que produjo el programa original y el tablero compara contra ella. Tiene cinco secciones: el resumen, qué pasa si se corrige cada regla, el mes de una cuenta, el código de los dos lados y las decisiones que faltan. Si cambias el COBOL, vuelve a grabar con `python prueba_banco.py --graba`.

## El método
1. **Primero igual, después mejor.** La versión nueva copia todo, también los errores. Si se corrige y se migra a la vez, nadie sabe si una diferencia es una mejora o una falla.
2. **La verdad es el programa que corre**, no el comentario ni el manual.
3. **Cada rareza tiene nombre.** Están en `REGLAS`, y quitar una es una línea.
4. **La prueba también se prueba.** Al quitar cada regla, la comparación tiene que fallar.

## Lo que se encontró
| Regla heredada | Qué pasa | Quién decide |
|---|---|---|
| Traspaso sin regreso | Si la cuenta destino no existe o está bloqueada, el dinero sale del origen y no llega a ningún lado | Banco: ¿se devuelve lo ya perdido? |
| Saldo que se desborda | Con 999,999,999.99, un depósito de un centavo deja la cuenta en cero | Banco |
| Antigüedad sin signo | 26 menos 98 da 72 años, no menos 72. El premio por antigüedad sale bien por accidente, y «arreglar» la resta se lo quita a los clientes más viejos | Migración: conservar el resultado y usar cuatro dígitos |
| Comisión de 75.55 | El comentario dice 75.50 | Banco y Legal: ¿cuál está en el contrato? |
| Totales que se desbordan | El reporte de comisiones vuelve a empezar al pasar de 9,999.99 | Contabilidad |
| Retención cortada | Se corta en centavos, no se redondea | Fiscal |
| Promedio cortado y medio centavo | Diferencias de un centavo, en pocas cuentas | Nadie, pero hay que copiarlas |

Las cifras que imprime la prueba dependen de los datos inventados, por ejemplo de cuántos traspasos van a cuentas malas. Sirven para ordenar los problemas, no para estimar los de un banco real.

## Lo que esta simulación no tiene
Un banco de verdad tiene millones de líneas, cientos de programas, CICS, DB2, archivos en EBCDIC, procesos que dependen unos de otros y operación que no se puede parar. Aquí hay dos programas. GnuCOBOL tampoco es el compilador de IBM, y los desbordes son justo donde pueden diferir: en un caso real se compara contra la máquina del banco.
