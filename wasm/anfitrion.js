// Presenta un módulo de WebAssembly de Xyn con la misma forma que el módulo de JavaScript:
// Xyn.anfitrion.{inicio, actualizar, dibujar} y Xyn.constantes, para que el anfitrión genérico no cambie.
// `info` lo escribe scripts/empaquetar_wasm.py: cómo está cada tipo en memoria, las firmas y los mensajes.
//
// El modelo se queda en la memoria del módulo: lo que recibe la página es un asa con su dirección. Se vuelve
// un valor de JavaScript solo si se guarda (JSON.stringify llama a toJSON), y un modelo que viene de JSON
// también entra. Las figuras sí se leen completas, porque la página las pinta.
//
// Los valores tienen la forma del módulo de JavaScript: un caso sin datos es su nombre, uno con datos es
// {c, a}, un registro es un objeto, un dato que falta es null y un Resultado es {ok, v}.
function xynDesdeWasm(instancia, info, opciones = {}) {
  const ex = instancia.exports, { tipos, firmas, mensajes } = info;
  const FALTA = 0x7ff8fa17a0000000n;
  const LIMITE = opciones.limite ?? 8 * 1024 * 1024;   // con más basura que esto, se compacta
  let vista = new DataView(ex.memoria.buffer);
  const v = () => (vista.buffer === ex.memoria.buffer ? vista : (vista = new DataView(ex.memoria.buffer)));
  const sacar = (d, t, w = v()) => (t === '#F' ? w.getFloat64(d, true) : w.getInt32(d, true));
  const poner = (d, x, t) => (t === '#F' ? v().setFloat64(d, x, true) : v().setInt32(d, x, true));
  const pedirTexto = (n) => 8 + ((2 * n + 7) & ~7);
  ex.__reiniciar();
  const BASE = ex.__nuevo(0);

  function leer(x, t) {
    if (t === '#F') return x;
    if (t === '#B') return x !== 0;
    if (t === '#T') { let s = ''; const w = v(), n = w.getInt32(x, true); for (let j = 0; j < n; j++) s += String.fromCharCode(w.getUint16(x + 8 + 2 * j, true)); return s; }
    if (Array.isArray(t)) {
      if (t[0] === 'R') { const ok = sacar(x, '#B') === 1, at = t[ok ? 1 : 2]; return { ok, v: leer(sacar(x + 8, at), at) }; }
      const n = sacar(x, '#B'), l = new Array(n);
      for (let j = 0; j < n; j++) l[j] = leer(sacar(x + 8 + 8 * j, t[1]), t[1]);
      return l;
    }
    const d = tipos[t];
    if (d.campos) {
      const r = {};
      d.campos.forEach(([n, ft, puede], j) => { r[n] = puede && falta(x + 8 * j, ft) ? null : leer(sacar(x + 8 * j, ft), ft); });
      return r;
    }
    const [c, as] = d.ctores[sacar(x, '#B')];
    return as.length ? { c, a: as.map((at, j) => leer(sacar(x + 8 * (j + 1), at), at)) } : c;
  }
  const falta = (d, t) => (t === '#F' ? v().getBigUint64(d, true) === FALTA : v().getInt32(d, true) === -1);

  function escribir(x, t) {
    if (t === '#F') return x;
    if (t === '#B') return x ? 1 : 0;
    if (t === '#T') { const p = ex.__nuevo(pedirTexto(x.length)); poner(p, x.length, '#B'); for (let j = 0; j < x.length; j++) v().setUint16(p + 8 + 2 * j, x.charCodeAt(j), true); return p; }
    if (Array.isArray(t)) {
      if (t[0] === 'R') { const p = ex.__nuevo(16), at = t[x.ok ? 1 : 2]; poner(p, x.ok ? 1 : 0, '#B'); poner(p + 8, escribir(x.v, at), at); return p; }
      const p = ex.__nuevo(8 + 8 * x.length); poner(p, x.length, '#B');
      x.forEach((y, j) => poner(p + 8 + 8 * j, escribir(y, t[1]), t[1]));
      return p;
    }
    const d = tipos[t];
    if (d.campos) {
      const p = ex.__nuevo(8 * d.campos.length);
      d.campos.forEach(([n, ft, puede], j) => {
        if (x[n] === undefined) throw new Error(`el modelo guardado no tiene el campo «${n}»`);
        if (puede && x[n] === null) { if (ft === '#F') v().setBigUint64(p + 8 * j, FALTA, true); else poner(p + 8 * j, -1, ft); }
        // JSON escribe NaN y los infinitos como null
        else poner(p + 8 * j, escribir(x[n], ft), ft);
      });
      return p;
    }
    const c = typeof x === 'string' ? x : x.c, i = d.ctores.findIndex(([n]) => n === c);
    if (i < 0) throw new Error(`«${c}» no es un caso de ${t}`);
    const as = d.ctores[i][1], p = ex.__nuevo(8 * (1 + as.length));
    poner(p, i, '#B');
    as.forEach((at, j) => poner(p + 8 * (j + 1), escribir(x.a[j], at), at));
    return p;
  }

  // Copia el modelo al principio de la memoria y suelta lo demás. Lo que estaba compartido sigue compartido,
  // y lo que está antes de BASE (textos escritos y constantes) no se mueve.
  function compactar(dir, t) {
    const w = new DataView(ex.memoria.buffer.slice(0)), hechos = new Map();
    ex.__reiniciar();
    const campo = (de, a, ft) => {
      if (ft === '#F' || ft === '#B') v().setBigUint64(a, w.getBigUint64(de, true), true);
      else poner(a, mover(w.getInt32(de, true), ft), '#B');
    };
    function mover(p, ty) {
      if (p < BASE) return p;                   // también -1, que es Falta
      if (hechos.has(p)) return hechos.get(p);
      const n = w.getInt32(p, true), d = tipos[ty], lista = Array.isArray(ty) && ty[0] === 'L', res = Array.isArray(ty) && ty[0] === 'R';
      const mide = ty === '#T' ? pedirTexto(n) : lista ? 8 + 8 * n : res ? 16 : d.campos ? 8 * d.campos.length : 8 * (1 + d.ctores[n][1].length);
      const q = ex.__nuevo(mide);
      hechos.set(p, q);
      if (ty === '#T') { for (let j = 0; j < mide; j += 8) v().setBigUint64(q + j, w.getBigUint64(p + j, true), true); return q; }
      if (d && d.campos) { d.campos.forEach(([, ft], j) => campo(p + 8 * j, q + 8 * j, ft)); return q; }
      poner(q, n, '#B');
      if (lista) for (let j = 0; j < n; j++) campo(p + 8 + 8 * j, q + 8 + 8 * j, ty[1]);
      else (res ? [ty[n ? 1 : 2]] : d.ctores[n][1]).forEach((at, j) => campo(p + 8 * (j + 1), q + 8 * (j + 1), at));
      return q;
    }
    return mover(dir, t);
  }

  function llamar(f, args) {
    ex.__motivo.value = 0;
    try { return ex[f](...args); } catch (e) {
      const m = ex.__motivo.value;
      throw m > 0 ? new Error(mensajes[m - 1]) : e;
    }
  }

  const { inicio, actualizar, dibujar } = info.anfitrion, tm = info.modelo, te = info.evento;
  let epoca = 0, compactadas = 0;
  class Asa {
    constructor(dir) { this.dir = dir; this.epoca = epoca; }
    toJSON() { return leer(dirDe(this), tm); }
  }
  function dirDe(m) {
    if (!(m instanceof Asa)) return escribir(m, tm);
    if (m.epoca !== epoca) throw new Error('este modelo ya se soltó de la memoria');
    return m.dir;
  }
  const anfitrion = {
    inicio: () => new Asa(llamar(inicio, [])),
    actualizar(m, e) {
      if (m instanceof Asa && ex.__nuevo(0) - BASE > LIMITE) {
        const d = compactar(dirDe(m), tm);
        epoca++; compactadas++;
        m.dir = d; m.epoca = epoca;             // el asa que tiene la página sigue sirviendo; las viejas no
      }
      return new Asa(llamar(actualizar, [dirDe(m), escribir(e, te)]));
    },
    dibujar: (m) => leer(llamar(dibujar, [dirDe(m)]), firmas.dibujar),
  };
  return { anfitrion, constantes: info.constantes, memoria: () => ({ usada: ex.__nuevo(0) - BASE, total: ex.memoria.buffer.byteLength, compactadas }) };
}
if (typeof module !== 'undefined') module.exports = { xynDesdeWasm };
