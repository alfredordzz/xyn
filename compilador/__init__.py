"""El compilador de Xyn, por etapas.

    lexico        palabras clave (español y alemán), errores y tokens
    sintaxis      del texto al árbol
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

ETAPAS = ('lexico', 'sintaxis', 'tipos', 'unidades', 'origen', 'referencias', 'interprete', 'propiedades',
          'herramientas', 'etapas', 'diagnosticos')

_aqui = os.path.dirname(os.path.abspath(__file__))
_nombres, _modulos = {}, []
for _etapa in ETAPAS:
    _spec = importlib.util.spec_from_file_location(f'{__name__}.{_etapa}', os.path.join(_aqui, f'{_etapa}.py'))
    _m = importlib.util.module_from_spec(_spec)
    _m.__dict__.update(_nombres)                 # lo que ya definieron las etapas anteriores
    sys.modules[_spec.name] = _m
    _spec.loader.exec_module(_m)
    _nombres.update({k: v for k, v in vars(_m).items() if not k.startswith('__')})
    _modulos.append(_m)
for _m in _modulos:                              # y lo que definieron las de después, para las llamadas
    for _k, _v in _nombres.items():
        _m.__dict__.setdefault(_k, _v)
globals().update(_nombres)
