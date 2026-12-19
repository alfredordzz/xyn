# Notas de la revisión independiente (pruebas ciegas)

Archivo: `salida/pruebas.xyn`, con 88 propiedades. Todas se escribieron a partir de `especificacion.md`, `interfaz.md` y la guía de Xyn 9.19. No leí el código de la herramienta.

Resultado final: **88 de 88 propiedades pasan**. Ninguna propiedad quedó fallando contra la herramienta. Hice 7 llamadas a `verificar.sh`.

## Cómo están hechas las pruebas

- **Cálculo propio de referencia** (`o_r1` … `o_r7`, `o_hallazgos`, `o_indice`, `o_norm`). Escribí las siete reglas, el orden y el índice desde cero, siguiendo la especificación. No usa ninguna función de la herramienta, ni siquiera `normalizar`. Las propiedades «para todo» comparan `hallazgos_de` e `indice_de` con este cálculo.
- **Tres tipos de datos al azar:**
  1. Listas de `Material` y `Proveedor` completamente al azar. A las claves de material les pongo `Q-100`, `Q-101`, … por renglón para que sean únicas, y descarto los casos con códigos de proveedor repetidos.
  2. **Generadores dirigidos** (`o_Gen`, `o_GenP`): cada campo sale de pocos valores. Hay proveedores `PRV-01`, `PRV-02`, `PRV-04` y uno que no existe (`PRV-09`), partes `X-1`, `X-2` o vacía, descripciones que son iguales al normalizar o que difieren por un acento, textos vacíos o solo de espacios, unidades válidas y no válidas, estados `Activo`, `Bloqueado` y `activo`, y nombres de proveedor repetidos o vacíos. Así aparecen seguido las parejas y los bloqueos.
  3. Los datos de la especificación con un material cambiado al azar, o con un material o un proveedor de más.
- **Controles de cobertura** (en una copia aparte, no en la entrega). Con los datos totalmente al azar, las reglas 3 y 6 **nunca** aparecían. Por eso agregué los generadores dirigidos, y comprobé que con ellos sí salen las reglas 3, 6 y 7, y las reglas 3 y 4 en el mismo caso. También comprobé que el descarte por códigos repetidos no deja vacías las propiedades, que una afirmación falsa sobre los datos base sí falla, y que el texto al azar de la guía nunca produce textos solo de espacios. Por eso ese caso se prueba a mano (grupo O).
- Las propiedades sin variables llevan un `para todo o_z: Bool` que no se usa. El verificador exige `para todo` en toda propiedad.

## Qué cubre cada grupo

| Grupo | Qué cubre |
|---|---|
| A. Normalización (4) | `normalizar` contra la definición para todo texto; espacios en los extremos y repetidos; acentos («é» a «É»); texto vacío y texto solo de espacios. |
| B. Datos de la especificación (6) | La lista completa esperada, escrita a mano (19 hallazgos en orden); total; índice = 25 (6 de 24); conteo por severidad (6/11/2) y por dueño; comparación con el cálculo propio. |
| C. Regla 1 (10) | Cada uno de los siete campos vacío por separado, con su nombre exacto, su severidad (Alta para proveedor y precio) y su dueño; «Sin dueño»; todos los campos vacíos en el orden del documento; precio o entrega distintos de 0 para todo número. |
| D. Regla 2 (4) | Proveedor inexistente; el código se compara tal cual (`prv-01`); tabla de proveedores vacía; para todo texto de proveedor. |
| E. Regla 3 (8) | Pareja en la clave menor aunque venga segunda en la lista, con el dueño del material de clave menor; misma parte con otro proveedor; partes vacías; proveedores vacíos; diferencia de mayúsculas en la parte; trío (tres parejas); un duplicado seguro no es también posible duplicado; pareja con proveedor inexistente (reglas 2 y 3 juntas). |
| F. Regla 4 (8) | Mayúsculas y espacios; acentos; un acento de diferencia no cuenta; distinto proveedor; descripciones vacías y solo de espacios no forman pareja; trío con un duplicado seguro dentro; para todo par de descripciones. |
| G. Regla 5 (3) | Las cuatro unidades válidas; `pza`, `Kg`, `" PZA"`, `"LT "`, `"P ZA"`, `ROLLO`, `MM`, `L`; para toda unidad. |
| H. Regla 6 (6) | Material Activo con proveedor Bloqueado; material Bloqueado; material con otro estado; proveedor Activo; proveedor inexistente (es regla 2, no 6); para todo estado del material. |
| I. Regla 7 (4) | Nombres iguales al normalizar, en el código menor, dueño Compras; nombres distintos; trío; para todo par de nombres. |
| J. Orden (3) | Un caso a mano con empates de severidad, clave, regla, campo y otra clave, mezclando proveedor y materiales; la salida no depende del orden de la entrada; la salida siempre está ordenada. |
| K. Severidad, dueño, campo y otro (3) | Para todo hallazgo al azar: severidad según regla y campo; dueño según el material o «Compras»; `campo` vacío y `otro` lleno solo en las reglas 3, 4 y 7. |
| L. Comparación completa (6) | Al azar: por regla y la lista completa; datos base con un material o un proveedor de más; datos base con un material cambiado (textos, y números con dueño). |
| M. Índice (10) | Sin materiales es 0; todo limpio es 100; las parejas de las reglas 3 y 4 cuentan para los dos materiales; varios hallazgos en un material cuentan una vez; la regla 5 cuenta; la regla 7 no cuenta; al azar contra el cálculo propio; siempre entre 0 y 100; datos base cambiados. |
| N. Dirigidos (6) | Con los generadores dirigidos: lista completa, por regla, orden, severidad y dueño, independencia del orden de entrada, índice. |
| O. A la letra (6) | Los casos ambiguos de abajo, fijados según la letra de la especificación. |

