// La misma sesión en el módulo de JavaScript y en el de WebAssembly, clic por clic.
// Uso: node comparar_sesiones.js modulo.js modulo.wasm info.json [sesiones] [clics] [semilla] [límite de memoria]
// Hace lo que hace el anfitrión de las páginas: inicio, dibujar, y por cada clic actualizar, dibujar y guardar.
// El clic cae en un punto que cubre alguna Zona del dibujo, y recibe el evento la de más arriba, como en la página.
// Cada tanto recarga: el modelo pasa por JSON, como en localStorage, y sigue desde ahí.
// Después de cada clic compara el dibujo completo y el modelo, número por número con Object.is.
const fs = require('fs'), path = require('path');
const { xynDesdeWasm } = require(path.join(__dirname, '..', 'wasm', 'anfitrion.js'));
const [, , fjs, fwasm, finfo, S = 100, C = 60, semilla = 1, limite] = process.argv;
const J = new Function(fs.readFileSync(fjs, 'utf8') + '\nreturn Xyn;')();
const modulo = new WebAssembly.Module(fs.readFileSync(fwasm)), info = JSON.parse(fs.readFileSync(finfo, 'utf8'));
let s = BigInt(semilla) + 99n;
const azar = (n) => { s = (s * 6364136223846793005n + 1442695040888963407n) & 0xffffffffffffffffn; return Number((s >> 33n) % BigInt(n)); };
function dif(a, b, d = '') {
  if (Object.is(a, b)) return null;
  if (typeof a !== 'object' || typeof b !== 'object' || !a || !b) return `${d}: ${a} ≠ ${b}`;
  const ka = Object.keys(a), kb = Object.keys(b);
  if (ka.length !== kb.length) return `${d}: ${ka.length} partes ≠ ${kb.length}`;
  for (const k of ka) { const r = dif(a[k], b[k], `${d}.${k}`); if (r) return r; }
  return null;
}
const intenta = (f) => { try { return { v: f() }; } catch (e) { return { e: e.message }; } };
const t = { sesiones: 0, clics: 0, figuras: 0, recargas: 0, contratos: 0, compactadas: 0, memoria: 0, ms_js: 0, ms_wasm: 0 }, eventos = new Set(), difieren = [];
const reloj = (k, f) => { const a = process.hrtime.bigint(); const r = f(); t[k] += Number(process.hrtime.bigint() - a) / 1e6; return r; };
for (let i = 0; i < S && difieren.length < 5; i++) {
  const W = xynDesdeWasm(new WebAssembly.Instance(modulo, {}), info, limite === undefined ? {} : { limite: Number(limite) });
  let mj = J.anfitrion.inicio(), mw = W.anfitrion.inicio();
  let fj = J.anfitrion.dibujar(mj), fw = W.anfitrion.dibujar(mw);
  t.sesiones++;
  for (let c = 0; ; c++) {
    const r = dif(fj, fw, 'dibujo') || dif(mj, mw.toJSON ? mw.toJSON() : mw, 'modelo');
    if (r) { difieren.push(`sesión ${i}, clic ${c}: ${r}`); break; }
    t.figuras += fj.length;
    if (c >= C) break;
    if (azar(25) === 0) { mj = JSON.parse(JSON.stringify(mj)); mw = JSON.parse(JSON.stringify(mw)); t.recargas++; }
    const zonas = fj.filter((f) => f.c === 'Zona'), z = zonas[azar(zonas.length)];
    const x = z.a[0] + z.a[2] * (azar(98) + 1) / 100, y = z.a[1] + z.a[3] * (azar(98) + 1) / 100;
    const arriba = (fs_) => fs_.filter((f) => f.c === 'Zona' && x >= f.a[0] && x <= f.a[0] + f.a[2] && y >= f.a[1] && y <= f.a[1] + f.a[3]).pop().a[4];
    const ej = arriba(fj), ew = arriba(fw);
    eventos.add(typeof ej === 'string' ? ej : ej.c);
    const a = reloj('ms_js', () => intenta(() => { const m = J.anfitrion.actualizar(mj, ej); return [m, J.anfitrion.dibujar(m)]; }));
    const b = reloj('ms_wasm', () => intenta(() => { const m = W.anfitrion.actualizar(mw, ew); return [m, W.anfitrion.dibujar(m)]; }));
    t.clics++;
    if (a.e !== undefined || b.e !== undefined) {
      if (a.e !== b.e) difieren.push(`sesión ${i}, clic ${c}: JS «${a.e}», WebAssembly «${b.e}»`);
      t.contratos++; break;
    }
    [mj, fj] = a.v; [mw, fw] = b.v;
  }
  const m = W.memoria(); t.compactadas += m.compactadas; t.memoria = Math.max(t.memoria, m.total);
}
const total = info.tipos[info.evento].ctores.map(([n]) => n);
console.log(JSON.stringify({ ...t, ms_js: Math.round(t.ms_js), ms_wasm: Math.round(t.ms_wasm), eventos: `${eventos.size}/${total.length}`, sin_tocar: total.filter((n) => !eventos.has(n)), difieren }));
process.exitCode = difieren.length ? 1 : 0;
