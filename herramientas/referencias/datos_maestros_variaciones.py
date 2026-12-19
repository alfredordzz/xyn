"""Prueba la herramienta con 200 variaciones de los textos (mayúsculas y espacios) contra la referencia."""
import os, sys, random, copy
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(AQUI)),'prototipo')); sys.path.insert(0,AQUI)
import xyn, datos_maestros_referencia as R
d=xyn.compilar(open(os.path.join(os.path.dirname(AQUI),'datos_maestros.xyn')).read())[0]; it=xyn.Interprete(d,[])
P,M=R.leer()
def var(t,rng):
    op=rng.choice(['up','low','sp2','trail','none'])
    if op=='up': return t.upper()
    if op=='low': return t.lower()
    if op=='sp2': return t.replace(' ','  ',1)
    if op=='trail': return t+' '
    return t
rng=random.Random(3); ok=0; n=200
for k in range(n):
    m=copy.deepcopy(M); p=copy.deepcopy(P)
    for _ in range(3):
        x=rng.choice(m); x['descripcion']=var(x['descripcion'],rng)
    q=rng.choice(p); q['nombre']=var(q['nombre'],rng)
    ref=R.hallazgos(p,m)
    xm=[dict(clave=a['clave'],descripcion=a['descripcion'],unidad=a['unidad'],proveedor=a['proveedor'],parte=a['parte'],precio=a['precio'],entrega=a['entrega'],dueno=a['dueno'],estado=a['estado']) for a in m]
    tool=it.llamar('hallazgos_de',[xm,p])
    same=len(tool)==len(ref) and all(float(a['regla'])==b['regla'] and all(a[c]==b[c] for c in ['clave','campo','otro','severidad','dueno']) for a,b in zip(tool,ref))
    ok+=same
print('datos variados:',ok,'de',n,'iguales a la referencia')
