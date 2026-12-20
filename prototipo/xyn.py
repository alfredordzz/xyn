"""Xyn: el compilador vive en compilador/, una etapa por archivo (léxico, sintaxis, tipos, unidades,
origen, intérprete, propiedades, herramientas, etapas, diagnósticos). Este archivo da los mismos
nombres de siempre, para que el código que hace `import xyn` no cambie."""
import os as _os, sys as _sys
_raiz = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
if _raiz not in _sys.path:
    _sys.path.insert(0, _raiz)
import compilador as _compilador
globals().update({_k: _v for _k, _v in vars(_compilador).items() if not _k.startswith('__')})
