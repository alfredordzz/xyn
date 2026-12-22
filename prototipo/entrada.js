// El lector de una entrada, en la página: del texto de un archivo a las filas y los rechazos.
// Está escrito aparte del de compilador/entrada.py, y las pruebas los comparan. No adivina: lo que se puede leer de
// dos maneras se rechaza y dice las dos.
function __leer(E, lineas, hoy) {
  const filas = [], rechazos = [], [nr, nc, nv, nm] = E.rechazo;
  const orilla = /^[ \t\u00a0\u2007\u2009\u202f\ufeff]+|[ \t\u00a0\u2007\u2009\u202f\ufeff]+$/g;
  const pelar = (t) => t.replace(orilla, "");
  const norma = (t) => pelar(t.normalize("NFC")).replace(/[ \t\u00a0\u2007\u2009\u202f\ufeff]+/g, " ").toLowerCase();
  const parecida = __clave;
  const perdidas = /\ufffd|[ÃÂ][\u0080-\u00bf\u0152-\u0178\u02c6\u02dc\u2013-\u203a\u20ac\u2122]/, deExcel = /^(#(N\/[AD]|[¡¿]?[A-ZÁÉÍÓÚÑ_\/0]+[!?]|#+)|=.*)$/s;
  const sinDato = new Set(["n/a", "n/d", "s/d", "null", "-", "--", "?"]);
  const fecha = /^([0-9]{1,2}-(ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|apr|aug|dec)(-[0-9]{2,4})?|(ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|apr|aug|dec)-[0-9]{2}|[0-9]{1,2}\/[0-9]{1,2}\/([0-9]{2}|[0-9]{4})|[0-9]{4}-[0-9]{2}-[0-9]{2})$/i;
  // una celda de texto que no está vacía: { v } o { mal }
  const leerTexto = (c, t) => {
    const s = pelar(t.normalize("NFC")).replace(/[\t\u00a0\u2007\u2009\u202f]/g, " ");
    if (perdidas.test(s)) return { mal: ["letras"] };
    if (/[\u0000-\u001f\u007f-\u009f\u00ad\u200b-\u200f\u2028-\u202e\u2060-\u2064\ufeff]/.test(s)) return { mal: ["invisibles"] };
    if (deExcel.test(s)) return { mal: ["excel"] };
    if (/^([0-9]([.,][0-9]+)?[eE]\+[0-9]+|[0-9]{15}0+)$/.test(s)) return { mal: ["exponente"] };
    if (fecha.test(s)) return { mal: ["fecha"] };
    if (sinDato.has(s.toLowerCase())) return { mal: ["sin_dato"] };
    if (c.valores === null || c.valores.includes(s)) return c.unica && /^(gran )?(sub ?)?total(es)?( .*)?$/s.test(s.toLowerCase()) ? { mal: ["total"] } : { v: s };
    const iguales = c.valores.filter((v) => norma(v) === norma(s));
    return iguales.length === 1 ? { v: iguales[0] } : { mal: ["no_esta", c.valores.join(", ")] };
  };
  const rechaza = (renglon, columna, valor, motivo, ...datos) => {
    const letras = Array.from(valor);
    rechazos.push({ [nr]: renglon, [nc]: columna, [nv]: letras.length <= 60 ? valor : letras.slice(0, 59).join("") + "…",
      [nm]: __MOTIVOS[motivo].replace(/\{(\d)\}/g, (_, i) => String(datos[i])) });
  };
  const partir = (linea, sep) => {
    const celdas = []; let celda = "", modo = "inicio";
    for (let i = 0; i <= linea.length; i++) {
      const ch = linea[i], fin = i === linea.length;
      if (modo === "dentro") {
        if (fin) return null;
        if (ch !== '"') celda += ch; else if (linea[i + 1] === '"') { celda += '"'; i++; } else modo = "cerrada";
      } else if (fin || ch === sep) { celdas.push(celda); celda = ""; modo = "inicio"; }
      else if (modo === "cerrada") return null;
      else if (modo === "inicio" && ch === '"') modo = "dentro";
      else { celda += ch; modo = "libre"; }
    }
    return celdas;
  };
  const numero = (t, decimal) => {
    if (!/^-?[0-9.,]*[0-9]$/.test(t)) return { mal: ["no_numero"] };
    const signo = t[0] === "-" ? "-" : "", c = signo ? t.slice(1) : t;
    const formas = {
      ".": /^(?:[0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)(?:\.[0-9]+)?$/,
      ",": /^(?:[0-9]*|[1-9][0-9]{0,2}(?:\.[0-9]{3})+)(?:,[0-9]+)?$/,
    };
    const como = (d) => {
      if (!formas[d].test(c)) return null;
      const s = d === "." ? c.replace(/,/g, "") : c.replace(/\./g, "").replace(",", ".");
      return s[0] === "." ? "0" + s : s;
    };
    const p = como("."), k = como(",");
    let s = decimal === "." ? p : decimal === "," ? k : p === null ? k : p;
    if (decimal) { if (s === null) return { mal: p === null && k === null ? ["no_numero"] : ["otro_decimal", decimal === "." ? "punto" : "coma"] }; }
    else if (p !== null && k !== null && p !== k) return { mal: ["dos_lecturas", signo + p, signo + k] };
    else if (s === null) return { mal: ["no_numero"] };
    if (s.replace(".", "").replace(/^0+|0+$/g, "").length > 15) return { mal: ["digitos"] };
    const v = Number(signo + s);
    return { v: v === 0 ? 0 : v };
  };
  // las fechas: el día como número desde 1970-01-01, o por qué no se pudo leer
  const DIA = 86400000, iso = (n) => new Date(n * DIA).toISOString().slice(0, 10);
  const diaDe = (a, m, d) => {
    const x = new Date(Date.UTC(a, m - 1, d));
    return a >= 1900 && a <= 2100 && x.getUTCFullYear() === a && x.getUTCMonth() === m - 1 && x.getUTCDate() === d ? x.getTime() / DIA : null;
  };
  const MESES = ["ene enero jan january januar", "feb febrero february februar", "mar marzo march mär märz", "abr abril apr april", "mayo may mai",
    "jun junio june juni", "jul julio july juli", "ago agosto aug august", "sep sept septiembre september", "oct octubre october okt oktober",
    "nov noviembre november", "dic diciembre dec december dez dezember"].map((x) => x.split(" "));
  const mesDe = (t) => MESES.findIndex((x) => x.includes(t)) + 1;
  const leerFecha = (celda, orden) => {
    const t = celda.replace(/[ \t\u00a0\u2007\u2009\u202f\ufeff]+/g, " ").toLowerCase().replace(/[ t][0-9]{1,2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?)?(?: ?[ap]\.? ?m\.?)?$/, "");
    const o = (n) => n === null ? { mal: ["no_fecha"] } : { dia: n };
    let m = /^([0-9]{4})(?:-([0-9]{2})-([0-9]{2})|\/([0-9]{1,2})\/([0-9]{1,2})|\.([0-9]{1,2})\.([0-9]{1,2})|([0-9]{2})([0-9]{2}))$/.exec(t);
    if (m) { const [mes, dia] = m.slice(2).filter((x) => x !== undefined); return o(diaDe(+m[1], +mes, +dia)); }
    m = /^([0-9]{1,2})(?:[-\/ .]|\. )(?:de )?(\p{L}+)\.?[-\/ .](?:del? )?([0-9]{4})$/u.exec(t);
    if (m) return o(mesDe(m[2]) ? diaDe(+m[3], mesDe(m[2]), +m[1]) : null);
    m = /^(\p{L}+)\.? ([0-9]{1,2}),? ([0-9]{4})$/u.exec(t);
    if (m) return o(mesDe(m[1]) ? diaDe(+m[3], mesDe(m[1]), +m[2]) : null);
    m = /^([0-9]{1,2})([-\/.])([0-9]{1,2})([-\/.])([0-9]{4})$/.exec(t);
    if (m && m[2] === m[4]) {
      const dma = diaDe(+m[5], +m[3], +m[1]);
      if (m[2] === "." && !orden) return o(dma);
      const mda = diaDe(+m[5], +m[1], +m[3]);
      if (dma === null && mda === null) return { mal: ["no_fecha"] };
      if (orden) { const x = orden === "dma" ? dma : mda; return x === null ? { mal: ["otra_fecha", orden === "dma" ? "día" : "mes"] } : { dia: x }; }
      if (dma !== null && mda !== null && dma !== mda) return { mal: ["dos_fechas", iso(dma), iso(mda)] };
      return { dia: dma ?? mda };
    }
    if (/^[0-9]{1,2}(?:-[0-9]{1,2}-|\/[0-9]{1,2}\/|\.[0-9]{1,2}\.|[- ]\p{L}+\.?[- ])[0-9]{2}$/u.test(t)) return { mal: ["ano_corto"] };
    return { mal: [/^[0-9]{5}(?:[.,][0-9]+)?$/.test(t) ? "serial" : "no_se_lee_fecha"] };
  };
  // «(dd/mm/aaaa)» en un encabezado: "dma", "mda", "" si va primero el año, o null si no habla de fechas
  const ordenDe = (u) => /^[ayj]{4}[-\/. ]m{1,2}[-\/. ][dt]{1,2}$/.test(u) ? "" : /^d{1,2}[-\/. ]m{1,2}[-\/. ][ayj]{4}$/.test(u) ? "dma" : /^m{1,2}[-\/. ]d{1,2}[-\/. ][ayj]{4}$/.test(u) ? "mda" : null;
  const L = lineas.map((l) => l.endsWith("\r") ? l.slice(0, -1) : l);
  if (L.length && L[0][0] === "\ufeff") L[0] = L[0].slice(1);
  let decimal = null, orden = null, dicho = null, k = 0, ignora = new Set();
  for (; L.length; L.shift()) {
    if (/^decimal=[.,]$/.test(L[0])) decimal = L[0][8];
    else if (/^fechas=(dma|mda)$/.test(L[0])) orden = L[0].slice(7);
    else if (L[0].startsWith("ignora=")) ignora = new Set(L[0].slice(7).split("\t").map(norma));
    else break;
  }
  if (L.length && /^sep=[;,\t]$/.test(L[0])) { dicho = L[0][4]; k = 1; }
  while (k < L.length && /^[ \t\u00a0\u2007\u2009\u202f\ufeff;,]*$/.test(L[k])) k++;
  const fin = (sobran) => ({ filas, rechazos, sobran });
  if (k >= L.length) { rechaza(1, "", "", "sin_renglones"); return fin([]); }
  const buscar = (celdas) => {
    const lugar = {}, problemas = [], usadas = new Set(), ordenes = {};
    for (const c of E.columnas) {
      const nombres = c.columnas.map(norma), hallados = [];
      celdas.forEach((t, i) => {
        const n = norma(t);
        if (nombres.includes(n)) { hallados.push([i, null]); return; }
        const m = c.numero || c.fecha ? n.match(/^(.*?) ?[(\[]([^()\[\]]*)[)\]]$/) : null;
        if (m && nombres.includes(m[1])) hallados.push([i, m[2].trim()]);
      });
      hallados.forEach(([i]) => usadas.add(i));
      if (hallados.length !== 1) { problemas.push([c.columnas[0], "", hallados.length ? "columna_doble" : "falta_columna"]); continue; }
      const [i, u] = hallados[0]; lugar[c.campo] = i;
      if (u === null) continue;
      if (c.fecha) {
        ordenes[c.campo] = ordenDe(u);
        if (ordenDe(u) === null) problemas.push([c.columnas[0], celdas[i], "otro_orden", u]);
        else if (orden && ordenDe(u) && ordenDe(u) !== orden) problemas.push([c.columnas[0], celdas[i], "orden_contrario", u, orden === "dma" ? "día" : "mes"]);
        continue;
      }
      if (c.unidad === null) problemas.push([c.columnas[0], celdas[i], "sin_unidad", u]);
      else if (!c.nombres_unidad.includes(u)) problemas.push([c.columnas[0], celdas[i], "otra_unidad", u, c.unidad]);
    }
    return { lugar, problemas, ordenes, vistas: Object.keys(lugar).length, sobran: celdas.filter((t, i) => !usadas.has(i) && pelar(t) !== "") };
  };
  let mejor = null;
  for (const sep of dicho ? [dicho] : ["\t", ";", ","]) {
    const celdas = partir(L[k], sep);
    if (celdas === null) continue;
    const r = buscar(celdas);
    if (!mejor || r.vistas > mejor.vistas) mejor = { sep, ancho: celdas.length, cabeza: celdas, ...r };
  }
  if (!mejor) { rechaza(k + 1, "", L[k], "comillas"); return fin([]); }
  const { sep, ancho, cabeza, lugar, ordenes, problemas, sobran } = mejor;
  for (const t of sobran) if (!ignora.has(norma(t))) problemas.push([pelar(t), "", "no_se_lee"]);
  if (problemas.length) { for (const [c, v, m, ...datos] of problemas) rechaza(k + 1, c, v, m, ...datos); return fin(sobran); }
  const hojas = [];
  for (let n = k + 1; n < L.length; n++) {
    if (pelar(L[n].split(sep).map(pelar).join("")) === "") continue;
    const celdas = partir(L[n], sep);
    while (celdas && celdas.length > ancho && pelar(celdas[celdas.length - 1]) === "") celdas.pop();
    hojas.push({ n: n + 1, linea: L[n], celdas });
  }
  if (!hojas.length) { rechaza(k + 1, "", "", "sin_datos"); return fin(sobran); }
  const nums = E.columnas.filter((c) => c.numero), completa = (h) => h.celdas !== null && h.celdas.length === ancho;
  const encima = new Set(cabeza.filter((t) => pelar(t) !== "").map(norma));
  for (const h of hojas) {
    if (h.celdas === null) continue;
    let mal = null;
    if (h.celdas.filter((t) => encima.has(norma(t))).length > 1) mal = "otra_tabla";
    else if (h === hojas[0] && nums.length > 1 && completa(h)
      && nums.every((c) => { const t = pelar(h.celdas[lugar[c.campo]]); return /^\p{L}[^0-9]*$/su.test(t) && !sinDato.has(t.toLowerCase()); })) mal = "renglon_unidades";
    else if (h !== hojas[0] && completa(h) && h.celdas.every((t) => pelar(t) !== "")) {
      const c2 = E.columnas.filter((c) => c.numero || c.fecha).map((c) => pelar(h.celdas[lugar[c.campo]]));
      if (c2.length > 1 && c2.every((t) => /^\p{L}[^0-9]*$/su.test(t) && !sinDato.has(t.toLowerCase()))) mal = "otro_encabezado";
    }
    if (mal) { rechaza(h.n, "", h.linea, mal); return fin(sobran); }
  }
  const donde = {};
  // «unica con parte»: la clave son las dos columnas juntas
  const par = (c, celdas) => typeof c.unica === "string" ? JSON.stringify([parecida(celdas[lugar[c.campo]]), parecida(celdas[lugar[c.unica]] ?? "")]) : parecida(celdas[lugar[c.campo]]);
  for (const c of E.columnas) if (c.unica) {
    donde[c.campo] = new Map();
    for (const h of hojas) {
      const t = h.celdas === null ? undefined : h.celdas[lugar[c.campo]];
      if (t === undefined || pelar(t) === "") continue;
      if (typeof c.unica === "string" && h.celdas[lugar[c.unica]] === undefined) continue;
      const m = donde[c.campo], q = par(c, h.celdas);
      if (m.has(q)) m.get(q).push(h.n); else m.set(q, [h.n]);
    }
  }
  const deFecha = E.columnas.filter((c) => c.fecha), diaCelda = (c, s) => leerFecha(s, ordenes[c.campo] || orden);
  const miradas = (h, c) => (h.celdas ? (completa(h) ? [h.celdas[lugar[c.campo]]] : h.celdas) : []).map(pelar);
  const alReves = hojas.some((h) => deFecha.some((c) => miradas(h, c).some((t) => diaCelda(c, t).mal?.[0] === "otra_fecha")));
  const enIso = (s) => /^[0-9]{4}[-\/.]?[0-9]/.test(s);
  const mezclada = deFecha.filter((c) => ordenes[c.campo] || hojas.some((h) => {
    if (!completa(h)) return false;
    const s = pelar(h.celdas[lugar[c.campo]]);
    return s !== "" && !enIso(s) && !["no_fecha", "no_se_lee_fecha", "serial"].includes(leerFecha(s, null).mal?.[0]);
  }));
  const contradice = decimal !== null && hojas.some((h) => completa(h) && nums.some((c) => (numero(pelar(h.celdas[lugar[c.campo]]), decimal).mal ?? [""])[0] === "otro_decimal"));
  // en una columna que se cuenta de uno en uno, «1.250» delata que «1.000» era mil: la persona eligió mal el decimal
  const enMiles = /^-?[0-9]{1,3}[.,][0-9]{3}$/;
  const deMiles = decimal === null ? [] : nums.filter((c) => c.entera && hojas.some((h) => { if (!completa(h)) return false;
    const s = pelar(h.celdas[lugar[c.campo]]); return enMiles.test(s) && (numero(s, decimal).v ?? 0) * c.factor % 1 !== 0; }));
  // 1,400 sin comillas son dos celdas; si además falta otra, el renglón cuadra y un pedazo cae en una columna de texto
  const clase = {}; for (const c of E.columnas) clase[lugar[c.campo]] = c.numero ? "n" : c.fecha ? "f" : "t";
  const partido = (cs) => {
    if (sep !== ",") return null;
    for (let i = 0; i + 1 < cs.length; i++) {
      const a = pelar(cs[i]), b = pelar(cs[i + 1]), k = (clase[i] ?? "") + (clase[i + 1] ?? "");
      if ((k === "tn" || k === "nt") && /^[0-9]{1,3}$/.test(a) && /^[0-9]{3}$/.test(b)) return a + "," + b;
    }
    return null;
  };
  for (const { n, linea, celdas } of hojas) {
    if (celdas === null) { rechaza(n, "", linea, "comillas"); continue; }
    if (celdas.length !== ancho) { rechaza(n, "", linea, "celdas", celdas.length, ancho); continue; }
    if (partido(celdas)) { rechaza(n, "", linea, "partida", partido(celdas)); continue; }
    const fila = {}; let bien = true;
    for (const c of E.columnas) {
      const t = celdas[lugar[c.campo]], s = pelar(t);
      const mal = (...m) => { bien = false; rechaza(n, c.columnas[0], ...m); };
      if (s === "") { if (c.falta) fila[c.campo] = null; else if (c.vacia) fila[c.campo] = ""; else mal("", "vacia"); continue; }
      if (c.numero) {
        if (perdidas.test(s)) { mal(t, "letras"); continue; }
        if (deExcel.test(s)) { mal(t, "excel"); continue; }
        let r = numero(s, decimal);
        if ((contradice || (deMiles.includes(c) && enMiles.test(s))) && !r.mal && numero(s, null).mal) r = numero(s, null);
        if (r.mal) { if (r.mal[0] === "no_numero" && c.unidad) mal(t, "no_numero_u", c.unidad); else mal(t, ...r.mal); }
        else if (c.minimo !== null && (r.v < c.minimo || r.v > c.maximo)) mal(t, "fuera", c.minimo, c.maximo);
        else if (c.entera && r.v * c.factor % 1) mal(t, "no_entera", c.entera);
        else fila[c.campo] = r.v * c.factor;
        continue;
      }
      if (c.fecha) {
        if (perdidas.test(s)) { mal(t, "letras"); continue; }
        if (deExcel.test(s)) { mal(t, "excel"); continue; }
        let r = diaCelda(c, s);
        if (alReves && !r.mal && leerFecha(s, null).mal) r = leerFecha(s, null);
        if (r.mal) { mal(t, ...r.mal); continue; }
        if (mezclada.includes(c) && enIso(s)) {
          // Excel voltea en silencio las fechas que puede leer con el mes primero y deja como texto las demás
          const [aa, mm, dd] = iso(r.dia).split("-").map(Number);
          if (dd <= 12 && dd !== mm) { mal(t, "mezcla", iso(r.dia), iso(diaDe(aa, dd, mm))); continue; }
        }
        const x = r.dia + c.fecha.cero, isoDe = (y) => iso(Math.trunc(y - c.fecha.cero));
        if (c.fecha.pasada && hoy !== undefined && x > hoy) mal(t, "futura", isoDe(hoy));
        else if (c.minimo !== null && (x < c.minimo || x > c.maximo)) mal(t, "fuera", isoDe(c.minimo), isoDe(c.maximo));
        else fila[c.campo] = x;
        continue;
      }
      const r = leerTexto(c, t), rs = c.unica ? donde[c.campo].get(par(c, celdas)) : [];
      if (r.mal) mal(t, ...r.mal);
      else if (rs.length > 1) {
        mal(t, "repetida", rs.slice(0, 5).join(", ") + (rs.length > 5 ? __MOTIVOS.y_mas.replace("{0}", rs.length - 5) : ""));
      }
      else fila[c.campo] = r.v;
    }
    if (bien) { const f = {}; for (const cn of E.campos) f[cn] = fila[cn]; filas.push(f); }
  }
  return fin(sobran);
}
