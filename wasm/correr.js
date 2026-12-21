// Ensambla un módulo WAT con wabt y corre una lista de llamadas.
// Uso: node correr.js modulo.wat < llamadas.json  →  una línea de JSON con los resultados.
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
  const llamadas = JSON.parse(fs.readFileSync(0, 'utf8'));
  const res = llamadas.map(([f, args, booleanos]) => {
    try {
      const v = inst.exports[f](...args.map(leer).map((a, i) => (booleanos[i] ? (a ? 1 : 0) : a)));
      return { v: escribir(v) };
    } catch (e) {
      return { para: e instanceof WebAssembly.RuntimeError ? 'trampa' : String(e) };
    }
  });
  process.stdout.write(JSON.stringify(res) + '\n');
});
