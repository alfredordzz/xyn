// Ensambla un módulo WAT con wabt y corre una lista de llamadas.
// Uso: node correr.js modulo.wat < entrada.json  →  una línea de JSON con los resultados.
// La entrada es {tipos, llamadas}: `tipos` dice cómo está cada registro o caso en memoria
// ({campos: [[nombre, tipo]]} o {ctores: [[nombre, [tipos]]]}); cada llamada es
// [función, argumentos, tipos de los argumentos, tipo del resultado]. Un tipo es 'F' (Flotante),
// 'B' (sí o no), ['L', tipo] (una lista) o el nombre de un registro o caso.
// Un registro va como objeto {campo: valor}; un caso, como {c: nombre, a: [datos]}; {$mismo: i}
// es el mismo valor que el argumento i (la misma dirección, no una copia).
// Los números que JSON no tiene (NaN, infinito, -0) van como texto, en las dos direcciones.
const fs = require('fs');
const leer = (v) => (v === 'NaN' ? NaN : v === 'Infinity' ? Infinity : v === '-Infinity' ? -Infinity : v === '-0' ? -0 : v);
const escribir = (v) => {
  if (typeof v !== 'number') return v;
  if (Number.isNaN(v)) return 'NaN';
  if (v === Infinity) return 'Infinity';
  if (v === -Infinity) return '-Infinity';
  if (Object.is(v, -0)) return '-0';
  return v;
};
require('wabt')().then((wabt) => {
  const wat = fs.readFileSync(process.argv[2], 'utf8');
  const m = wabt.parseWat('modulo.wat', wat);
  const { buffer } = m.toBinary({});
  const inst = new WebAssembly.Instance(new WebAssembly.Module(buffer), {});
  const ex = inst.exports;
  const { tipos, llamadas } = JSON.parse(fs.readFileSync(0, 'utf8'));
  // la memoria puede crecer y cambiar de buffer: se lee cada vez
  const vista = () => new DataView(ex.memoria.buffer);
  const poner = (dir, x, t) => (t === 'F' ? vista().setFloat64(dir, x, true) : vista().setInt32(dir, x, true));
  const sacar = (dir, t) => (t === 'F' ? vista().getFloat64(dir, true) : vista().getInt32(dir, true));
  const nuevaLista = (n) => { const p = ex.__nuevo(8 + 8 * n); poner(p, n, 'B'); return p; };
  const aMemoria = (v, t) => {
    if (t === 'F') return leer(v);
    if (t === 'B') return v ? 1 : 0;
    if (Array.isArray(t)) {
      const p = nuevaLista(v.length);
      v.forEach((x, j) => poner(p + 8 + 8 * j, aMemoria(x, t[1]), t[1]));
      return p;
    }
    const d = tipos[t];
    if (d.campos) {
      const p = ex.__nuevo(8 * d.campos.length);
      d.campos.forEach(([n, ft], j) => poner(p + 8 * j, aMemoria(v[n], ft), ft));
      return p;
    }
    const i = d.ctores.findIndex(([c]) => c === v.c);
    const args = d.ctores[i][1];
    const p = ex.__nuevo(8 * (1 + args.length));
    poner(p, i, 'B');
    args.forEach((at, j) => poner(p + 8 * (j + 1), aMemoria(v.a[j], at), at));
    return p;
  };
  const deMemoria = (x, t) => {
    if (t === 'F') return escribir(x);
    if (t === 'B') return x !== 0;
    if (Array.isArray(t)) {
      const n = sacar(x, 'B');
      return Array.from({ length: n }, (_, j) => deMemoria(sacar(x + 8 + 8 * j, t[1]), t[1]));
    }
    const d = tipos[t];
    if (d.campos) {
      const r = {};
      d.campos.forEach(([n, ft], j) => { r[n] = deMemoria(sacar(x + 8 * j, ft), ft); });
      return r;
    }
    const [c, args] = d.ctores[sacar(x, 'B')];
    return { c, a: args.map((at, j) => deMemoria(sacar(x + 8 * (j + 1), at), at)) };
  };
  const res = llamadas.map(([f, args, ptipos, rtipo]) => {
    try {
      ex.__reiniciar();
      const dirs = [];
      args.forEach((a, i) => dirs.push(a && a.$mismo !== undefined ? dirs[a.$mismo] : aMemoria(a, ptipos[i])));
      const v = ex[f](...dirs);
      return { v: deMemoria(v, rtipo) };
    } catch (e) {
      return { para: e instanceof WebAssembly.RuntimeError ? 'trampa' : String(e) };
    }
  });
  process.stdout.write(JSON.stringify(res) + '\n');
});
