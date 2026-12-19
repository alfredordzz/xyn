# Revisión de datos maestros de materiales y proveedores

Todos los datos son inventados: claves, descripciones, proveedores y precios. No uses nombres de empresas reales.

## Qué es
Una herramienta con interfaz para el equipo de datos maestros de una planta. Revisa dos tablas, materiales y proveedores, encuentra problemas con siete reglas, los agrupa por el área dueña de cada material y deja marcar cada hallazgo como revisado. Muestra un índice de calidad: qué parte de los materiales no tiene ningún hallazgo.

## Los datos

### Proveedores
Un renglón por proveedor: código, nombre, estado (Activo o Bloqueado). Los textos van entre comillas para que se vean sus espacios.

```
"PRV-01", "Aceros del Norte", "Activo"
"PRV-02", "Tornillería Industrial Garza", "Activo"
"PRV-03", "Hules y Sellos del Bajío", "Activo"
"PRV-04", "Filtros Cumbres", "Bloqueado"
"PRV-05", "aceros del norte", "Activo"
"PRV-06", "Rodamientos Sierra Madre", "Activo"
"PRV-07", "Pinturas Anáhuac", "Activo"
"PRV-08", "Empaques  Linares", "Activo"
```

### Materiales
Un renglón por material: clave, descripción, unidad, proveedor, número de parte del proveedor, precio (pesos por unidad), tiempo de entrega (días), dueño, estado. Los textos van entre comillas para que se vean sus espacios; `""` es un texto vacío. Un precio o tiempo de entrega de 0 significa que el dato falta.

```
"MAT-1001", "Placa de acero A36 1/2 pulg", "KG", "PRV-01", "AN-4410", 38.5, 21, "Compras", "Activo"
"MAT-1002", "Tornillo hexagonal M12 x 40", "PZA", "PRV-02", "TG-1240", 4.2, 7, "Almacén", "Activo"
"MAT-1003", "Tornillo hexagonal M12 x 40", "PZA", "PRV-02", "TG-1240", 4.2, 7, "Almacén", "Activo"
"MAT-1004", "Sello de flecha 45 mm", "PZA", "PRV-03", "HS-045", 61.0, 14, "Planeación", "Activo"
"MAT-1005", "Filtro de aceite FX-10", "PZA", "PRV-04", "FC-10", 185.0, 10, "Planeación", "Activo"
"MAT-1006", "Rodamiento 6205 2RS", "PZA", "PRV-06", "RS-6205", 92.0, 0, "Planeación", "Activo"
"MAT-1007", "Pintura epóxica gris", "LT", "PRV-07", "PA-220", 0, 12, "Calidad", "Activo"
"MAT-1008", "Rodamiento 6205 2RS", "PZA", "PRV-06", "RS-6205B", 95.0, 9, "Compras", "Activo"
"MAT-1009", "Empaque de cartón 40 x 30", "PZA", "PRV-08", "EL-4030", 12.5, 5, "Almacén", "Activo"
"MAT-1010", "placa de acero a36 1/2 pulg", "KG", "PRV-05", "AN-4410", 39.0, 21, "Compras", "Activo"
"MAT-1011", "", "PZA", "PRV-02", "TG-0816", 1.1, 7, "Almacén", "Activo"
"MAT-1012", "Arandela plana 1/2 pulg", "pza", "PRV-02", "TG-0050", 0.6, 7, "Almacén", "Activo"
"MAT-1013", "Cinta de empaque transparente", "ROLLO", "PRV-08", "EL-0101", 28.0, 5, "Almacén", "Activo"
"MAT-1014", "Solera de acero 2 x 1/4 pulg", "M", "PRV-09", "SN-2025", 55.0, 15, "Compras", "Activo"
"MAT-1015", "Grasa de litio EP2", "KG", "", "", 74.0, 0, "Calidad", "Activo"
"MAT-1016", "Sello de flecha 45  mm", "PZA", "PRV-03", "HS-045B", 63.0, 14, "Planeación", "Activo"
"MAT-1017", "Filtro de aire FA-30", "PZA", "PRV-04", "FC-30", 240.0, 10, "Planeación", "Bloqueado"
"MAT-1018", "Tuerca hexagonal M12", "PZA", "PRV-02", "TG-1200", 1.8, 7, "Almacén", "Activo"
"MAT-1019", "Pintura epóxica gris ", "LT", "PRV-07", "PA-220", 410.0, 12, "Calidad", "Activo"
"MAT-1020", "Barra redonda 1045 de 2 pulg", "M", "PRV-01", "AN-1045", 0, 0, "Compras", "Activo"
"MAT-1021", "Banda de transmisión BD-22", "PZA", "PRV-06", "RS-0022", 310.0, 20, "Planeación", "Activo"
"MAT-1022", "Etiqueta de identificación", "PZA", "PRV-08", "EL-0900", 0.9, 5, "", "Activo"
"MAT-1023", "Thinner estándar", "LT", "PRV-07", "PA-001", 35.0, 12, "Calidad", "Activo"
"MAT-1024", "Tornillo allen M8 x 20", "PZA", "PRV-02", "TG-0820", 2.4, 7, "Almacén", "Activo"
```

