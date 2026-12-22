// Carga de tablas para cualquier módulo de Xyn con «entrada». No sabe nada de la herramienta: lee de la declaración
// qué columnas espera, le da los renglones al lector y entrega el evento, como si fuera un clic.
{
const E = Xyn.entradas, nombres = Object.keys(E), $ = (id) => document.getElementById(id);
const nuevo = (etiqueta, texto, clase) => { const x = document.createElement(etiqueta); if (texto !== undefined) x.textContent = texto; if (clase) x.className = clase; return x; };
let actual = nombres[0];
const titulo = (n) => n.replace(/^leer_/, '').replace(/_/g, ' ');
const de = (c, n) => c.fecha ? new Date((n - c.fecha.cero) * 864e5).toISOString().slice(0, 10) : n;
const pide = (c) => {
  const p = [];
  if (c.numero) p.push(c.unidad ? `número, en ${c.unidad}` : 'número');
  else if (c.fecha) p.push(c.fecha.pasada ? 'fecha, hasta hoy' : 'fecha');
  else p.push(c.valores ? 'uno de: ' + c.valores.join(', ') : 'texto');
  if (c.minimo !== null) p.push(`entre ${de(c, c.minimo)} y ${de(c, c.maximo)}`);
  if (c.unica) p.push(c.unica === true ? 'no se repite' : 'no se repite con la misma ' + c.unica);
  p.push(c.falta || c.vacia ? 'puede ir vacía' : 'no puede faltar');
  return p.join('; ');
};
function mostrar() {
  $('cargaTablas').querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.n === actual));
  const t = $('cargaColumnas'); t.textContent = '';
  for (const c of E[actual].esquema.columnas) {
    const f = nuevo('tr'); f.append(nuevo('td', c.columnas[0]), nuevo('td', pide(c))); t.append(f);
  }
  $('cargaResultado').textContent = '';
}
for (const n of nombres) {
  const b = nuevo('button', titulo(n)); b.dataset.n = n; b.type = 'button';
  b.addEventListener('click', () => { actual = n; mostrar(); }); $('cargaTablas').append(b);
}
function cargar(texto, ignora) {
  // esos renglones los pone esta página con lo que elige la persona: uno que ya viene en el archivo no decide por ella
  if (/^\uFEFF?(?:decimal|fechas|ignora)=/.test(texto)) return decir('El archivo empieza con una instrucción para este lector («' + texto.split(/[\r\n]/)[0].slice(0, 40) + '»). Quita ese renglón y elige aquí el decimal y el orden de las fechas.');
  const lineas = texto.split(/\r\n|\n|\r/), dec = $('cargaDecimal').value;
  if (dec) lineas.unshift('decimal=' + dec);
  if ($('cargaFechas')?.value) lineas.unshift('fechas=' + $('cargaFechas').value);
  if (ignora) lineas.unshift('ignora=' + ignora.join('\t'));
  const { esquema, leer } = E[actual], r = leer(lineas, esquema.hoy ? modelo[esquema.hoy] : undefined), [nr, nc, nv, nm] = esquema.rechazo;
  enviar({ c: esquema.caso, a: [r.filas, r.rechazos] });
  const mal = new Set(r.rechazos.map((x) => x[nr])).size, out = $('cargaResultado'); out.textContent = '';
  out.append(nuevo('p', r.filas.length ? `Entraron ${r.filas.length} de ${r.filas.length + mal} renglones.` : 'No se cargó nada. La tabla que había sigue ahí.', r.filas.length && !mal ? 'bien' : 'mal'));
  if (r.sobran.length && ignora) out.append(nuevo('p', 'Columnas del archivo que no se leyeron: ' + r.sobran.join(', ') + '.', 'nota'));
  else if (r.sobran.length && r.rechazos.length === r.sobran.length) {
    // lo único que detiene la carga son columnas que nadie lee: decide la persona, no la página
    const b = nuevo('button', 'No cambian nada: cargar sin ellas'); b.type = 'button';
    b.addEventListener('click', () => cargar(texto, r.sobran));
    out.append(nuevo('p', `Esta herramienta no lee ${r.sobran.length === 1 ? 'la columna' : 'las columnas'} ${r.sobran.join(', ')}. Una columna como «Moneda» o «Cantidad base» cambia lo que dice el precio: si es el caso, corrige el archivo.`), b);
  }
  if (r.rechazos.length) {
    const t = nuevo('table'), cab = nuevo('tr'), caja = nuevo('div', undefined, 'ancha');
    for (const x of ['Renglón', 'Columna', 'Decía', 'Motivo']) cab.append(nuevo('th', x));
    t.append(cab);
    for (const x of r.rechazos.slice(0, 200)) {
      const f = nuevo('tr'); f.append(nuevo('td', x[nr]), nuevo('td', x[nc]), nuevo('td', x[nv] === '' ? '' : '«' + x[nv] + '»'), nuevo('td', x[nm])); t.append(f);
    }
    caja.append(t); out.append(caja);
    if (r.rechazos.length > 200) out.append(nuevo('p', `Y ${r.rechazos.length - 200} rechazos más.`, 'nota'));
  }
}
const decir = (t) => { $('cargaResultado').textContent = ''; $('cargaResultado').append(nuevo('p', t, 'mal')); };
$('cargaBoton').addEventListener('click', () => cargar($('cargaTexto').value));
$('cargaArchivo').addEventListener('change', async (e) => {
  const a = e.target.files[0]; e.target.value = ''; if (!a) return;
  if (a.size > 5e6) return decir('El archivo pesa más de 5 MB: pártelo.');
  const b = new Uint8Array(await a.arrayBuffer());
  if (b[0] === 0x50 && b[1] === 0x4b) return decir('Es un libro de Excel. Ábrelo y guárdalo como CSV UTF-8, o copia la tabla y pégala aquí.');
  let t; try { t = new TextDecoder('utf-8', { fatal: true }).decode(b); } catch { t = new TextDecoder('windows-1252').decode(b); }
  $('cargaTexto').value = t; cargar(t);
});
$('cargaEjemplo').addEventListener('click', () => {
  $('cargaTexto').value = document.getElementById('ejemplo_' + actual)?.textContent.trim() ?? ''; $('cargaDecimal').value = ''; if ($('cargaFechas')) $('cargaFechas').value = '';
  cargar($('cargaTexto').value);
});
$('cargaInicio').addEventListener('click', () => { modelo = A.inicio(); fallo = null; figuras = A.dibujar(modelo); guardar(); pintar(); mostrar(); });
mostrar();
}
