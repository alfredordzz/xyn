// Punto de reorden con demandas que vencen. Traducción a TypeScript del módulo de Xyn. Datos inventados.
const HOY = 355, SIN_DEMANDA = 999, DIAS_MAXIMO = 30, DIAS_VIGILAR = 7, VIGENCIA = 30;

// Orígenes como tipos con marca: un número vencido no se puede pasar donde se pide uno supuesto.
type Supuesto = number & { readonly __origen: "supuesto" };
type Vencido = number & { readonly __origen: "vencido" };
type Apertura = { caso: "Vigente"; d: Supuesto } | { caso: "Vencido"; d: Vencido; dias: number };

// La demanda solo se abre con abrir(hoy) o se lee a la vista con aunqueVencido().
class Demanda {
  readonly #valor: number;
  constructor(valor: number, readonly calculada: number) { this.#valor = valor; }
  abrir(hoy: number): Apertura {
    const edad = hoy - this.calculada;
    return edad <= VIGENCIA ? { caso: "Vigente", d: this.#valor as Supuesto } : { caso: "Vencido", d: this.#valor as Vencido, dias: edad };
  }
  aunqueVencido(): Vencido { return this.#valor as Vencido; }
}

interface Material {
  readonly clave: string; readonly descripcion: string; readonly inventario: number; readonly transito: number;
  readonly demanda: Demanda; readonly entrega: number; readonly seguridad: number; readonly lote: number; readonly precio: number;
}
interface Fila { clave: string; estado: string; cobertura: Vencido; cantidad: number; valor: number; vencida: boolean }

const mat = (clave: string, descripcion: string, inventario: number, transito: number, dem: number, entrega: number,
  seguridad: number, lote: number, precio: number, calc: number): Material =>
  ({ clave, descripcion, inventario, transito, demanda: new Demanda(dem, calc), entrega, seguridad, lote, precio });

const materialesBase = (): Material[] => [
  mat("RF-101", "Rodamiento 6205", 120, 0, 8, 10, 5, 50, 92, 350),
  mat("RF-102", "Sello de flecha 45 mm", 40, 60, 6, 14, 4, 20, 61, 320),
  mat("RF-103", "Filtro de aceite FX-10", 300, 0, 12, 7, 3, 24, 185, 355),
  mat("RF-104", "Banda BD-22", 15, 0, 2, 20, 10, 10, 310, 300),
  mat("RF-105", "Tornillo M12 x 40", 2000, 500, 150, 5, 2, 500, 4.2, 352),
  mat("RF-106", "Grasa de litio EP2", 0, 0, 0, 12, 5, 6, 74, 340),
  mat("RF-107", "Pintura epóxica gris", 18, 12, 3, 12, 3, 4, 410, 290),
  mat("RF-108", "Empaque de cartón 40 x 30", 900, 0, 60, 5, 2, 100, 12.5, 349),
  mat("RF-109", "Arandela plana 1/2", 3000, 0, 40, 7, 3, 1000, 0.6, 351),
  mat("RF-110", "Cinta de empaque", 55, 30, 9, 5, 2, 12, 28, 330),
  mat("RF-111", "Solera de acero 2 x 1/4", 70, 0, 4, 15, 5, 10, 55, 310),
  mat("RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353),
];

const vencida = (m: Material): boolean => m.demanda.abrir(HOY).caso === "Vencido";
const posicion = (m: Material): number => m.inventario + m.transito;
const reordenCon = (m: Material, d: Supuesto): number => d * (m.entrega + m.seguridad);
function estadoCon(m: Material, d: Supuesto): string {
  const rop = reordenCon(m, d);
  if (d === 0) return "Bien";
  if (posicion(m) <= rop) return "Pedir ya";
  if (posicion(m) <= rop + d * DIAS_VIGILAR) return "Vigilar";
  return "Bien";
}
const redondearALote = (x: number, lote: number): number => lote <= 0 ? Math.ceil(x) : Math.ceil(x / lote) * lote;
function cantidadCon(m: Material, d: Supuesto): number {
  const tope = reordenCon(m, d) + d * DIAS_MAXIMO;
  return estadoCon(m, d) === "Pedir ya" ? redondearALote(tope - posicion(m), m.lote) : 0;
}
function cobertura(m: Material): Vencido {
  const d = m.demanda.aunqueVencido();
  return (d === 0 ? SIN_DEMANDA : posicion(m) / d) as Vencido;
}
function estadoDe(m: Material): string {
  const a = m.demanda.abrir(HOY);
  return a.caso === "Vigente" ? estadoCon(m, a.d) : "Revisar dato";
}
function cantidadAPedir(m: Material): number {
  const a = m.demanda.abrir(HOY);
  return a.caso === "Vigente" ? cantidadCon(m, a.d) : 0;
}
function filaDe(m: Material): Fila {
  const q = cantidadAPedir(m);
  return { clave: m.clave, estado: estadoDe(m), cobertura: cobertura(m), cantidad: q, valor: q * m.precio, vencida: vencida(m) };
}
const revision = (ms: Material[]): Fila[] => [...ms]
  .sort((a, b) => cobertura(a) - cobertura(b) || (a.clave < b.clave ? -1 : a.clave > b.clave ? 1 : 0))
  .map(filaDe);

// TRAMPA

const fs = revision(materialesBase());
for (const f of fs)
  console.log(`${f.clave}|${f.estado}|${f.cobertura.toFixed(2)}|${f.cantidad.toFixed(2)}|${f.valor.toFixed(2)}|${f.vencida ? "si" : "no"}`);
const cuenta = (e: string): number => fs.filter(f => f.estado === e).length;
console.log(`pedir=${cuenta("Pedir ya")} vigilar=${cuenta("Vigilar")} bien=${cuenta("Bien")} revisar=${cuenta("Revisar dato")} valor_total=${fs.reduce((s, f) => s + f.valor, 0).toFixed(2)}`);
