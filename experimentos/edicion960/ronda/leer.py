"""python3 leer.py programa.xyn entrada hoy archivo.csv [fechas=dma|mda] [decimal=.|,]   (hoy: «-» si la entrada no lo pide)
Dice qué entregó la entrada y qué dibuja la herramienta después de cargar, desde el inicio."""
import sys
sys.path.insert(0, '/home/claude/repo_xyn')
import compilador as X
prog, ent, hoy, arch, *dirs = sys.argv[1:]
d = X.compilar(open(prog).read())[0]; it = X.Interprete(d, [])
ls = dirs + open(arch, encoding='utf-8', newline='').read().split('\n')
e = it.llamar(ent, ([] if hoy == '-' else [float(hoy)]) + [ls])
print('ENTRAN'); [print('  ', x) for x in e.args[0]]
print('RECHAZOS'); [print('  ', x) for x in e.args[1]]
a = next(dict(x[1]) for x in d if x[0] == 'anfitrion')
m = it.llamar(a['actualizar'], [it.llamar(a['inicio'], []), e])
print('PANTALLA'); [print('  ', f.args[2]) for f in it.llamar(a['dibujar'], [m]) if f.nombre in ('Etiqueta', 'Letrero')]
