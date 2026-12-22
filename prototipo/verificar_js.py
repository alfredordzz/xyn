"""Revisa las propiedades de un módulo sobre el JavaScript que corre en la página, no sobre el intérprete.

Cómo funciona:
1. Traduce el módulo a JavaScript con sus propiedades.
2. Python arma los valores de las variables que no son recorridos (números, textos, registros...),
   con el mismo generador del verificador, y los manda a Node.
3. Node arma los recorridos con clics sobre las zonas que dibuja el JavaScript, corre cada propiedad
   con sus 300 casos y reporta el primer caso que falla.
4. Si algo falla, Python repite ese caso en el intérprete. Si el intérprete también falla, simplifica el
   contraejemplo como siempre; si no, reporta que el intérprete y el navegador no coinciden.
"""
import decimal, json, os, random, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xyn, xyn_js

ARNES = r'''
const fs = require("fs");
const datos = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
function rng(semilla) { let a = semilla >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const A = Xyn.anfitrion;
let azar = rng(datos.semilla);
function largoAlAzar() { return Math.min(Math.floor(-Math.log(1 - azar()) * 20), 80); }
let ultimo = [];
function semillaDe(clave) { let h = datos.semilla >>> 0; for (const c of clave) h = Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0; return h; }
function recorrido(clave) {
  // clics al azar sobre las zonas que se ven; prefiere los que llevan a un estado nuevo.
  // Cada recorrido tiene su propia semilla: sale igual aunque las propiedades se repartan entre varios procesos.
  azar = rng(semillaDe(clave));
  let m = A.inicio(); const vistos = [m]; const clics = []; ultimo = clics;
  const largo = largoAlAzar();
  for (let k = 0; k < largo; k++) {
    const zonas = A.dibujar(m).filter(f => f.c === "Zona").map(f => f.a[4]);
    if (zonas.length === 0) break;
    let e = null, sig = null;
    for (let i = 0; i < 4; i++) {
      e = datos.cargas.length && azar() < 0.08 ? datos.cargas[Math.floor(azar() * datos.cargas.length)] : zonas[Math.floor(azar() * zonas.length)];
      ultimo = clics.concat([e]);
      sig = A.actualizar(m, e);
      if (!vistos.some(v => __igual(v, sig))) break;
    }
    clics.push(e); m = sig; vistos.push(m);
  }
  return clics;
}
const recorridos = new Map();
const salida = [];
const t0 = Date.now();
Xyn.propiedades.forEach((p, k) => {
  if (datos.solo && !datos.solo.includes(k)) return;
  const plan = datos.propiedades[k];
  let falla = null;
  for (let i = 0; i < (plan.vars.length ? datos.casos : 1); i++) {
    const args = [];
    let roto = null;
    for (let j = 0; j < plan.vars.length; j++) {
      const v = plan.vars[j];
      if (v.recorrido) {
        const clave = i + ":" + v.cual;
        if (!recorridos.has(clave)) {
          try { recorridos.set(clave, recorrido(clave)); } catch (x) { roto = { clics: ultimo, motivo: String(x.message || x) }; break; }
        }
        args.push(recorridos.get(clave));
      } else {
        args.push(plan.valores[i][j]);
      }
    }
    if (roto) { falla = { caso: i, roto }; break; }
    let ok;
    try { ok = p.f(...args); } catch (x) { ok = false; }
    if (!ok) { falla = { caso: i, args }; break; }
  }
  salida.push({ k, texto: p.texto, falla });
});
fs.writeFileSync(process.argv[3], JSON.stringify({ resultados: salida, ms: Date.now() - t0 }));
'''


def plano(v, M=None):
    M = M or xyn  # el compilador cuyos valores se pasan; la regresión usa también el anterior
    if v is getattr(M, 'FALTA', None):
        return None          # un dato que falta: null en la página
    if isinstance(v, M.Ctor):
        return v.nombre if not v.args else {'c': v.nombre, 'a': [plano(x, M) for x in v.args]}
    if isinstance(v, list):
        return [plano(x, M) for x in v]
    if isinstance(v, dict):
        return {k: plano(x, M) for k, x in v.items()}
    if isinstance(v, M.Res):
        return {'ok': v.ok, 'v': plano(v.valor, M)}
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float, decimal.Decimal)):
        return float(v)
    return v


def desplano(v, t, gen):
    """Del valor de JavaScript al del intérprete, guiándose por el tipo."""
    if v is None and t[0] != 'Nada':
        return xyn.FALTA
    n = t[0]
    if n == 'Recorrido':
        return desplano(v, ('Lista', gen.evento()), gen)
    if n in ('Flotante', 'N', 'Decimal', 'Rango'):
        return float(v)
    if n in ('Texto', 'Bool'):
        return v
    if n == 'Lista':
        return [desplano(x, t[1], gen) for x in v]
    if n in gen.registros:
        return {cn: desplano(v[cn], ct, gen) for cn, ct in gen.registros[n]}
    if n in gen.tipos:
        ctors, args = gen.tipos[n]
        if isinstance(v, str):
            return xyn.Ctor(v)
        a = dict(zip(ctors, args))[v['c']]
        return xyn.Ctor(v['c'], [desplano(x, at, gen) for x, at in zip(v['a'], a)])
    if n == 'Resultado':
        return xyn.Res(v['ok'], desplano(v['v'], t[1] if v['ok'] else t[2], gen))
    return v


