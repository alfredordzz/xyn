import subprocess
import sys

from datosfirmes.__main__ import main
from datosfirmes.errores import posibles


def test_lo_nuevo_pasa_sus_pruebas_y_mypy(tmp_path):
    c = tmp_path / "mia"
    assert main(["nuevo", str(c)]) == 0 and main(["nuevo", str(c)]) == 1
    assert {f.name for f in c.iterdir()} == {"especificacion.md", "reglas.py", "test_reglas.py", "app.py"}
    for orden in (["-m", "pytest", "-q", "-p", "no:cacheprovider"], ["-m", "mypy", "--strict", "reglas.py", "test_reglas.py", "app.py"]):
        r = subprocess.run([sys.executable, *orden], cwd=c, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr


def test_errores_a_proposito(tmp_path):
    f = "def cabe(a: int, b: int) -> bool:\n    return a <= b and not a == 7\n\ndef pantalla() -> int:\n    return 5\n"
    cs = [(e.clase, e.despues) for e in posibles(f, salta=["pantalla"])]
    assert ("comparación", "a < b") in cs and ("y por o", "a <= b or not a == 7") in cs and ("número más uno", "8") in cs and all("5" not in d for _, d in cs)
    (tmp_path / "m.py").write_text(f)
    (tmp_path / "test_m.py").write_text("import m\n\ndef test_a():\n    assert m.cabe(1, 2) and not m.cabe(3, 2)\n")
    r = subprocess.run([sys.executable, "-m", "datosfirmes", "errores", str(tmp_path / "m.py"), "--salta", "pantalla"], capture_output=True, text=True)
    assert r.returncode == 1 and "PASA  línea 2, comparación:  a <= b  →  a < b" in r.stdout      # nadie prueba la frontera
