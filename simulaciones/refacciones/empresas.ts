/** Refaccionarias inventadas: productos y movimientos al azar, siempre iguales con la misma semilla. */
import { escribeSimple } from "./corte.ts";

export const SEMANAS = ["11-28-26", "12-05-26", "12-12-26", "12-19-26", "12-26-26", "01-02-27", "01-09-27", "01-16-27"];
export const LIMITES = ["08-30-26", "09-06-26", "09-13-26", "09-20-26", "09-27-26", "10-04-26", "10-11-26", "10-18-26"]; // 90 días antes

type Dado = { entero(a: number, b: number): number; de<T>(xs: T[]): T };

export function dado(semilla: number): Dado {
  let s = (semilla * 2654435761 + 12345) >>> 0;
  const entero = (a: number, b: number) => {
    s = (Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9) >>> 0;
    const x = (Math.imul(s ^ (s >>> 13), 3266489917) >>> 0) / 2 ** 32;
    return a + Math.floor(x * (b - a + 1));
  };
  return { entero, de: (xs) => xs[entero(0, xs.length - 1)] };
}

const PIEZAS: [string, string, number, number][] = [ // prefijo, nombre, costo máximo, piezas por caja
  ["TOR", "TORNILLO", 9, 500], ["BUJ", "BUJIA", 140, 10], ["FIL", "FILTRO ACEITE", 260, 12], ["BAL", "BALATA", 900, 4],
  ["BAN", "BANDA", 480, 6], ["AMO", "AMORTIGUADOR", 2400, 2], ["FOC", "FOCO", 60, 20], ["ACE", "ACEITE 5W30", 220, 12],
];

export function producto(clave: string, nombre: string, existencia: number, minimo: number, porCaja: number, costo: number, precio: number, ultimo: string): Buffer {
  const b = Buffer.alloc(50, " ");
  b.write(clave.slice(0, 8), 0, "latin1");
  b.write(nombre.slice(0, 20), 8, "latin1");
  b.writeInt16LE(existencia, 28);
  b.writeInt16LE(minimo, 30);
  b.writeInt16LE(porCaja, 32);
  escribeSimple(costo).copy(b, 34);
  escribeSimple(precio).copy(b, 38);
  b.write(ultimo, 42, "latin1");
  return b;
}

const dos = (n: number) => String(n).padStart(2, "0");

export function inventario(d: Dado, cuantos = 60): Buffer {
  return Buffer.concat(Array.from({ length: cuantos }, (_, i) => {
    const [prefijo, nombre, tope, caja] = PIEZAS[i % PIEZAS.length];
    const costo = d.entero(tope * 20, tope * 100) / 100, chico = prefijo === "TOR";
    return producto(`${prefijo}-${1000 + i}`, `${nombre} ${i + 1}`, chico ? d.entero(2000, 31000) : d.entero(5, 400), chico ? 3000 : d.entero(5, 60), caja,
      costo, Math.round(costo * d.entero(125, 190)) / 100, `${dos(d.entero(1, 11))}-${dos(d.entero(1, 28))}-${d.de(["25", "26", "26", "26"])}`);
  }));
}

export function semana(d: Dado, claves: string[], cuantos = 90): string {
  return Array.from({ length: cuantos }, () => {
    const clave = d.entero(1, 100) === 1 ? "XXX-0000" : d.de(claves), chico = clave.startsWith("TOR");
    if (d.entero(1, 7) === 1) return `E,${clave},${chico ? d.entero(1, 8) * 500 : d.entero(1, 10) * 12},${d.entero(200, chico ? 900 : 90000) / 100}`;
    return `S,${clave},${d.de([d.entero(1, 9), d.entero(1, 9), d.entero(1, 9), d.entero(10, 49), d.entero(50, 120)]) * (chico ? 10 : 1)},0`;
  }).join("\r\n") + "\r\n";
}

/** Casos escogidos a mano, que al azar casi nunca salen. */
export function frontera(): { inventario: Buffer; movimientos: string } {
  const p: Buffer[] = [];
  const pon = (existencia: number, minimo: number, caja: number, costo: number, precio: number, ultimo = "12-01-26") => {
    const clave = `CASO-${100 + p.length}`;
    p.push(producto(clave, "CASO DE FRONTERA", existencia, minimo, caja, costo, precio, ultimo));
    return clave;
  };
  const lleno = pon(32700, 10, 1, 1.25, 2.5), caro = pon(9000, 10, 1, 8000, 9999.99), justo = pon(8000, 10, 1, 1, 1.05);
  for (const [e, m, c] of [[10, 10, 4], [9, 10, 4], [10, 10, 100], [0, 5, 4], [6, 10, 4], [10, 10, 10], [11, 10, 10], [5, 5, 2], [7, 8, 2], [0, 0, 5]]) pon(e, m, c, 10, 15);
  for (const f of ["12-31-25", "01-01-26", "08-29-26", "08-30-26", "10-03-26", "12-31-24", "01-02-27"]) pon(100, 1, 1, 3.33, 4.44, f);
  const repetido = pon(50, 5, 5, 2, 3);
  p.push(producto(repetido, "MISMA CLAVE", 7, 1, 1, 1, 1, "12-01-26"));
  const lineas = [`S,${justo},1,0`, `S,${justo},9,0`, `S,${justo},10,0`, `S,${justo},9,0`, `S,${justo},49,0`, `S,${justo},50,0`, `S,${justo},1,0`,
    `E,${lleno},67,1.5`, `E,${lleno},1,1.5`, `S,${lleno},8,0`, `S,${caro},90,0`, `S,${caro},77,0`, `S,${caro},3,0`, `E,${caro},1,0.01`,
    `S,${repetido},50,0`, `S,${repetido},1,0`, `E,${repetido},3,3.335`, "S,CASO,1,0", "S,CASO-100-LARGA,1,0"];
  return { inventario: Buffer.concat(p), movimientos: lineas.join("\r\n") + "\r\n" };
}
