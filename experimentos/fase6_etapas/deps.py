import ast, sys, builtins, os, json
RAIZ='/home/claude/repo_xyn/compilador'
ETAPAS=['lexico','diagnosticos','unidades','origen','sintaxis','referencias','tipos','interprete','propiedades','herramientas','etapas']
defs={}; usos={}
for e in ETAPAS:
    t=ast.parse(open(f'{RAIZ}/{e}.py').read())
    d=set()
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): d.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                for x in ast.walk(tg):
                    if isinstance(x,ast.Name): d.add(x.id)
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: d.add((a.asname or a.name).split('.')[0])
    # nombres locales en cualquier lugar (params, asignaciones) para descartarlos
    loc=set()
    for x in ast.walk(t):
        if isinstance(x,ast.arg): loc.add(x.arg)
        if isinstance(x,ast.Name) and isinstance(x.ctx,(ast.Store,ast.Del)): loc.add(x.id)
        if isinstance(x,(ast.FunctionDef,ast.ClassDef)): loc.add(x.name)
        if isinstance(x,(ast.Import,ast.ImportFrom)):
            for a in x.names: loc.add((a.asname or a.name).split('.')[0])
        if isinstance(x,ast.ExceptHandler) and x.name: loc.add(x.name)
    u={x.id for x in ast.walk(t) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
    defs[e]=d; usos[e]=u-loc-set(dir(builtins))
dueno={}
for e in ETAPAS:
    for n in defs[e]: dueno.setdefault(n,e)
res={}
for e in ETAPAS:
    por={}
    for n in sorted(usos[e]):
        o=dueno.get(n)
        if o and o!=e: por.setdefault(o,[]).append(n)
    sin=[n for n in usos[e] if n not in dueno]
    res[e]=por
    print(f'== {e}  ({len(defs[e])} definidos)')
    for o,ns in por.items():
        mark='' if ETAPAS.index(o)<ETAPAS.index(e) else '  <-- de una etapa POSTERIOR'
        print(f'   de {o}: {", ".join(ns)}{mark}')
    if sin: print('   sin dueño:', sin)
json.dump(res, open('/home/claude/f6/deps.json','w'), indent=1)
