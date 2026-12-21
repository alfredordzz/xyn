// WAT por la entrada → WebAssembly binario por la salida. Uso: node ensamblar.js < modulo.wat > modulo.wasm
require('wabt')().then((wabt) => {
  const m = wabt.parseWat('modulo.wat', require('fs').readFileSync(0, 'utf8'));
  process.stdout.write(Buffer.from(m.toBinary({}).buffer));
});
