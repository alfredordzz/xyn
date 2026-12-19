import subprocess, sys, glob, os, re
os.chdir('/home/claude/exp49')
base = {t: open(f'{t}/herramienta.xyn').read() for t in ('planeador', 'liberacion')}
out = []
for f in sorted(glob.glob('borrador/cambios/R*.py')):
    n, t = os.path.basename(f)[:-3].split('_')
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    g = {}; exec(open(f).read(), g)
    s = base[t]
    for a, b in g['CAMBIOS']:
        assert s.count(a) == 1, (n, a[:50]); s = s.replace(a, b)
    p = f'rerun/{n}_{t}.xyn'; open(p, 'w').write(s)
    r = subprocess.run([f'./verificar_{t}.sh', p], capture_output=True, text=True).stdout
    res = 'no compila' if 'NO COMPILA' in r else ('propiedad' if 'FALLA' in r else 'pasa')
    msg = r.strip().splitlines()[0][:230] if r.strip() else ''
    print(f'{n} {t}: {res} | {msg}', flush=True)
