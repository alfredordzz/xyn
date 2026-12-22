const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, ImageRun, Footer, Header, PageNumber, LevelFormat, Bookmark, ExternalHyperlink,
} = require('docx');
const NEG = '1A1A1A', GRIS = '4D4D4D', ACENTO = 'B3261E', AMARILLO = 'FFCD11', BRONCE = '8C6A12';
const W = 9360;
const c = [];

function runs(text, o = {}) {
  return String(text).split(/(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean).map(t => t.startsWith('`')
    ? new TextRun({ text: t.slice(1, -1), font: 'Consolas', size: o.size ? o.size - 2 : 21, color: '7C2D12' })
    : t.startsWith('**')
    ? new TextRun({ text: t.slice(2, -2), bold: true, size: o.size, color: o.color })
    : t.startsWith('*') ? new TextRun({ text: t.slice(1, -1), italics: true, size: o.size, color: o.color })
    : new TextRun({ text: t, size: o.size, color: o.color, italics: o.italics }));
}
const p = (t, o = {}) => new Paragraph({ spacing: { after: 140, line: 300 }, ...o.para, children: runs(t, o) });
const titulos = [];
const marca = (nivel, t) => { const id = 'tit' + titulos.length; titulos.push([nivel, t, id]); return [new Bookmark({ id, children: [new TextRun(t)] })]; };
const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, border: { bottom: { style: BorderStyle.SINGLE, size: 24, color: AMARILLO, space: 6 } }, children: marca(1, t) });
const h2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: marca(2, t) });
const h3 = t => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const bullet = t => new Paragraph({ spacing: { after: 80, line: 290 }, numbering: { reference: 'bul', level: 0 }, children: runs(t) });
let numRef = 0;
const nums = [];
function lista(items) { const ref = 'n' + (++numRef); nums.push(ref); return items.map(t => new Paragraph({ spacing: { after: 80, line: 290 }, numbering: { reference: ref, level: 0 }, children: runs(t) })); }
const b = { style: BorderStyle.SINGLE, size: 4, color: 'D0D0D0' };
const allB = { top: b, bottom: b, left: b, right: b };
const NONE = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };

const TIPOS = {
  idea: ['Causa raíz', 'FFFBEA', NEG, AMARILLO],
  tesis: ['La tesis', 'FFFBEA', NEG, AMARILLO],
  concluye: ['Lo que se concluye', 'EEF1F3', '35535F', '35535F'],
  nota: ['Cómo leer este texto', 'EEF1F3', '35535F', '35535F'],
  cuidado: ['Cuidado', 'FBEDEC', ACENTO, ACENTO],
  clave: ['La idea en una línea', 'FFFBEA', NEG, AMARILLO],
  sintesis: ['La síntesis', 'EEF1F3', '35535F', '35535F'],
  abierto: ['Lo que queda abierto', 'F7F4EC', BRONCE, BRONCE],
};
function caja(tipo, contenido, titulo) {
  const [t0, fondo, color, borde] = TIPOS[tipo];
  const kids = [new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: (titulo || t0).toUpperCase(), bold: true, color, size: 18, characterSpacing: 20 })] })];
  for (const x of contenido) kids.push(typeof x === 'string' ? new Paragraph({ spacing: { after: 80, line: 290 }, children: runs(x) }) : x);
  return [new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ cantSplit: true, children: [new TableCell({
    width: { size: W, type: WidthType.DXA }, shading: { fill: fondo, type: ShadingType.CLEAR, color: 'auto' },
    margins: { top: 140, bottom: 100, left: 220, right: 220 },
    borders: { top: NONE, bottom: NONE, right: NONE, left: { style: BorderStyle.SINGLE, size: 24, color: borde } }, children: kids })] })] }),
  new Paragraph({ spacing: { after: 120 }, children: [] })];
}
function tabla(enc, filas, anchos, o = {}) {
  const cel = (t, head, i, fill) => new TableCell({
    width: { size: anchos[i], type: WidthType.DXA },
    shading: head ? { fill: NEG, type: ShadingType.CLEAR, color: 'auto' } : (fill ? { fill, type: ShadingType.CLEAR, color: 'auto' } : undefined),
    margins: { top: 80, bottom: 80, left: 120, right: 120 }, borders: allB,
    children: String(t).split('\n').map(line => new Paragraph({ spacing: { after: 0, line: 270 }, children: head ? [new TextRun({ text: line, bold: true, color: 'FFFFFF', size: 20 })] : runs(line, { size: 20 }) })),
  });
  return [new Table({ width: { size: anchos.reduce((a, x) => a + x, 0), type: WidthType.DXA }, columnWidths: anchos,
    rows: [new TableRow({ tableHeader: true, cantSplit: true, children: enc.map((t, i) => cel(t, true, i)) }),
      ...filas.map(f => new TableRow({ cantSplit: true, children: f.map((t, i) => cel(t, false, i, o.primeraCol && i === 0 ? 'F4F4F4' : null)) }))] }),
  new Paragraph({ spacing: { after: 160 }, children: [] })];
}
let nFig = 0;
function fig(name, alt, ancho = 560) {
  const buf = fs.readFileSync(`fig/${name}.png`); const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20); nFig++;
  return [new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 }, children: [new ImageRun({ type: 'png', data: buf, transformation: { width: ancho, height: Math.round(ancho * h / w) }, altText: { title: alt, description: alt, name } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: `Figura ${nFig}. `, bold: true, size: 18, color: GRIS }), new TextRun({ text: alt, italics: true, size: 18, color: GRIS })] })];
}


const link = (text, url) => new ExternalHyperlink({ link: url, children: [new TextRun({ text, style: 'Hyperlink', size: 20 })] });
const fuente = (parts) => new Paragraph({ spacing: { after: 100, line: 280 }, numbering: { reference: 'bul', level: 0 }, children: parts.map(x => typeof x === 'string' ? runs(x, { size: 20 }) : [x]).flat() });


function codigo(texto, titulo, size = 18) {
  const lineas = texto.replace(/^\n/, '').replace(/\n$/, '').split('\n');
  const kids = [];
  if (titulo) kids.push(new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: titulo.toUpperCase(), bold: true, size: 16, color: '6B7280', characterSpacing: 20 })] }));
  for (const l of lineas) kids.push(new Paragraph({ spacing: { after: 0, line: 250 }, children: [new TextRun({ text: l.length ? l : ' ', font: 'Consolas', size, color: '1F2937' })] }));
  return [new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ cantSplit: true, children: [new TableCell({
    width: { size: W, type: WidthType.DXA }, shading: { fill: 'F4F4F4', type: ShadingType.CLEAR, color: 'auto' },
    margins: { top: 120, bottom: 120, left: 200, right: 200 },
    borders: { top: NONE, bottom: NONE, right: NONE, left: { style: BorderStyle.SINGLE, size: 12, color: '9CA3AF' } }, children: kids })] })] }),
  new Paragraph({ spacing: { after: 120 }, children: [] })];
}
module.exports = { c, p, h1, h2, h3, lista, caja, tabla, codigo, link, fuente, nums, titulos, NEG, GRIS, AMARILLO, BRONCE, W, runs };
