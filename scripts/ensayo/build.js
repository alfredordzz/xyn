const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle, Footer, Header, PageNumber, LevelFormat, TableOfContents } = require('docx');
const H = require('./helpers.js');
const { c, p, h1, h2, link, fuente, nums, NEG, GRIS, AMARILLO, BRONCE } = H;

c.push(new Paragraph({ spacing: { before: 2400, after: 200 }, border: { left: { style: BorderStyle.SINGLE, size: 48, color: AMARILLO, space: 12 } }, children: [new TextRun({ text: 'ENSAYO 22 · EDICIÓN 9.17', bold: true, size: 28, color: BRONCE, characterSpacing: 60 })] }));
c.push(new Paragraph({ spacing: { after: 300 }, border: { bottom: { style: BorderStyle.SINGLE, size: 36, color: AMARILLO, space: 10 } }, children: [new TextRun({ text: 'Lo que pasa de un mes al siguiente', bold: true, size: 64, color: NEG })] }));
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'La edición 9.17 agrega dos recorridos para series de tiempo: dos listas a la par y un recorrido que acumula un estado. El pronóstico los usó siete veces y quitó sus funciones recursivas; los tableros casi no los necesitaron.', size: 28, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 700, after: 80 }, children: [new TextRun({ text: 'Alfredo Rodríguez Villarreal', size: 24, color: GRIS })] }));
c.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Monterrey, diciembre de 2026 · Ensayo de «La lengua común», versión 9 · Informe versión 1', size: 22, color: GRIS })] }));
c.push(new Paragraph({ spacing: { before: 500 }, children: [new TextRun({ text: 'Este texto se redactó con ayuda de Claude, un modelo de Anthropic. Todos los datos de los programas son inventados.', italics: true, size: 20, color: GRIS })] }));
c.push(new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'Contenido', bold: true, size: 36, color: NEG })] }));
c.push(new TableOfContents('Contenido', { hyperlink: true, headingStyleRange: '1-2' }));

require('./contenido.js')(H);

c.push(h1('Fuentes'));
const F = (t, u) => c.push(fuente([t + ' ', link(u, u)]));
c.push(fuente(['Rodríguez Villarreal, ', link('Liberación a piso en Xyn', 'https://claude.ai/artifact/G5DAR9wPVzFqQ71F9yXcmE'), ', la herramienta de este ensayo, con su código (diciembre de 2026).']));
c.push(fuente(['Rodríguez Villarreal, ', link('Plan de embarques en Xyn', 'https://claude.ai/artifact/Diy8CqewWcZrLWSRzsPj7B'), ', la herramienta de los ensayos (diciembre de 2026).']));
c.push(fuente(['Rodríguez Villarreal, *La lengua común: lenguajes, lenguas y sistemas*, versión 9, y *Mantener una herramienta en Xyn: ensayo 2*, versión 3, *Errores sembrados en Xyn y en Python: ensayo 3* y *Reglas del negocio como propiedades: ensayo 4*, *Propiedades con tipos propios: ensayo 5* *Recorrer la herramienta como un usuario: ensayo 6*, *Recorridos rápidos: ensayo 7*, *Lo que pedían los agentes: ensayo 8*, *Revisar el código que corre: ensayo 9*, *Una segunda herramienta: ensayo 10*, *Para toda orden: ensayo 11*, *Ramas de varias líneas: ensayo 12*, *Saber en qué renglón va: ensayo 13* y *Lo que se pidió y no se usó: ensayo 14*, *Lo que cabe en una línea: ensayo 15*, *Un error que encontraron los agentes: ensayo 16*, *Una herramienta escrita solo con la guía: ensayo 17*, *Una forma para las pruebas: ensayo 18*, *Series de tiempo sin índices: ensayo 19*, *Líneas que se pueden leer: ensayo 20*, *Un operador olvidado: ensayo 21* y *La lengua común*, versión 13 (diciembre de 2026).']));
c.push(p('Los errores sembrados, las tres versiones y las pruebas son de este ensayo; no tienen otra fuente.'));

const doc = new Document({
  creator: 'Alfredo Rodríguez Villarreal', title: 'Lo que pasa de un mes al siguiente', features: { updateFields: true },
  styles: {
    default: { document: { run: { font: 'Calibri', size: 23, color: '1F2937' } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 36, bold: true, color: NEG }, paragraph: { spacing: { before: 0, after: 240 }, keepNext: true, outlineLevel: 0 } },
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
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'Lo que pasa de un mes al siguiente. Ensayo 22', size: 16, color: '9CA3AF', italics: true })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '6B7280' })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync('Lo que pasa de un mes al siguiente - ensayo 22.docx', buf); console.log('ok'); });