def correr_en_node(decl, casos=300, semilla=2026, trabajos=None, M=None, J=None, forzar_flotante=False):
    """Corre las propiedades de un árbol en Node y regresa (props, resultados, ms, segundos, gen).
    M y J son el compilador y el traductor a usar; por omisión, los actuales. La regresión los cambia
    por los de la versión anterior."""
    M = M or xyn; J = J or xyn_js
    js = J.compilar_js(decl, propiedades=True, **({'forzar_flotante': True} if forzar_flotante else {}))
    rng = random.Random(semilla)
    gen = M.Generador(decl, rng)
    props = [d for d in decl if d[0] == 'propiedad']
    plan = []
    for d in props:
        vars_ = d[2]
        orden_r = {}
        vs = []
        for v, t in vars_:
            if t == ('Recorrido',):
                orden_r[v] = len(orden_r)
                vs.append({'recorrido': True, 'cual': orden_r[v]})
            else:
                vs.append({'recorrido': False})
        valores = []
        for _ in range(casos):
            gen.nuevo_caso()
            valores.append([None if t == ('Recorrido',) else plano(gen.valor(t), M) for v, t in vars_])
        plan.append({'vars': vs, 'valores': valores})
    # las cargas que los recorridos meten entre los clics: las arma el mismo generador
    cargas = []
    for _ in range(60 if getattr(gen, 'cargas', None) else 0):
        gen.nuevo_caso(); cargas.append(plano(gen.carga(rng.choice(sorted(gen.cargas))), M))
    # las propiedades se reparten entre varios procesos de node, uno por núcleo
    trabajos = max(1, min(trabajos or os.cpu_count() or 1, len(props) or 1))
    with tempfile.TemporaryDirectory() as tmp:
        ruta_js = os.path.join(tmp, 'v.js')
        open(ruta_js, 'w').write(js + '\n' + ARNES)
        t0 = time.time()
        procs = []
        for w in range(trabajos):
            ruta_in, ruta_out = os.path.join(tmp, f'in{w}.json'), os.path.join(tmp, f'out{w}.json')
            solo = list(range(w, len(props), trabajos))
            with open(ruta_in, 'w') as fh:
                json.dump({'semilla': semilla, 'casos': casos, 'propiedades': plan, 'solo': solo, 'cargas': cargas}, fh)
            procs.append((subprocess.Popen(['node', '--stack-size=8000', ruta_js, ruta_in, ruta_out]), ruta_out))
        partes, ms = {}, 0
        for pr, ruta_out in procs:
            if pr.wait() != 0:
                raise subprocess.CalledProcessError(pr.returncode, 'node')
            with open(ruta_out) as fh:
                r = json.load(fh)
            ms = max(ms, r['ms'])
            for x in r['resultados']:
                partes[x['k']] = x
        res = {'resultados': [partes[k] for k in range(len(props))], 'ms': ms}
        segundos_node = time.time() - t0
    return props, res, segundos_node, gen


def revisar(fuente, casos=300, semilla=2026, locale='es', trabajos=None):
    decl = xyn.compilar(fuente, locale)[0]
    props, res, segundos_node, gen = correr_en_node(decl, casos, semilla, trabajos)
    it = xyn.Interprete(decl, [])
    gen.it = it
    out = []
    for d, r in zip(props, res['resultados']):
        _, texto, vars_, e, n = d
        f = r['falla']
        if f is None:
            out.append((texto, None, None))
            continue
        if 'roto' in f:
            clics = desplano(f['roto']['clics'], ('Recorrido',), gen)
            clics, motivo = xyn.encoger_recorrido_roto(it, gen, clics, f['roto']['motivo'])
            out.append((texto, {'recorrido': xyn.fmt_tipado(clics, ('Recorrido',), gen) + ' · ' + motivo}, 'coinciden'))
            continue
        env = {v: desplano(a, t, gen) for (v, t), a in zip(vars_, f['args'])}
        if xyn.pasa(it, e, env):
            out.append((texto, {v: str(f['args'][k])[:300] for k, (v, _) in enumerate(vars_)}, 'NO COINCIDEN: el intérprete acepta este caso'))
            continue
        peq = xyn.encoger(it, e, env, dict(vars_), gen)
        f = {v: xyn.fmt_tipado(peq[v], t, gen) if t[0] not in ('Decimal', 'Flotante', 'N', 'Rango') else peq[v] for v, t in vars_}
        motivo = xyn.motivo_de(it, e, peq)
        if motivo:
            f['motivo'] = motivo      # un contrato roto se dice, también en una propiedad sin variables
        out.append((texto, f, 'coinciden'))
    return out, res['ms'] / 1000, segundos_node


if __name__ == '__main__':
    t = time.time()
    out, s_props, s_node = revisar(open(sys.argv[1]).read(), casos=int(sys.argv[2]) if len(sys.argv) > 2 else 300)
    fallan = [o for o in out if o[1] is not None]
    for texto, f, acuerdo in fallan:
        print('FALLA', texto, '|', acuerdo, '|', f)
    print(f'{len(out)} propiedades, {len(out) - len(fallan)} pasan · propiedades en Node {s_props:.1f} s · total {time.time() - t:.1f} s')