## Ambigüedades de la especificación y cómo las resolví

1. **«Vacío» en la regla 1 y en el dueño.** No se dice si un texto solo de espacios está vacío. Lo resolví a la letra: vacío es `""`. La especificación define `""` como texto vacío, y la normalización solo se pide en las reglas 4 y 7. Así, `"  "` no es hallazgo de regla 1, un dueño `"  "` no es «Sin dueño», y un proveedor `" "` da la regla 2 y una unidad `" "` da la regla 5. La herramienta coincide. Para la regla 4 sí uso «normalizada, no vacía», así que descripciones solo de espacios no forman pareja.
2. **Comparación de códigos y partes (reglas 2, 3 y 6).** No se dice si se normalizan. Lo resolví a la letra: se comparan tal cual (`prv-01` no existe; `x-9` no es `X-9`). La herramienta coincide.
3. **«Clave menor» y orden por clave.** No se dice si el orden es numérico o de texto. Lo resolví como orden de texto, el de `<` en Xyn: `MAT-1000` va antes que `MAT-999`. La herramienta coincide. En los datos de la especificación todas las claves tienen el mismo largo, así que ahí no importa.
4. **Regla 7 con nombres vacíos.** La regla 7, a diferencia de la 3 y la 4, no excluye los vacíos. La seguí a la letra: dos proveedores sin nombre (o solo con espacios) son pareja. La herramienta coincide.
5. **Estados.** «Material Activo» y «está Bloqueado» los tomé exactos: un material `activo` o `Inactivo` no da regla 6, ni un proveedor `bloqueado`. Las reglas 1 a 5 valen sin importar el estado del material (MAT-1017, Bloqueado, puede tener otros hallazgos). La herramienta coincide.
6. **Precio o tiempo de entrega negativos.** Solo el 0 es dato faltante. Un negativo no da hallazgo, porque ninguna regla lo menciona.
7. **Nombre del campo de la parte.** La regla 1 dice «parte del proveedor», pero la sección del orden dice «número de parte del proveedor». Usé «parte del proveedor», que es el nombre que da la regla y el que se refiere a la interfaz. La herramienta coincide.
8. **Índice.** La especificación pide «porcentaje con un decimal», y la interfaz dice que `indice_de` va «sin redondear». Comparé contra `100 × limpios / total`, con tolerancia de 0.0001, y 0 sin materiales.
9. **Claves o códigos repetidos.** La especificación no dice qué pasa con dos materiales de la misma clave ni con dos proveedores del mismo código. Los dejé fuera: renombro las claves y descarto los códigos repetidos.
10. **Orden dentro de una misma clave y regla.** Solo hay empates dentro de la regla 1 (orden de los campos) y de las reglas 3, 4 y 7 (otra clave). Esto implica que en la regla 1 la severidad va primero: en un material, «proveedor» y «precio» (Alta) salen antes que «descripción» (Media).

## Propiedades que fallaron contra la herramienta

**Ninguna en la versión entregada.** Las únicas fallas durante el trabajo fueron:

- La primera llamada no compiló, porque una propiedad sin `para todo` no es válida en Xyn. Fue error mío: agregué `para todo o_z: Bool` a las propiedades fijas.
- Varias propiedades de control y de sondeo en una copia aparte (`/tmp/o_chk`) fallaron a propósito, para confirmar que las propiedades detectan errores y que los datos al azar llegan a cada regla. No forman parte de la entrega. Dos sondeos («SONDA espacios», «SONDA claves») fallaron porque yo había afirmado que no habría hallazgos. Fue error mío: según la especificación sí los hay. Las reescribí con lo que pide la especificación, y como tal pasan (grupo O).

**Conclusión:** con las interpretaciones de arriba, no encontré errores en `normalizar`, `hallazgos_de` ni `indice_de`.

## Lo que no se puede probar con la interfaz

La interfaz no expone el modelo ni `dibujar`. Por eso quedan sin probar: los filtros por dueño y severidad, las marcas de revisado (incluido que no cambien el índice), el encabezado de pendientes por severidad, el resumen por dueño, la paginación de 14 renglones con «página x de y», el panel del hallazgo elegido y el aviso cuando una acción no hace nada.
