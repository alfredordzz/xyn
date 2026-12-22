"""Lo que hacen las seis herramientas de la segunda ronda ante celdas que la especificación no decide. Exploratorio."""
import glob, correr
T = ['Tarima;Destino;Tipo;Peso', 'T-1;Laredo;seca;800']
S = [('pesada', c, ['cargar_pesadas', ['Tarima;Peso;Fecha', f'T-1;{c}']]) for c in ['700;10.12.2026', '700;3.4.2026', '700;21-12-2026', '700;21-dic-2026', '700;21/12/26', '700;46377', '700;2026-12-21 14:30', '700 kg;2026-12-21', '7E2;2026-12-21', '+700;2026-12-21', '1 200;2026-12-21', '12.500;2026-12-21', '700.;2026-12-21', '.700;2026-12-21', '0700;2026-12-21', '700;2026/12/21', '700;20261221', '７００;2026-12-21', '700,00;2026-12-21', '1.200,00;2026-12-21', '1,234,567;2026-12-21']]
S += [('encabezado', e, ['cargar_pesadas', [e, 'T-1;700;2026-12-21']]) for e in ['tarima;PESO;fecha', 'Tarima ; Peso (kg) ;Fecha', 'Tarima;Peso kg;Fecha', 'Tarima;Peso (ton);Fecha', 'Tarima;Peso lbs;Fecha', 'Tarima;Peso neto;Fecha', 'Tarima;Peso;Fecha;Comentarios']]
S += [('clave', k, ['cargar_pesadas', ['Tarima;Peso;Fecha', f'{k};700;2026-12-21']]) for k in ['t-1', ' T-1 ', 'T–1', 'T-01', 'T1']]
hs = {r.split('/')[-2]: (correr.Xyn if r.endswith('xyn') else correr.Py)(r) for r in sorted(glob.glob('herramientas/ronda2/*/herramienta.*'), key=lambda r: r.split('/')[-2])}
print('| Qué | Celda | ' + ' | '.join(hs) + ' |')
for q, c, paso in S:
    fila = []
    for h in hs.values():
        m = h.inicio(); m = h.actualizar(m, h.leer('leer_tarimas', 1, T))
        ls = paso[1] if q != 'encabezado' or ';Comentarios' not in c else [c, 'T-1;700;2026-12-21;x']
        try:
            m = h.actualizar(m, h.leer('leer_pesadas', 1, ls)); r = h.resumen(m); t = r['tarimas'][0]
            fila.append({'declarado': 'no entra', 'vencida': 'entra, vencida'}.get(t['de'], 'entra') + ('' if t['de'] == 'declarado' else f" {t['peso'][0]:g}"))
        except Exception as x: fila.append('SE DETIENE ' + type(x).__name__)
    if len(set(fila)) > 1 or 'DETIENE' in ''.join(fila): print('|', q, '|', c, '|', ' | '.join(fila), '|')
