/** node prueba.ts [empresas]: corre ocho semanas en GW-BASIC y en TypeScript, y compara los archivos byte por byte.
 *
 *  Con --graba guarda en grabado.json lo que usa el tablero. Con --rapida compara contra lo grabado, sin BASIC. Necesita Node 22.18 o más nuevo y PC-BASIC (pip install pcbasic).
 */
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { corte, leeInventario, REGLAS, TODAS, type Corte, type Regla } from "./corte.ts";
import { dado, frontera, inventario, LIMITES, semana, SEMANAS } from "./empresas.ts";

const AQUI = import.meta.dirname;
const GRABADO = join(AQUI, "grabado.json");
const GRABADAS = [0, 1, 2, -1];

type Corredor = (inventario: Buffer, movimientos: string, hoy: string, limite: string) => Corte;

/** Las ocho semanas de una empresa. La -1 es la de los casos de frontera. */
function meses(semilla: number, corre: Corredor): { cortes: Corte[]; movimientos: string[] } {
  const d = dado(semilla), fijo = semilla < 0 ? frontera() : null;
  let estado = fijo?.inventario ?? inventario(d);
  const claves = leeInventario(estado).map((p) => p.clave.trim());
  const cortes: Corte[] = [], movimientos: string[] = [];
  SEMANAS.forEach((hoy, i) => {
    movimientos.push(fijo?.movimientos ?? semana(d, claves));
    cortes.push(corre(estado, movimientos[i], hoy, LIMITES[i]));
    estado = cortes[i].inventario;
  });
  return { cortes, movimientos };
}

const enBasic: Corredor = (inventario, movimientos, hoy, limite) => {
  const c = mkdtempSync(join(tmpdir(), "pino-"));
  copyFileSync(join(AQUI, "basic", "CORTE.BAS"), join(c, "CORTE.BAS"));
  writeFileSync(join(c, "INVENT.DAT"), inventario);
  writeFileSync(join(c, "MOVS.TXT"), movimientos);
  writeFileSync(join(c, "PARAM.TXT"), `${hoy},${limite}\r\n`);
  execFileSync("python3", ["-m", "pcbasic", "--interface=none", `--mount=C:${c}`, "--current-device=C", "-q", "CORTE.BAS"], { stdio: ["ignore", "ignore", "pipe"], timeout: 120_000 });
  const salida = { inventario: readFileSync(join(c, "INVENT.DAT")), reporte: readFileSync(join(c, "REPORTE.TXT"), "latin1").replaceAll("\r\n", "\n").replace("\x1a", "") };
  rmSync(c, { recursive: true });
  return salida;
};

const conReglas = (semilla: number, reglas: ReadonlySet<Regla>) => {
  try {
    return meses(semilla, (a, b, c, d) => corte(a, b, c, d, reglas)).cortes;
  } catch (e) {
    if (e instanceof RangeError) return e.message; // se detiene en lugar de perder piezas
    throw e;
  }
};
const sin = (r: Regla) => new Set([...TODAS].filter((x) => x !== r));
const huella = (c: Corte) => createHash("sha256").update(c.inventario).update(c.reporte).digest("hex").slice(0, 16);

const empresas = Math.max(Number(process.argv.slice(2).find((a) => /^\d+$/.test(a)) ?? 6), 3);
const semillas = [...Array(empresas).keys(), -1];
if (process.argv.includes("--rapida")) { // sin BASIC: contra lo grabado. Es lo que corre en una computadora sin PC-BASIC
  const g = JSON.parse(readFileSync(GRABADO, "utf8")).empresas;
  for (const s of GRABADAS) assert.deepEqual(meses(s, corte).cortes.map(huella), g[s].basic.map((c: { huella: string }) => c.huella), `empresa ${s}`);
  console.log("bien: TypeScript da lo mismo que lo grabado de BASIC");
  process.exit();
}
const viejos = new Map(semillas.map((s) => [s, meses(s, enBasic).cortes]));
for (const [s, viejo] of viejos) {
  const nuevo = meses(s, corte).cortes;
  viejo.forEach((v, i) => {
    assert.deepEqual(nuevo[i].reporte.split("\n"), v.reporte.split("\n"), `empresa ${s}, semana ${i + 1}: cambia el reporte`);
    assert.ok(nuevo[i].inventario.equals(v.inventario), `empresa ${s}, semana ${i + 1}: cambia el inventario`);
  });
}
console.log(`bien: ${empresas} empresas al azar y una de casos de frontera, ${semillas.length * SEMANAS.length} semanas iguales, byte por byte`);

for (const r of TODAS) {
  const nota = semillas.some((s) => {
    const n = conReglas(s, sin(r));
    return typeof n === "string" || n.some((c, i) => huella(c) !== huella(viejos.get(s)![i]));
  });
  assert.ok(nota, `la prueba no nota que falta ${r}`);
}
console.log(`bien: la prueba nota cuando falta cualquiera de las ${TODAS.size} reglas`);

const grabado = JSON.stringify({
  reglas: REGLAS, semanas: SEMANAS,
  empresas: Object.fromEntries(GRABADAS.map((s) => [s, {
    basic: viejos.get(s)!.map((c) => ({ huella: huella(c), reporte: c.reporte })),
    typescript: meses(s, corte).cortes.map(huella),
    productos: leeInventario(meses(s, corte).cortes[0].inventario).map((p) => ({ clave: p.clave.trim(), nombre: p.registro.toString("latin1", 8, 28).trim() })),
    inicial: leeInventario(s < 0 ? frontera().inventario : inventario(dado(s))).map((p) => p.existencia),
    existencias: viejos.get(s)!.map((c) => leeInventario(c.inventario).map((p) => p.existencia)),
    movimientos: meses(s, corte).movimientos.map((m) => m.trim().split(/\r?\n/)),
    sin: Object.fromEntries([...TODAS].map((r) => {
      const x = conReglas(s, sin(r));
      return [r, typeof x === "string" ? x : x.map((c) => c.reporte)];
    })),
  }])),
}) + "\n";
if (process.argv.includes("--graba")) writeFileSync(GRABADO, grabado);
assert.equal(readFileSync(GRABADO, "utf8"), grabado, "grabado.json no es lo que BASIC produce hoy: corre node prueba.ts --graba");
