# Interfaz de pruebas

Las pruebas se pegan al final de la herramienta, sin sus propiedades. Solo pueden usar esto. El archivo es `numeros: flotante`.

```
tipo Refaccion = { clave: Texto, nombre: Texto, demanda: Lista[Flotante] }
tipo Metodo =
    | Movil
    | Simple
    | Holt
    | Estacional
tipo Punto = { mes: Flotante, valor: Flotante }
tipo Medidas = { mape: Flotante, mae: Flotante, sesgo: Flotante }

# Para las pruebas escritas aparte: las tres refacciones de la especificación.
fn refacciones_base() -> Lista[Refaccion]
    efectos: ninguno

# Los pronósticos a un paso de cada mes en que el método existe (meses 2 a 36) y los de los meses 37 a 42,
# en orden de mes. α y β van en décimas: alfa10 = 3 es α = 0.3. n solo lo usa el promedio móvil.
fn pronosticos(d: Lista[Flotante], metodo: Metodo, n: Flotante, alfa10: Flotante, beta10: Flotante) -> Lista[Punto]
    efectos: ninguno
    requiere: n >= 1

# MAPE (en porcentaje), MAE y sesgo de los pronósticos en los meses de prueba, 31 a 36.
fn medidas(d: Lista[Flotante], pts: Lista[Punto]) -> Medidas
    efectos: ninguno

```
