# Notas de la retrotraducción a5 (C++ a Xyn)

Resultado: `retro.xyn` compila (13 funciones) y pasan 6 de 6 propiedades. Los indicadores de la revisión base (pedir=1, vigilar=2, bien=5, revisar=4, valor total 23000) y el orden de las claves coinciden con la salida del programa en C++.

## Protecciones del programa y cómo las llevé a Xyn

1. **`struct Supuesto` y `struct Vencido`** como tipos de origen distintos. En C++ el compilador no deja pasar uno por otro, pero `d.v` saca el `double` y la marca se pierde. En Xyn son marcas de origen: `demanda: Flotante supuesto`, parámetros `d: Flotante supuesto` en `reorden_con`, `estado_con` y `cantidad_con` (no aceptan nada vencido), y `cobertura` como `Flotante vencido` en la función y en el campo de `Fila`. La marca se propaga por las cuentas, así que la protección es más fuerte que en C++.
2. **`class Demanda` con `valor_` privado**, accesible solo por `abrir(hoy)` y `aunque_vencido()`. En Xyn: `vale 30 dias desde calculada`; se abre con `segun m.demanda al HOY` o se lee a la vista con `aunque vencido`. La frontera `edad <= VIGENCIA` coincide.
3. **`std::variant<Vigente, Caducado>`.** Es la protección más débil del original: el código usa `get_if<Vigente>` y deja el caso caducado como «lo demás», sin `std::visit`, así que el compilador no obliga a tratar los dos casos. En Xyn el `segun ... al` exige `Vigente` y `Vencido`, de modo que la traducción protege más.
4. **`constexpr double`** pasó a `constante`; `VIGENCIA` queda como el literal 30 de `vale 30 dias`.
5. **`double` y `std::ceil`.** `# numeros: flotante` y `techo`; comparaciones de cálculos con `casi_igual`.
6. **`std::stable_sort`** con comparador cobertura, luego clave. Pasó a `por cobertura(m), m.clave`, también estable. Un detalle que no pude llevar: en C++, si una cobertura fuera NaN, el comparador deja de ser un orden estricto débil y el comportamiento queda indefinido. En Xyn no sé qué hace `por` con un NaN; no añadí contrato, porque el original tampoco lo protege.
7. **`revision` recibe el vector por valor** (copia antes de ordenar). En Xyn no hay mutación, no hace falta.

## Propiedades (6)

1. Caso fijo: los cuatro indicadores, el valor total y el orden de las claves de la revisión base.
2. Cada fila cae en exactamente uno de los cuatro estados.
3. `vencida` y «Revisar dato» van juntos y coinciden con `HOY - calculada > 30` (cálculo propio); lo vencido no pide ni suma valor.
4. La cobertura se muestra aunque la demanda haya vencido, y vale posición entre demanda.
5. Con demanda vigente y positiva (se arma con `con { calculada: HOY, demanda: k }`), lo pedido deja la posición en el tope o por encima.
6. La revisión conserva todos los materiales y queda ordenada por cobertura y clave.

## Dónde me estorbó la guía

- La guía dice que `cobertura` debe ser `Flotante vencido` si guarda algo leído con `aunque vencido`, mientras el encargo dice `Flotante`. Es el mismo tipo con una marca, pero hay que deducirlo.
- La vigencia del campo solo se escribe con un literal; no pude atarla a una constante como `VIGENCIA` y el 30 se repite en propiedades.
- Para mover la fecha en una propiedad hay que dar también una demanda nueva que no salga de la vieja; tuve que introducir una variable `k` solo para eso.
- `por` está «en prueba». Si se quita, `stable_sort` no tendría un equivalente corto.
- No hay forma, según la guía, de saber cómo ordena `por` un NaN, y la única manera de detectar uno es el truco `x == x`.
- El verificador dice 0.0 s; la guía habla de un minuto para revisiones grandes, así que no puedo confirmar cuántos casos se corrieron.
