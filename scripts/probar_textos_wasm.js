// Prueba directa de texto(x), mayusculas(t) y a < b en WebAssembly contra String, toUpperCase y < de este motor.
// Uso: node scripts/probar_textos_wasm.js modulo.wat [cuántos números]   (el módulo exporta numero, grande y antes)
const fs = require('fs'), path = require('path');
require(path.join(__dirname, '..', 'wasm', 'node_modules', 'wabt'))().then((wabt) => {
  const { buffer } = wabt.parseWat('m.wat', fs.readFileSync(process.argv[2], 'utf8')).toBinary({});
  const ex = new WebAssembly.Instance(new WebAssembly.Module(buffer), {}).exports;
  const leer = (p) => { const v = new DataView(ex.memoria.buffer), n = v.getInt32(p, true); let s = ''; for (let j = 0; j < n; j++) s += String.fromCharCode(v.getUint16(p + 8 + 2 * j, true)); return s; };
  const poner = (t) => { const p = ex.__nuevo(8 + ((2 * t.length + 7) & ~7)), v = new DataView(ex.memoria.buffer); v.setInt32(p, t.length, true); for (let j = 0; j < t.length; j++) v.setUint16(p + 8 + 2 * j, t.charCodeAt(j), true); return p; };
  let s = 12345n; const azar = () => (s = (s * 6364136223846793005n + 1442695040888963407n) & 0xffffffffffffffffn);
  const d = new DataView(new ArrayBuffer(8)), N = Number(process.argv[3] || 20000), xs = [5e-324, 1.7976931348623157e308, 2.2250738585072014e-308, 1e21, 1e-6, 1e-7, 1e23, 9007199254740993, 0.1 + 0.2, 123456789012345680000, 0, -0, NaN, Infinity, -Infinity];
  for (let e = -1074; e < 1024; e++) xs.push(2 ** e);
  for (let e = -323; e < 309; e++) xs.push(Number('1e' + e), -Number('1e' + e));
  for (let i = 0; i < N; i++) { const a = azar() ^ (azar() >> 32n); d.setBigUint64(0, a & 0xffffffffffffffffn); xs.push(d.getFloat64(0)); xs.push(Number(a % 100000000n) / 10 ** (i % 9)); }
  const malos = xs.filter((x) => { ex.__reiniciar(); return leer(ex.numero(x)) !== String(x); });
  console.log(`texto: ${xs.length} números, difieren ${malos.length}`, malos.slice(0, 5));
  const letras = []; for (let c = 0; c < 65536; c++) if (c < 0xd800 || c > 0xdfff) letras.push(String.fromCharCode(c));
  const mal = letras.filter((c) => { ex.__reiniciar(); return leer(ex.grande(poner(c))) !== c.toUpperCase(); });
  console.log(`mayusculas: ${letras.length} letras, difieren ${mal.length}`, mal.map((c) => c.charCodeAt(0).toString(16)).join(' '));
  const ts = ['', 'a', 'ab', 'b', 'z\uffee', 'z\u{1f600}', 'Z', 'ñ', 'n']; let o = 0;
  for (const a of ts) for (const b of ts) { ex.__reiniciar(); if (!!ex.antes(poner(a), poner(b)) !== (a < b)) o++; }
  console.log(`orden: ${ts.length ** 2} pares, difieren ${o}`);
  process.exitCode = malos.length || o ? 1 : 0;
});
