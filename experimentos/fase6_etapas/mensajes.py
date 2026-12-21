import sys, glob, importlib.util, os
sys.path.insert(0,'/home/claude/repo_xyn')
def cargar(ruta, nombre):
    spec=importlib.util.spec_from_file_location(nombre, ruta, submodule_search_locations=[os.path.dirname(ruta)])
    m=importlib.util.module_from_spec(spec); sys.modules[nombre]=m; spec.loader.exec_module(m); return m
ANT=cargar('/home/claude/repo_xyn/pruebas/anterior/compilador/__init__.py','ant6')
import compilador as NUE
def msg(C, src):
    try:
        C.compilar(src); return 'OK '+' | '.join(t for t,_ in C.ultimos_avisos())
    except Exception as e:
        return 'ERR '+str(e)
fs=sorted(glob.glob('/home/claude/repo_xyn/experimentos/**/*.xyn', recursive=True))+sorted(glob.glob('/home/claude/repo_xyn/corpus/*.xyn'))
dif=0
for f in fs:
    s=open(f).read()
    loc='de' if f.endswith('_de.xyn') else 'es'
    try: a=msg(ANT, s); b=msg(NUE, s)
    except Exception as e: a=b='x'
    if a!=b:
        dif+=1
        if dif<=5: print('DIFIERE', f.replace('/home/claude/repo_xyn/',''), '\n  antes:', a[:200], '\n  ahora:', b[:200])
print(len(fs), 'programas;', dif, 'con mensajes distintos')
