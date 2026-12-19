import os
import sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'prototipo')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import xyn, pronostico_referencia as R
d0=xyn.compilar(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pronostico_demanda.xyn')).read())[0]; it=xyn.Interprete(d0,[])
M={'PM':'Movil','SES':'Simple','Holt':'Holt','Est':'Estacional'}
dif=0; casos=0; mx=0
for clave,d in R.D.items():
    dd=[float(x) for x in d]
    for c in R.candidatos():
        F,fut=R.un_paso(d,*c)
        met=xyn.Ctor(M[c[0]])
        pts=it.llamar('pronosticos',[dd,met,float(c[1]),round(c[2]*10)*1.0,round(c[3]*10)*1.0])
        tool={p['mes']:p['valor'] for p in pts}
        ref={**{t:F[t] for t in F}, **{37+h:fut[h] for h in range(6)}}
        casos+=1
        if set(tool)!=set(ref): dif+=1; print('meses', clave,c,sorted(set(tool)^set(ref))[:5]); continue
        e=max(abs(tool[t]-ref[t]) for t in ref); mx=max(mx,e)
        md=it.llamar('medidas',[dd,pts]); rm=R.errores(d,F)
        if e>1e-6 or abs(md['mape']-rm[0])>1e-9 or abs(md['mae']-rm[1])>1e-9 or abs(md['sesgo']-rm[2])>1e-9: dif+=1; print('valor',clave,c,e)
print('combinaciones', casos, 'diferencias', dif, 'mayor diferencia', mx)
for clave,d in R.D.items():
    m=it.llamar('mundo_inicial',[])
    m=it.llamar('actualizar',[m,xyn.Ctor('Elegir',[clave])]) if False else m
import math
for clave,d in R.D.items():
    m=it.llamar('mundo_inicial',[]); m=it.llamar('actualizar',[m,xyn.Ctor('Elegir',[clave])]); m=it.llamar('actualizar',[m,xyn.Ctor('PedirMejor')])
    b=R.mejor(d)
    print(clave,'herramienta:',m['metodo'].nombre,m['n'],m['alfa10'],m['beta10'],'· referencia:',b[1],round(b[0],2))
    textos=xyn.Interprete(d0,[]).llamar('encabezado',[m])
    print('   encabezado:', [f.args[2] for f in textos if f.nombre=='Etiqueta'][:12])
    F,fut=R.un_paso(d,*b[1]); vals=list(d)+[F[t] for t in range(2,37) if t in F]+fut
    print('   tope', it.llamar('tope',[m]), 'referencia', 50*math.ceil(1.1*max(vals)/50-1e-12), 'total', round(sum(fut)))
