"""El compilador de Xyn, por etapas.

    lexico        palabras clave (español, alemán e inglés), errores y tokens
    mensajes      lo que dice el compilador, en el idioma del programa
    sintaxis      del texto al árbol
    entrada       los datos que llegan de fuera: la declaración y el lector
    tipos         tipos, efectos, casos completos y contratos
    unidades      unidades de medida, conversiones, fechas y duraciones
    origen        de dónde viene cada número y qué datos vencen
    interprete    el intérprete de referencia
    propiedades   casos al azar, recorridos y encogimiento
    herramientas  el preludio con las figuras y las pruebas escritas aparte
    etapas        compilar: une las etapas; traducir entre idiomas
    diagnosticos  los errores con código, renglón y explicación

Cada etapa es un archivo con lo suyo. Las etapas se llaman entre sí (el verificador de tipos llama al
análisis de unidades y al de origen, y estos usan funciones del verificador), así que al cargarlas cada
una recibe los nombres de las anteriores, y al final todas reciben los de todas. `prototipo/xyn.py`
sigue existiendo y da los mismos nombres: el código que hace `import xyn` no cambia.
"""
import importlib.util, os, sys
from decimal import getcontext

getcontext().prec = 28

# las etapas, en el orden en que se usan: cada una importa de las anteriores solo lo que necesita
# (fase 6: «from .lexico import ...» al principio de cada archivo) y ninguna ve los nombres de las demás
ETAPAS = ('lexico', 'mensajes', 'diagnosticos', 'unidades', 'origen', 'sintaxis', 'entrada', 'referencias', 'tipos', 'interprete',
          'propiedades', 'herramientas', 'etapas')

_modulos = [importlib.import_module(f'.{_etapa}', __name__) for _etapa in ETAPAS]
for _m in _modulos:
    # la interfaz del paquete: los nombres públicos de cada etapa, como antes
    globals().update({k: v for k, v in vars(_m).items() if not k.startswith('_')})
