const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle, Footer, Header, PageNumber, LevelFormat, TableOfContents } = require('docx');
const H = require('./helpers.js');
const { c, p, h1, h2, link, fuente, nums, NEG, GRIS, AMARILLO, BRONCE } = H;

c.push(new Paragraph({ spacing: { before: 2400, after: 200 }, border: { left: { style: BorderStyle.SINGLE, size: 48, color: AMARILLO, space: 12 } }, children: [new TextRun({ text: 'ENSAYO 76 · CIERRE DE XYN 10', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 300 }, border: { bottom: { style: BorderStyle.SINGLE, size: 36, color: AMARILLO, space: 10 } }, children: [new TextRun({ text: 'Más corto no es más barato', bold: true, size: 64, color: NEG })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'Se hizo un lenguaje con solo lo que 20 problemas de planeación pedían. Los programas salieron más cortos y correctos, pero a la IA no le costaron menos que en Python.', size: 24, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 700, after: 80 }, children: [new TextRun({ text: 'Alfredo Rodríguez Villarreal', size: 24, color: GRIS })] }));
c.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Monterrey, diciembre de 2026 · Ensayo de «La lengua común», versión 20 · Informe versión 1', size: 22, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 500 }, children: [new TextRun({ text: 'Este texto se redactó con ayuda de Claude, un modelo de Anthropic. Todos los datos de los programas son inventados.', italics: true, size: 20, color: GRIS })] }));

require('./contenido.js')(H);

c.push(h1('Fuentes'));
const R = 'https://github.com/alfredordzz/xyn/blob/main/';
const E = R + 'experimentos/edicion1000_uso/';
c.push(fuente(['Criterio, registro y vocabulario: ', link('criterio.md', E + 'criterio.md'), ', ', link('registro.md', E + 'registro.md'), ' y ', link('vocabulario.md', R + 'xyn10/vocabulario.md'), '.']));
c.push(fuente(['Las dos mediciones: ', link('ensayo.md', E + 'ensayo.md'), ' y ', link('ultimo_intento.md', E + 'ultimo_intento.md'), ', con las soluciones de los agentes en la misma carpeta.']));
c.push(fuente(['Los 20 problemas visibles y sus fuentes públicas: ', link('indice.md', E + 'problemas/indice.md'), '.']));
c.push(fuente(['Rodríguez Villarreal, A., *Un empate: ensayo 75* (diciembre de 2026), para la comparación anterior entre Xyn y Python.']));

const doc = new Document({
  creator: 'Alfredo Rodríguez Villarreal', title: 'Más corto no es más barato', features: { updateFields: true },
  styles: {
    default: { document: { run: { font: 'Calibri', size: 23, color: '1F2937' } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 36, bold: true, color: NEG }, paragraph: { spacing: { before: 420, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 26, bold: true, color: GRIS }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 24, bold: true, color: GRIS }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    ...nums.map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] })),
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'Más corto no es más barato. Ensayo 76', size: 16, color: '9CA3AF', italics: true })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '6B7280' })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync('Más corto no es más barato - ensayo 76.docx', buf); console.log('ok'); });