## Las siete reglas
Normalizar un texto quiere decir: pasarlo a mayúsculas, quitar los espacios del principio y del final, y dejar un solo espacio donde haya varios seguidos. Las letras con acento se pasan a su mayúscula con acento («é» a «É»).

Cada hallazgo tiene regla, material o proveedor, campo (si aplica), el otro registro (si aplica), severidad (Alta, Media o Baja) y dueño.

1. **Campo vacío.** Un material con descripción, unidad, proveedor, número de parte del proveedor o dueño vacíos, o con precio o tiempo de entrega 0. Los campos se llaman «descripción», «unidad», «proveedor», «parte del proveedor», «dueño», «precio» y «tiempo de entrega». Un hallazgo por campo. Severidad Alta para proveedor y precio; Media para los demás.
2. **Proveedor que no existe.** Un material cuyo proveedor no está vacío y no aparece en la tabla de proveedores. Campo «proveedor». Alta.
3. **Duplicado seguro.** Dos materiales con el mismo proveedor y el mismo número de parte del proveedor, los dos no vacíos. Un hallazgo por pareja, en el material de clave menor, con la otra clave. Alta.
4. **Posible duplicado.** Dos materiales con la misma descripción normalizada, no vacía, que no son ya un duplicado seguro. Un hallazgo por pareja, en el material de clave menor, con la otra clave. Media.
5. **Unidad no válida.** Una unidad no vacía que no es exactamente PZA, KG, M o LT. Campo «unidad». Baja.
6. **Proveedor bloqueado.** Un material Activo cuyo proveedor existe y está Bloqueado. Campo «proveedor». Media.
7. **Proveedor repetido.** Dos proveedores con el mismo nombre normalizado. Un hallazgo por pareja, en el proveedor de código menor, con el otro código. Media.

El dueño de un hallazgo de material es el dueño del material; si está vacío, «Sin dueño». El dueño de un hallazgo de proveedor es «Compras».

## El índice de calidad
Materiales sin ningún hallazgo de las reglas 1 a 6, entre el total de materiales, en porcentaje con un decimal. Un hallazgo de pareja (reglas 3 y 4) cuenta para los dos materiales. Las marcas de revisado no cambian el índice.

## Lo que el usuario puede hacer
- Filtrar por dueño (Todos, Compras, Planeación, Almacén, Calidad, Sin dueño).
- Filtrar por severidad (Todas, Alta, Media, Baja).
- Elegir un hallazgo para ver el registro completo del material o proveedor, y el del otro registro si lo hay.
- Marcar el hallazgo elegido como revisado o quitarle la marca.
- Mostrar u ocultar los revisados.

## Lo que muestra
- Encabezado: índice de calidad, total de hallazgos, pendientes (no revisados) por severidad.
- Un resumen por dueño: hallazgos pendientes de cada uno, con Alta, Media y Baja.
- La lista de hallazgos que pasan los filtros, ordenada por severidad (Alta primero), luego por clave o código, luego por número de regla; dentro de la regla 1, en el orden de los campos de este documento (descripción, unidad, proveedor, número de parte del proveedor, dueño, precio, tiempo de entrega), y dentro de las reglas 3, 4 y 7, por la otra clave o código. Cada renglón: severidad con color, clave, regla y campo u otro registro. Caben 14 renglones; si hay más, la lista se puede recorrer con botones de página anterior y siguiente, y muestra «página x de y».
- El panel del hallazgo elegido con los registros completos y su estado (pendiente o revisado).
- Un aviso cuando una acción no hace nada (por ejemplo, página siguiente en la última página).
