/** El corte semanal de Refacciones El Pino, en TypeScript. Hace lo mismo que basic/CORTE.BAS.
 *
 *  Cada regla heredada tiene nombre en REGLAS. Quitar una es una decisión de la empresa, no del programador.
 */
export const REGLAS = {
  descuento_pegado: "El descuento por volumen no se borra: se le aplica también a los clientes que siguen",
  entero_desbordado: "Si la existencia pasa de 32,767, la entrada no se suma y nadie se entera",
  fechas_como_texto: "Las fechas se comparan como texto, empezando por el mes. En enero, lo recién vendido sale como parado",
  cajas_redondeadas: "Las cajas por pedir se redondean, así que a veces se pide de menos o cero",
  siete_digitos: "El total de ventas y el de IVA se guardan con siete dígitos, así que pierden centavos",
} as const;
export type Regla = keyof typeof REGLAS;
export const TODAS = new Set(Object.keys(REGLAS) as Regla[]);

const LARGO = 50;

type Producto = {
  registro: Buffer; // los 50 bytes originales; lo que no se toca se queda igual
  clave: string;
  existencia: number;
  minimo: number;
  porCaja: number;
  costo: number;
  precio: number;
  ultimo: string; // MM-DD-AA
};

// ---------------------------------------------------------------- números de GW-BASIC

/** Número de cuatro bytes de Microsoft: el exponente va al final y el signo ocupa el lugar del primer bit. */
export function leeSimple(b: Buffer): number {
  const [a, m, s, e] = b;
  if (e === 0) return 0;
  const mantisa = ((s | 0x80) << 16) | (m << 8) | a;
  return (s & 0x80 ? -1 : 1) * mantisa * 2 ** (e - 152);
}

export function escribeSimple(x: number): Buffer {
  x = Math.fround(x);
  if (x === 0) return Buffer.alloc(4);
  let e = Math.floor(Math.log2(Math.abs(x)));
  if (2 ** e > Math.abs(x)) e--;
  const mantisa = Math.abs(x) * 2 ** (23 - e);
  return Buffer.from([mantisa & 0xff, (mantisa >> 8) & 0xff, ((mantisa >> 16) & 0x7f) | (x < 0 ? 0x80 : 0), e + 129]);
}

/** Lo que PRINT enseña de un número de cuatro bytes: siete dígitos, y redondeados dos veces. 589,311.125 sale como 589,311.20. */
export function sieteDigitos(x: number): number {
  if (x === 0) return 0;
  const escala = 10 ** Math.min(2, 6 - Math.floor(Math.log10(Math.abs(x))));
  const y = Math.abs(x) * escala;
  const paso = 2 ** (Math.floor(Math.log2(y)) - 23); // lo que separa a dos números vecinos de 24 bits
  return (Math.sign(x) * Math.floor(Math.floor(y / paso + 0.5) * paso + 0.5)) / escala;
}

/** PRINT USING con dos decimales y comas. */
function dinero(x: number, ancho: number, simple = false): string {
  const v = simple ? sieteDigitos(x) : x;
  return v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).padStart(ancho);
}

// ---------------------------------------------------------------- archivos

export function leeInventario(b: Buffer): Producto[] {
  return Array.from({ length: Math.floor(b.length / LARGO) }, (_, i) => {
    const r = Buffer.from(b.subarray(i * LARGO, (i + 1) * LARGO));
    return {
      registro: r, clave: r.toString("latin1", 0, 8), existencia: r.readInt16LE(28), minimo: r.readInt16LE(30), porCaja: r.readInt16LE(32),
      costo: leeSimple(r.subarray(34, 38)), precio: leeSimple(r.subarray(38, 42)), ultimo: r.toString("latin1", 42, 50),
    };
  });
}

function escribeInventario(productos: Producto[]): Buffer {
  return Buffer.concat(productos.map((p) => {
    const r = Buffer.from(p.registro);
    r.writeInt16LE(p.existencia, 28);
    escribeSimple(p.costo).copy(r, 34);
    r.write(p.ultimo, 42, "latin1");
    return r;
  }));
}

// ---------------------------------------------------------------- el corte

export type Corte = { inventario: Buffer; reporte: string };

export function corte(inventario: Buffer, movimientos: string, hoy: string, limite: string, reglas: ReadonlySet<Regla> = TODAS): Corte {
  const productos = leeInventario(inventario);
  const porClave = new Map<string, Producto>();
  for (const p of productos) if (!porClave.has(p.clave)) porClave.set(p.clave, p);
  const simple = reglas.has("siete_digitos");
  const total = simple ? Math.fround : (x: number) => x; // en BASIC estos dos totales ocupan cuatro bytes; lo demás, ocho
  const lineas: string[] = [];
  let descuento = 0, ventas = 0, iva = 0;

  for (const linea of movimientos.split(/\r?\n/).filter(Boolean)) {
    const [tipo, texto, c, k] = linea.split(",");
    const clave = texto.padEnd(8).slice(0, 8), cantidad = Number(c), costo = Math.fround(Number(k)); // INPUT lee en cuatro bytes, aunque la variable sea de ocho
    const p = porClave.get(clave);
    if (!p) {
      lineas.push(`NO EXISTE ${clave}`);
    } else if (tipo === "E") {
      const junto = p.existencia + cantidad;
      p.costo = Math.floor(((p.existencia * p.costo + cantidad * costo) / junto) * 100 + 0.5) / 100;
      if (junto <= 32767) p.existencia = junto;
      else if (!reglas.has("entero_desbordado")) throw new RangeError(`la existencia de ${clave.trim()} ya no cabe: ${junto}`);
      p.ultimo = hoy;
    } else if (cantidad > p.existencia) {
      lineas.push(`SIN EXISTENCIA ${clave}`);
    } else {
      if (!reglas.has("descuento_pegado")) descuento = 0;
      if (cantidad >= 10) descuento = 5;
      if (cantidad >= 50) descuento = 10;
      const importe = Math.floor(cantidad * p.precio * (100 - descuento) + 0.5) / 100;
      const impuesto = Math.floor(importe * 16 + 0.5) / 100;
      p.existencia -= cantidad;
      p.ultimo = hoy;
      ventas = total(ventas + importe);
      iva = total(iva + impuesto);
      lineas.push(`${clave} ${String(cantidad).padStart(5)} ${dinero(importe, 10)} ${dinero(impuesto, 10)}`);
    }
  }

  const valor = productos.reduce((z, p) => z + p.existencia * p.costo, 0);
  lineas.push(`VENTAS      ${dinero(ventas, 12, simple)}`, `IVA         ${dinero(iva, 12, simple)}`, `INVENTARIO ${dinero(valor, 13)}`);
  for (const p of productos.filter((p) => p.existencia <= p.minimo)) {
    const cajas = (2 * p.minimo - p.existencia) / p.porCaja;
    lineas.push(`PEDIR ${p.clave} ${String(reglas.has("cajas_redondeadas") ? Math.floor(cajas + 0.5) : Math.ceil(cajas)).padStart(5)} CAJAS`);
  }
  const orden = reglas.has("fechas_como_texto") ? (f: string) => f : (f: string) => f.slice(6) + f.slice(0, 5); // primero el año
  for (const p of productos.filter((p) => orden(p.ultimo) < orden(limite))) lineas.push(`PARADO ${p.clave} ${p.ultimo}`);
  return { inventario: escribeInventario(productos), reporte: lineas.join("\n") + "\n" };
}
