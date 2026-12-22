# Las etapas del compilador y lo que se pasan

Cada etapa es un archivo de `compilador/`. Se cargan en este orden, y cada una importa de las anteriores solo lo que necesita, con `from .etapa import nombre` al principio del archivo; ninguna ve los nombres de las demás. Cada archivo declara su interfaz en `__all__`, y la prueba `test_etapas_con_interfaz` revisa que cada nombre que una etapa usa sea suyo, de Python o importado de la interfaz de una etapa anterior.

«Entrega» son los nombres que otras etapas importan; «al paquete», los que usan la línea de comandos, los scripts y las pruebas por `import compilador`. Lo demás de cada archivo es interno.

## lexico

Etapa 1, léxico: palabras clave en español, alemán e inglés, errores y tokens.

- **Recibe:** nada de otras etapas.
- **Entrega a otras etapas:** `CABECERA`, `CONTEXTUALES`, `ContratoRoto`, `EMPIEZA_OPERANDO`, `ErrorCompilacion`, `FALTA`, `LOCALES`, `Linea`, `NOMBRE_IDIOMA`, `Pos`, `XynError`, `leer_cabecera`, `leer_registro`, `tokenizar`
- **Al paquete:** `CANON`, `idioma_de`

## mensajes

Mensajes: lo que dice el compilador, en el idioma del programa.

- **Recibe:** de `lexico`: `CONTEXTUALES`, `LOCALES`
- **Entrega a otras etapas:** `traducir_mensaje`
- **Al paquete:** `MENSAJES`, `traducir_mensaje`, `traducir_valor`

## diagnosticos

Diagnósticos: cada error con un código, su renglón del programa y una explicación.

- **Recibe:** de `mensajes`: `traducir_mensaje`
- **Entrega a otras etapas:** `AVISOS`, `AVISOS_SUAVES`, `Diagnostico`
- **Al paquete:** `CODIGOS`, `CODIGOS_EN`, `diagnosticos`, `explicar`

## unidades

Etapa 4, unidades de medida y fechas.

- **Recibe:** de `lexico`: `Linea`, `Pos`
- **Entrega a otras etapas:** `MARCAS`, `MARCAS_COMO`, `analizar_enteras`, `analizar_unidades`, `enteras_de`, `NOMBRES_LARGOS`, `u_norm`, `u_texto`
- **Al paquete:** nada más.

## origen

Etapa 5, de dónde viene cada número y qué datos vencen.

- **Recibe:** de `lexico`: `ErrorCompilacion`
- **Entrega a otras etapas:** `ORIGENES`, `analizar_origenes`, `desarmar_vigencia`, `vigencias_de`
- **Al paquete:** nada más.

## sintaxis

Etapa 2, sintaxis: del texto al árbol (la clase P).

- **Recibe:** de `lexico`: `CONTEXTUALES`, `EMPIEZA_OPERANDO`, `ErrorCompilacion`, `Pos`; de `unidades`: `u_norm`, `u_texto`; de `origen`: `ORIGENES`
- **Entrega a otras etapas:** `P`, `texto_expr`
- **Al paquete:** nada más.

## entrada

Entrada: la declaración que dice cómo se lee un archivo, y el lector.

- **Recibe:** de `lexico`: `FALTA`; de `unidades`: `NOMBRES_LARGOS`, `enteras_de`, `u_texto`
- **Entrega a otras etapas:** `MOTIVOS`, `analizar_entradas`, `carga_valida`, `clave_de`, `entradas_de`, `leer_entrada`, `trae_conteo`
- **Al paquete:** los mismos, menos `trae_conteo`, que solo usa `tipos` para saber si la entrada recibe también el día de hoy. `entradas_de` da el esquema que usa también `prototipo/entrada.js`, el lector de la página.

## referencias

Propiedades que no se prueban a sí mismas (fase 3).

- **Recibe:** nada de otras etapas.
- **Entrega a otras etapas:** `analizar_referencias`
- **Al paquete:** nada más.

## tipos

Etapa 3, tipos y efectos: el verificador.

- **Recibe:** de `lexico`: `ErrorCompilacion`, `Linea`; de `diagnosticos`: `AVISOS`, `AVISOS_SUAVES`, `Diagnostico`; de `unidades`: `MARCAS`, `MARCAS_COMO`, `analizar_enteras`, `analizar_unidades`; de `origen`: `analizar_origenes`, `desarmar_vigencia`, `vigencias_de`; de `sintaxis`: `texto_expr`; de `referencias`: `analizar_referencias`
- **Entrega a otras etapas:** `Verificador`, `caso_suelto`, `dividir`, `leer_numeros`, `nombre_tipo`
- **Al paquete:** nada más.

## interprete

Ejecución: el intérprete de referencia.

- **Recibe:** de `lexico`: `ContratoRoto`, `FALTA`, `XynError`; de `origen`: `desarmar_vigencia`, `vigencias_de`; de `sintaxis`: `texto_expr`; de `tipos`: `caso_suelto`, `dividir`
- **Entrega a otras etapas:** `Ctor`, `Interprete`, `Res`, `fmt`
- **Al paquete:** nada más.

## propiedades

Propiedades: casos al azar, recorridos y encogimiento.

- **Recibe:** de `lexico`: `ContratoRoto`, `FALTA`, `XynError`; de `unidades`: `enteras_de`; de `tipos`: `nombre_tipo`; de `interprete`: `Ctor`, `Interprete`, `Res`, `fmt`
- **Entrega a otras etapas:** nada.
- **Al paquete:** `Generador`, `buscar`, `encoger`, `encoger_recorrido_roto`, `fmt_tipado`, `motivo_de`, `pasa`, `probar_propiedades`

## herramientas

Herramientas: el preludio con las figuras y las pruebas escritas aparte.

- **Recibe:** de `lexico`: `ErrorCompilacion`, `LOCALES`, `leer_cabecera`, `tokenizar`; de `sintaxis`: `P`
- **Entrega a otras etapas:** `PRELUDIO`
- **Al paquete:** `leer_pruebas`, `unir_pruebas`

## etapas

El compilador completo: une las etapas; también traduce entre idiomas.

- **Recibe:** de `lexico`: `CABECERA`, `CONTEXTUALES`, `ErrorCompilacion`, `LOCALES`, `Linea`, `NOMBRE_IDIOMA`, `leer_registro`, `tokenizar`; de `unidades`: `u_norm`; de `sintaxis`: `P`; de `tipos`: `Verificador`, `leer_numeros`; de `interprete`: `Interprete`; de `herramientas`: `PRELUDIO`
- **Entrega a otras etapas:** nada.
- **Al paquete:** `compilar`, `traducir`, `ultimos_avisos`
