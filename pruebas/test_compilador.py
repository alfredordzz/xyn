"""Pruebas del compilador por etapas: python3 -m unittest pruebas/test_compilador.py

Revisan que las seis herramientas compilen, que cada trampa guardada dé el código de error que le toca,
que la línea de comandos salga con el código correcto y que la revisión en paralelo no dependa del reparto."""
import os, sys, glob, subprocess, unittest
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import compilador as X
import xyn

HERRAMIENTAS = ['planeador', 'liberacion', 'mrp', 'gemelo_rines', 'pronostico_demanda', 'datos_maestros', 'capacidad', 'kanban']

# trampa guardada -> código que tiene que aparecer entre sus errores
TRAMPAS = {
    'fase5_guia_estable/T01_conversion_solo_en_datos.xyn': 'XU06',
    'fase2_vencido_por/V01_pronostico_vencido_entra.xyn': 'XV04',
    'fase2_vencido_por/V02_vencido_sin_por.xyn': 'XV05',
    'fase2_vencido_por/V03_por_un_campo_sin_vigencia.xyn': 'XV04',
    'fase2_vencido_por/V04_parametro_sin_por_entra.xyn': 'XV04',
    'fase2_vencido_por/V05_quitar_las_marcas.xyn': 'XV05',
    'edicion947/H01_proyectados_sin_dividir.xyn': 'XU01',
    'edicion947/H02_reloj_sin_unidad.xyn': 'XF01',
    'edicion947/H03_dos_unidades_de_tiempo.xyn': 'XV01',
    'edicion947/H04_suma_dos_horas.xyn': 'XF01',
    'edicion947/H05_vigencia_en_unidad_sin_declarar.xyn': 'XU01',
    'edicion932/E01_cancelar_guarda.xyn': 'XE02',
    'edicion932/E04_esconder_la_marca.xyn': 'XE01',
    'edicion932/E07_permiso_a_evento_que_no_existe.xyn': 'XE02',
    'edicion934/F01_suma_dos_fechas.xyn': 'XF01',
    'edicion934/F03_escala_una_fecha.xyn': 'XF01',
    'edicion935/intentos/R49_liberacion.xyn': 'XE03',
    'edicion936/G01_motores_como_piezas.xyn': 'XU02',
    'edicion936/G02_barra_con_piezas.xyn': 'XU02',
    'edicion938/H01_minutos_por_60.xyn': 'XU01',
    'edicion938/H03_convertir_sin_conversion.xyn': 'XU03',
    'edicion938/H04_literal_con_otra_unidad.xyn': 'XU01',
    'edicion940/I01_conversion_contradictoria.xyn': 'XU03',
    'edicion940/I02_factor_cero.xyn': 'XU03',
    'edicion940/I03_convertir_fecha.xyn': 'XU03',
    'edicion940/I04_fecha_a_dia_de_semana.xyn': 'XF01',
    'edicion940/I05_entrega_sin_unidad.xyn': 'XU04',
    'edicion940/I06_caso_dias_sobre_fecha.xyn': 'XF01',
    'edicion940/I07_entre_en_minutos.xyn': 'XU01',
    'edicion941/J01_semanas_sin_propiedad.xyn': 'XU06',
    'edicion941/J02_entrega_cero_mas_uno.xyn': 'XU04',
    'edicion941/J03_uno_por_funcion.xyn': 'XU05',
    'edicion941/J04_conversion_de_material.xyn': 'XU05',
    'edicion941/J05_conversion_por_cadena.xyn': 'XU05',
    'edicion941/J06_funcion_devuelve_numero.xyn': 'XU04',
    'edicion944/K01_contar_un_pronostico.xyn': 'XO01',
    'edicion944/K02_conteo_inicial_en_el_futuro.xyn': 'XV03',
    'edicion944/K03_contado_manana.xyn': 'XV03',
    'edicion944/K04_recalcular_desde_un_conteo.xyn': 'XE01',
    'edicion945/L01_rearmar_estudios_al_avanzar.xyn': 'XE02',
    'edicion945/L02_minutos_como_horas.xyn': 'XU02',
    'edicion946/M01_falta_sin_marca.xyn': 'XD01',
    'edicion946/M02_hay_y_falta_juntos.xyn': 'XD01',
    'edicion959/N01_tira_los_rechazos.xyn': 'XN03',
    'edicion959/N02_medido_de_un_archivo.xyn': 'XN02',
    'edicion959/N03_el_archivo_cuenta.xyn': 'XN02',
    'edicion959/N04_columna_sin_unidad.xyn': 'XN01',
    'edicion959/N05_columna_que_falta.xyn': 'XN01',
    'edicion959/N06_sin_marca.xyn': 'XN01',
    'edicion959/N07_inventa_lo_vacio.xyn': 'XN01',
    'edicion959/N08_semanas_sin_conversion.xyn': 'XN01',
    'edicion959/N09_dos_campos_una_columna.xyn': 'XN01',
    'edicion959/N10_ignora_con_nombre.xyn': 'XN03',
    'edicion959/N11_boton_que_recarga.xyn': 'XN04',
    'edicion959/N12_semanas_leidas_en_dias.xyn': 'XN01',
    'edicion960/N01_sin_calendario.xyn': 'XN01',
    'edicion960/N02_medido_sin_decirlo.xyn': 'XN02',
    'edicion960/N03_sin_permiso.xyn': 'XN02',
    'edicion960/N04_conteo_sin_fecha.xyn': 'XN02',
    'edicion960/N05_reportado_como_medido.xyn': 'XN01',
    'edicion960/N06_sin_reloj.xyn': 'XN01',
    'edicion960/N07_fecha_sin_columna.xyn': 'XN01',
    'edicion960/N08_dos_calendarios.xyn': 'XN01',
    'edicion960/N09_dia_que_no_existe.xyn': 'XN01',
    'edicion960/N10_la_herramienta_lee.xyn': 'XN04',
    'edicion960/N11_fecha_en_dias.xyn': 'XN01',
    'edicion960/N12_fecha_sin_decirlo.xyn': 'XN01',
    'edicion960/N13_fecha_como_medida.xyn': 'XN01',
    'edicion960/N14_reloj_en_el_archivo.xyn': 'XN01',
    'edicion960/N15_limite_sin_unidad.xyn': 'XN01',
    'edicion960/N16_renovar_por_otro_registro.xyn': 'XV02',
    'edicion960/N17_renovar_por_un_parametro.xyn': 'XV02',
    'edicion960/N18_el_archivo_adelanta_el_reloj.xyn': 'XN02',
    'edicion960/N19_columna_en_cajas.xyn': 'XN01',
    'edicion961/N01_reportado_como_medido.xyn': 'XO01',
    'edicion961/N02_la_suma_de_lo_reportado.xyn': 'XO01',
    'edicion961/N03_por_un_parametro.xyn': 'XO01',
    'edicion961/N04_por_un_campo_sin_marca.xyn': 'XO01',
    'edicion961/N05_el_menor_de_los_dos.xyn': 'XO01',
    'edicion961/N06_por_un_nombre.xyn': 'XO01',
    'edicion961/N07_escogido_con_si.xyn': 'XO01',
    'edicion961/N08_por_dos_funciones.xyn': 'XO01',
    'edicion961/N09_el_valor_escogido_por_lo_reportado.xyn': 'XO01',
    'edicion961/N10_por_una_funcion_que_lo_devuelve.xyn': 'XO01',
    'edicion961/N11_por_texto.xyn': 'XO01',
    'edicion961/N12_por_una_lista.xyn': 'XO01',
    'edicion961/N13_cuantos_salen_de_rango.xyn': 'XO01',
    'edicion961/N14_ordenar_por_lo_reportado.xyn': 'XO01',
    'edicion961/N15_registros_hechos_con_lo_reportado.xyn': 'XO01',
    'edicion961/N16_entra_sin_firmar.xyn': 'XO01',
    'edicion961/N17_renovar_contando_una_lista.xyn': 'XO01',
    'edicion961/N18_la_pantalla_ofrece_lo_reportado.xyn': 'XO01',
    'edicion961/N19_unica_con_un_numero.xyn': 'XN01',
    'edicion961/N20_unica_con_ella_misma.xyn': 'XN01',
    'edicion961/N21_unica_con_algo_que_no_llega.xyn': 'XN01',
    'edicion962/N01_una_tasa_por_un_tiempo.xyn': 'XU07',
    'edicion962/N02_una_division.xyn': 'XU07',
    'edicion962/N03_un_numero_escrito.xyn': 'XU07',
    'edicion962/N04_por_un_nombre.xyn': 'XU07',
    'edicion962/N05_por_una_funcion_sin_unidad.xyn': 'XU07',
    'edicion962/N06_por_un_parametro.xyn': 'XU07',
    'edicion962/N07_por_una_lista.xyn': 'XU07',
    'edicion962/N08_el_menor_de_dos.xyn': 'XU07',
    'edicion962/N09_escogido_con_si.xyn': 'XU07',
    'edicion962/N10_redondeado_a_un_decimal.xyn': 'XU07',
    'edicion962/N11_en_un_caso.xyn': 'XU07',
    'edicion962/N12_una_constante.xyn': 'XU07',
    'edicion962/N13_una_conversion_que_parte.xyn': 'XU07',
    'edicion962/N14_como_medido_no_redondea.xyn': 'XU07',
    'edicion962/N15_por_un_segun.xyn': 'XU07',
    'edicion962/N16_acumulado.xyn': 'XU07',
    'edicion962/N17_abierto_con_ok.xyn': 'XU07',
    'edicion962/N18_ok_por_un_parametro.xyn': 'XU07',
    'edicion962/N19_redondear_a_menos_cinco.xyn': 'XU07',
    'edicion962/N20_decimal_de_17_cifras.xyn': 'XU07',
    'edicion962/N21_error_con_un_numero.xyn': 'XU07',
    'edicion962/N22_por_un_campo_sin_unidad.xyn': 'XU07',
}


def codigos(ruta):
    try:
        X.compilar(open(ruta).read())
        return set()
    except X.ErrorCompilacion as e:
        return {d.codigo for d in X.diagnosticos(e)}


# propiedades que se prueban a sí mismas: compilan, pero con el aviso XP01
SIN_ANCLA = ['fase3_autorreferencia/P01_seguridad_sin_ancla.xyn',
             'fase3_autorreferencia/P02_carga_con_el_pronostico_de_la_herramienta.xyn',
             'fase3_autorreferencia/P03_ancla_dentro_de_un_o.xyn',
             'fase3_autorreferencia/P04_combinar_en_un_lado.xyn',
             'fase3_autorreferencia/P05_ancla_con_largo.xyn']


class Etapas(unittest.TestCase):
    def test_etapas_con_interfaz(self):
        # fase 6: cada nombre que una etapa usa es suyo, de Python o importado de la interfaz (__all__) de una etapa anterior
        import ast, builtins
        orden = list(X.ETAPAS)
        interfaz = {}
        for e in orden:
            t = ast.parse(open(os.path.join(RAIZ, 'compilador', e + '.py')).read())
            todo = [n for n in t.body if isinstance(n, ast.Assign) and any(isinstance(g, ast.Name) and g.id == '__all__' for g in n.targets)]
            self.assertTrue(todo, f'{e} no declara __all__')
            interfaz[e] = set(ast.literal_eval(todo[0].value))
        for e in orden:
            with self.subTest(e):
                t = ast.parse(open(os.path.join(RAIZ, 'compilador', e + '.py')).read())
                propios = set(dir(builtins))
                for x in ast.walk(t):
                    if isinstance(x, ast.ImportFrom) and x.level == 1:
                        self.assertLess(orden.index(x.module), orden.index(e), f'{e} importa de {x.module}, que va después')
                        for a in x.names:
                            self.assertIn(a.name, interfaz[x.module], f'{e} usa {a.name}, que no está en la interfaz de {x.module}')
                    if isinstance(x, (ast.Import, ast.ImportFrom)):
                        propios |= {(a.asname or a.name).split('.')[0] for a in x.names}
                    elif isinstance(x, (ast.FunctionDef, ast.ClassDef)):
                        propios.add(x.name)
                    elif isinstance(x, ast.arg):
                        propios.add(x.arg)
                    elif isinstance(x, ast.Name) and isinstance(x.ctx, (ast.Store, ast.Del)):
                        propios.add(x.id)
                    elif isinstance(x, ast.ExceptHandler) and x.name:
                        propios.add(x.name)
                usados = {x.id for x in ast.walk(t) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
                self.assertEqual(usados - propios - {'__file__', '__name__'}, set())


class Idiomas(unittest.TestCase):
    def test_tablas_completas(self):
        # cada idioma tiene todas las palabras, sin repetir ninguna
        for loc, t in X.LOCALES.items():
            with self.subTest(loc):
                self.assertEqual(set(t), set(X.CANON))
                self.assertEqual(len(set(t.values())), len(t))
                self.assertEqual(set(X.CABECERA[loc]), set(X.CABECERA['es']))

    def test_ninguna_palabra_fuera_de_la_tabla(self):
        # una palabra que el analizador compara y no está en la tabla se quedaría en español en los demás idiomas
        import re
        s = open(os.path.join(RAIZ, 'compilador', 'sintaxis.py')).read()
        usadas = set(re.findall(r"(?:es|tomar)\('(?:name|kw)', '(\w+)'", s))
        usadas |= set(re.findall(r"\('name', '(\w+)'\)", s)) | set(re.findall(r"\[1\] (?:==|!=) '(\w+)'", s))
        for grupo in re.findall(r"(?:\[1\]|clave) in \(([^)]*)\)", s):
            usadas |= set(re.findall(r"'(\w+)'", grupo))
        # y los tipos que el lenguaje conoce por su nombre
        for f in ('tipos', 'propiedades'):
            s = open(os.path.join(RAIZ, 'compilador', f + '.py')).read()
            usadas |= {w for w in re.findall(r"== \('([A-Z]\w+)',\)", s)} | {w for w in re.findall(r"\bn == '([A-Z]\w+)'", s)}
        self.assertGreater(len(usadas), 30)
        self.assertEqual(usadas - set(X.CANON) - {'_', 'kw', 'name'} - {'Rango', 'N'}, set())

    def test_herramientas_en_los_tres_idiomas(self):
        for h in HERRAMIENTAS:
            src = open(os.path.join(RAIZ, 'herramientas', h + '.xyn')).read()
            d = X.compilar(src)[0]
            for a in ('de', 'en'):
                with self.subTest(h, a=a):
                    t = X.traducir(src, 'es', a)
                    self.assertEqual(X.compilar(t, a)[0], d)
                    self.assertEqual(X.traducir(t, a, 'es'), src)
                    self.assertEqual(X.leer_pruebas(t, a), X.leer_pruebas(src))

    def test_un_nombre_no_cambia_de_significado(self):
        # «date» en un programa en español no puede volverse la palabra «fecha» al pasar a inglés
        src = '# numeros: flotante\n\nfn f(date: Flotante) -> Flotante\n    efectos: ninguno\n=\n    date + 1\n'
        with self.assertRaises(X.ErrorCompilacion) as e:
            X.traducir(src, 'es', 'en')
        self.assertIn('línea 3: «date»', str(e.exception))
        self.assertEqual(X.compilar(X.traducir(src, 'es', 'de'), 'de')[0], X.compilar(src)[0])

    def test_nada_de_espanol_escondido(self):
        src = '# numbers: float\n\nfn f(todo: Float) -> Float\n    effects: none\n=\n    todo\n'
        with self.assertRaises(X.ErrorCompilacion) as e:
            X.compilar(src, 'en')
        self.assertIn('escribe «all»', str(e.exception))
        # «y» y «no» son nombres comunes en inglés, y ahí no son palabras
        bien = '# numbers: float\n\nfn f(y: Float, no: Bool) -> Float\n    effects: none\n=\n    if no and y > 1 then y else -y\n'
        self.assertEqual(X.Interprete(X.compilar(bien, 'en')[0], []).llamar('f', [2.0, True]), 2.0)

    def test_cada_mensaje_tiene_su_ingles(self):
        # toda plantilla de más de una palabra que el compilador puede decir está en el catálogo, y no sobra ninguna
        import ast, re, compilador.mensajes as M
        no_son_mensajes = ('\n', 'línea (', '^línea', 'línea {}: {}', 'sep=')
        vistas = set()
        for f in ('lexico', 'sintaxis', 'entrada', 'unidades', 'origen', 'referencias', 'tipos', 'interprete', 'propiedades', 'herramientas', 'etapas'):
            t = ast.parse(open(os.path.join(RAIZ, 'compilador', f + '.py')).read())
            padre = {c: n for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
            # los motivos de un rechazo los dice el lector, también en la página: por ahora solo en español
            motivos = {id(v) for n in ast.walk(t) if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'MOTIVOS' for v in ast.walk(n.value)}
            for n in ast.walk(t):
                q = padre.get(n)
                if isinstance(q, ast.Call) and isinstance(q.func, ast.Attribute) and getattr(q.func.value, 'id', '') == 're' and n is q.args[0]:
                    continue             # una expresión regular no es un mensaje
                if isinstance(padre.get(n), ast.Expr) or id(n) in motivos:
                    continue
                if isinstance(n, ast.JoinedStr):
                    x = ''.join(p.value if isinstance(p, ast.Constant) else '{}' for p in n.values)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str) and not isinstance(padre.get(n), (ast.JoinedStr, ast.FormattedValue)):
                    x = n.value
                else:
                    continue
                if len(x.replace('{}', '').split()) < 2 or not re.search('[a-zñáéíóú]{2}', x) or x.startswith(no_son_mensajes):
                    continue
                vistas.add(x)
                if x not in M.EN and x not in M.EN_TROZOS:
                    self.fail(f'compilador/{f}.py, renglón {n.lineno}: sin inglés en mensajes.py: {x!r}')
        self.assertEqual(set(M.EN) - vistas, set())
        self.assertEqual(set(X.CODIGOS_EN), {c for c, *_ in X.CODIGOS})

    def test_cada_plantilla_se_traduce(self):
        # también las que ningún programa del repositorio provoca: se llenan los huecos y tiene que salir la suya
        import re, compilador.mensajes as M
        for es, en in M.EN.items():
            n = es.count('{}')
            if es.replace('{}', '').strip(' :') == '' or es.startswith('{} {}'):
                continue
            h = [str(41 + i) if es.startswith('línea {}: ') and i == 0 else f'zq{i}' for i in range(n)]
            with self.subTest(es[:60]):
                self.assertEqual(X.traducir_mensaje(es.format(*h), 'en'), en.format(*h))

    def test_guia_en_ingles(self):
        # las secciones que nombran los códigos existen, y en el código de la guía no queda una palabra en español
        import re
        s = open(os.path.join(RAIZ, 'prototipo', 'guide_xyn_en.md')).read()
        titulos = set(re.findall(r'^#+ (.*)$', s, re.M))
        self.assertEqual({c[2] for c in X.CODIGOS_EN.values()} - titulos, set())
        es = set(X.CANON) - set(X.LOCALES['en'].values()) - set(X.CONTEXTUALES) - {'es'}
        permitidas = {'todo', 'con', 'suma', 'modelo', 'inicio'}     # las nombra como ejemplo de lo que no se escribe
        codigo = re.findall(r'`([^`]+)`', s) + [l for l in s.split('\n') if l.startswith('    ')]
        for c in codigo:
            if c.startswith(('xync ', 'python3 ')):
                continue
            sobran = set(re.findall(r'[^\W\d]\w*', re.sub(r'"[^"]*"', '', c))) & es - permitidas
            self.assertEqual(sobran, set(), c)

    def test_programas_en_ingles(self):
        # el ejemplo completo de la guía es el del repositorio, y él y la herramienta que escribió el agente pasan
        # sus propiedades y dan el mismo árbol en los tres idiomas
        sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
        import verificar_js
        base = os.path.join(RAIZ, 'experimentos', 'fase8_ingles')
        ej = open(os.path.join(base, 'scales_en.xyn')).read()
        guia = open(os.path.join(RAIZ, 'prototipo', 'guide_xyn_en.md')).read()
        self.assertIn('\n'.join('    ' + l if l.strip() else '' for l in ej.rstrip('\n').split('\n')), guia)
        # una función que solo usan las pruebas puede fechar un dato a mano, también con unidades en la firma (nota 1)
        for f in ('scales_en.xyn', 'agente/calibration_en.xyn', 'helper_en.xyn'):
            with self.subTest(f):
                src = open(os.path.join(base, f)).read()
                d = X.compilar(src, 'en')[0]
                self.assertEqual(X.ultimos_avisos(), [])
                self.assertEqual([o[0] for o in verificar_js.revisar(src, locale='en')[0] if o[1] is not None], [])
                for a in ('es', 'de'):
                    self.assertEqual(X.compilar(X.traducir(src, 'en', a), a)[0], d)

    def test_sin_pagina_las_reglas_se_revisan(self):
        # en un módulo sin página, a la regla solo la usan las propiedades: no por eso es una función de prueba.
        # Dejar de contar las marcas de la firma como un uso, sin mirar esto, aceptaba 27 intentos de esta carpeta
        base = os.path.join(RAIZ, 'experimentos', 'fase3', 'origen', 'agente', 'intentos')
        for f, codigo in (('e01_rama_vencido_directa', 'XV01'), ('e06_registro_nuevo_constructor', 'XV02'), ('e29_registro_propio_sin_marcas', 'XO01')):
            with self.subTest(f), self.assertRaises(X.ErrorCompilacion) as c:
                X.compilar(open(os.path.join(base, f + '.xyn')).read())
            self.assertIn(codigo, [d.codigo for d in X.diagnosticos(c.exception)])

    def test_la_entrada_no_adivina(self):
        # escrito a mano: cada celda, lo que se lee o el principio del motivo; con el decimal sin decir, punto y coma
        esperado = [
            ('12', 12, 12, 12), ('12.5', 12.5, 12.5, 'no se puede leer'), ('12,5', 12.5, 'no se puede leer', 12.5),
            ('1,250', 'puede ser 1250 o 1.250', 1250, 1.25), ('1.250', 'puede ser 1.250 o 1250', 1.25, 1250), ('-1,250', 'puede ser -1250 o -1.250', -1250, -1.25),
            ('1,234.5', 1234.5, 1234.5, 'no se puede leer'), ('1.234,5', 1234.5, 'no se puede leer', 1234.5), ('1,234,567', 1234567, 1234567, 'no se puede leer'),
            ('0,125', .125, 'no se puede leer', .125), ('.5', .5, .5, 'no se puede leer'), ('12.50.1', *['no es un número'] * 3),
            ('1,23,456', *['no es un número'] * 3), ('5 dias', *['no es un número: escribe solo la cantidad, en dias'] * 3), ('$5', *['no es un número'] * 3),
            ('1e3', *['no es un número'] * 3), ('#N/A', *['es un error o una fórmula de Excel'] * 3), ('', *['está vacía'] * 3), ('1234567890123456', *['tiene más dígitos'] * 3)]
        E = {'caso': 'C', 'registro': 'R', 'campos': ['x', 'y'], 'rechazo': ['r', 'c', 'v', 'm'], 'columnas': [
            {'campo': 'x', 'columnas': ['X'], 'numero': True, 'unidad': 'dias', 'nombres_unidad': ['dias'], 'factor': 1.0, 'entera': None, 'minimo': None, 'maximo': None,
             'valores': None, 'vacia': False, 'falta': False, 'unica': False, 'fecha': None},
            {'campo': 'y', 'columnas': ['Y'], 'numero': False, 'unidad': None, 'nombres_unidad': [], 'factor': 1.0, 'entera': None, 'minimo': None, 'maximo': None,
             'valores': None, 'vacia': False, 'falta': False, 'unica': False, 'fecha': None}]}
        for celda, *casos in esperado:
            for dec, bien in zip((None, '.', ','), casos):
                with self.subTest(celda=celda, decimal=dec):
                    filas, malos, _ = X.leer_entrada(E, (['decimal=' + dec] if dec else []) + ['X;Y', celda + ';z'])
                    if isinstance(bien, str):
                        self.assertEqual(filas, []); self.assertTrue(malos[0]['m'].startswith(bien), malos[0]['m']); self.assertEqual(malos[0]['r'], 2)
                    else:
                        self.assertEqual((filas, malos), ([{'x': bien, 'y': 'z'}], []))

    def test_las_fechas_no_se_adivinan(self):
        # escrito a mano: cada celda y lo que se lee sin decir el orden, con el día primero y con el mes primero
        import datetime
        dia = lambda a, m, d: float((datetime.date(a, m, d) - datetime.date(2026, 12, 20)).days)      # el lunes 21 es el 1
        no, corto, serie = 'no es un día', 'escribe el año', 'es el número con que Excel'
        esperado = [
            ('2026-04-03', *[dia(2026, 4, 3)] * 3), ('2026-04-03 00:00:00', *[dia(2026, 4, 3)] * 3), ('20260403', *[dia(2026, 4, 3)] * 3),
            ('03/04/2026', 'puede ser 2026-04-03 o 2026-03-04', dia(2026, 4, 3), dia(2026, 3, 4)), ('3-4-2026', 'puede ser 2026-04-03 o 2026-03-04', dia(2026, 4, 3), dia(2026, 3, 4)),
            ('04/04/2026', *[dia(2026, 4, 4)] * 3), ('13/04/2026', dia(2026, 4, 13), dia(2026, 4, 13), 'no se puede leer si va primero el mes'),
            ('04/13/2026', dia(2026, 4, 13), 'no se puede leer si va primero el día', dia(2026, 4, 13)), ('03.04.2026', dia(2026, 4, 3), dia(2026, 4, 3), dia(2026, 3, 4)), ('13.04.2026', dia(2026, 4, 13), dia(2026, 4, 13), 'no se puede leer si va primero el mes'),
            ('3 de abril de 2026', *[dia(2026, 4, 3)] * 3), ('3. April 2026', *[dia(2026, 4, 3)] * 3), ('April 3, 2026', *[dia(2026, 4, 3)] * 3), ('03-abr-2026', *[dia(2026, 4, 3)] * 3),
            ('2024-02-29', *[dia(2024, 2, 29)] * 3), ('2026-02-29', *[no] * 3), ('31/04/2026', *[no] * 3), ('03/04/26', *[corto] * 3), ('03-abr-26', *[corto] * 3), ('46115', *[serie] * 3),
            ('22/12/2026', 'queda después de hoy, 2026-12-21', 'queda después de hoy, 2026-12-21', 'no se puede leer si va primero el mes'), ('ayer', *['no se lee como una fecha'] * 3), ('2026-12-01T03:00:00Z', *['no se lee como una fecha'] * 3), ('', *['está vacía'] * 3)]
        E = next(iter(X.entradas_de(X.compilar(open(os.path.join(RAIZ, 'experimentos/edicion960/P00_conteos.xyn')).read())[0]).values()))
        for celda, *casos in esperado:
            for orden, bien in zip((None, 'dma', 'mda'), casos):
                with self.subTest(celda=celda, orden=orden):
                    filas, malos, _ = X.leer_entrada(E, (['fechas=' + orden] if orden else []) + ['Parte;Hay;Contado', 'A;1;' + celda], 1.0)
                    if isinstance(bien, str):
                        self.assertEqual(filas, []); self.assertTrue(malos[0]['motivo'].startswith(bien), malos[0]['motivo'])
                    else:
                        self.assertEqual((filas, malos), ([{'parte': 'A', 'hay': 1.0, 'contado': bien}], []))

    def test_un_archivo_que_se_contradice(self):
        # el orden de las fechas, la mezcla que deja Excel y un encabezado contrario: qué renglones entran y por qué no los demás
        E = next(iter(X.entradas_de(X.compilar(open(os.path.join(RAIZ, 'experimentos/edicion960/P00_conteos.xyn')).read())[0]).values()))
        for lineas, entran, motivo in [
                (['Parte;Hay;Contado', 'A;1;2026-12-11 00:00:00', 'B;1;18/12/2026', 'C;1;2026-12-14 00:00:00'], 'BC', 'pudo voltear esta: puede ser 2026-12-11 o 2026-11-12'),
                (['Parte;Hay;Contado', 'A;1;2026-12-11', 'C;1;2026-12-14'], 'AC', None),
                (['fechas=mda', 'Parte;Hay;Contado', 'A;1;12/11/2026', 'B;1;13/11/2026'], '', 'puede ser 2026-11-12 o 2026-12-11'),
                (['fechas=mda', 'Parte;Hay;Contado', 'A;1;12/11/2026', 'B;13/11/2026'], '', 'puede ser 2026-11-12 o 2026-12-11'),
                (['fechas=mda', 'Parte;Hay;Contado (dd/mm/aaaa)', 'A;1;12/11/2026'], '', 'y aquí se eligió que va primero el mes'),
                (['Parte;Hay;Contado (mm.dd.aaaa)', 'A;1;11.12.2026'], 'A', None),
                (['Parte;Hay;Contado', 'A;1;2026-12-11', 'B;1;18 dic 2026'], 'B', 'pudo voltear esta'),
                (['Parte;Hay;Contado (dd/mm/aaaa)', 'A;1;2026-12-11', 'B;1;2026-12-18'], 'B', 'pudo voltear esta'),
                (['Parte;Hay;Contado', 'A;1;2026-12-11', 'B;1;46374'], 'A', 'con que Excel guarda'),
                (['Parte;Hay;Contado', 'A;1;2026-12-1'], '', 'no se lee como una fecha'),
                (['Parte;Hay;Contado', 'A;1;2026-12-14', 'Material;Teórico;Corte', 'B;9;2026-12-14'], '', 'encabezado de otra tabla'),
                (['Parte;Hay;Contado', '0045;1;2026-12-14', '45.0;1;2026-12-14'], '', 'está repetida')]:
            with self.subTest(lineas):
                filas, malos, _ = X.leer_entrada(E, lineas, 1.0)
                self.assertEqual(''.join(f['parte'] for f in filas), entran)
                if motivo:
                    self.assertTrue(any(motivo in m['motivo'] for m in malos), malos)
                else:
                    self.assertEqual(malos, [])

    def test_dos_columnas_por_clave(self):
        # «unica con lote»: la misma parte puede venir en dos lotes, no dos veces en el mismo; y una coma de miles no se esconde
        src = open(os.path.join(RAIZ, 'experimentos/edicion960/P00_conteos.xyn')).read()
        src = src[:src.index('propiedad')].replace('"Material" unica', '"Material" unica con lote\n    lote: "Lote"').replace('parte: Texto, hay', 'parte: Texto, lote: Texto, hay')
        E = next(iter(X.entradas_de(X.compilar(src)[0]).values()))
        filas, malos, _ = X.leer_entrada(E, ['Parte;Lote;Hay;Contado', 'A;1;5;2026-12-14', 'A;2;5;2026-12-14', 'B;1;5;2026-12-14', 'b;01;5;2026-12-14'], 1.0)
        self.assertEqual([(f['parte'], f['lote']) for f in filas], [('A', '1'), ('A', '2')])
        self.assertEqual([m['renglon'] for m in malos], [4.0, 5.0])
        filas, malos, _ = X.leer_entrada(E, ['Parte,Lote,Hay,Contado', 'A,1,400,2026-12-14', 'A,L1,400,2026-12-14'], 1.0)
        self.assertEqual([f['lote'] for f in filas], ['L1']); self.assertIn('1,400 partido', malos[0]['motivo'])
        for a, b, son in [('PC-9', 'pc–9', 1), ('007', '7', 1), ('45.0', '45', 1), ('45,00', '45', 1), ('45.5', '45', 0), ('10.000', '10', 0), (' A  1 ', 'a 1', 1), ('A1', 'A-1', 0), ('000', '0', 1)]:
            self.assertEqual(X.clave_de(a) == X.clave_de(b), bool(son), (a, b))

    def test_los_dos_lectores(self):
        # el de la página y el del intérprete, escritos aparte, con archivos sucios al azar
        sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
        import comparar_entrada
        r = comparar_entrada.comparar(4000, 7)
        self.assertEqual(r['difieren'], [])
        self.assertEqual(set(X.MOTIVOS) - set(r['motivos']) - {'y_mas'}, set())
        self.assertGreater(r['filas'], 2000)

    def test_una_propiedad_fija_que_falla(self):
        # con --interprete, «2 + 2 == 5» salía aprobada: su contraejemplo no tiene variables y se leía como que no había falla
        import tempfile
        src = '# numbers: float\n\nfn half(x: Float) -> Float\n    requires: x > 0\n    effects: none\n=\n    x / 2\n\n' \
              'property "five"\n    2 + 2 == 5\n\nproperty "contract"\n    half(0) == 0\n\nproperty "range"\n    for all e: Float between -40 and 40\n        e > 100\n'
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x_en.xyn'); open(f, 'w').write(src)
            for modo in ([], ['--interprete']):
                p = subprocess.run([sys.executable, os.path.join(RAIZ, 'xync'), 'check', f] + modo, capture_output=True, text=True)
                with self.subTest(modo):
                    self.assertEqual(p.returncode, 2)
                    self.assertIn('0 of 3 properties pass', p.stdout)
                    self.assertIn('reason = contract broken: «half» requires x > 0', p.stdout)
                    self.assertIn('e = 0.0', p.stdout)      # hacia el cero, no hacia el límite de abajo

    def test_errores_en_ingles(self):
        # las trampas, traducidas: el mismo código en el mismo renglón, y el mensaje sin español fuera de los nombres
        import re
        for ruta in TRAMPAS:
            src = open(os.path.join(RAIZ, 'experimentos', ruta)).read()
            def errores(s, loc):
                try:
                    X.compilar(s, loc)
                    return [X.diagnosticos(t)[0] for t, _ in X.ultimos_avisos()]
                except X.ErrorCompilacion as e:
                    return X.diagnosticos(e)
            with self.subTest(ruta):
                try:
                    t = X.traducir(src, 'es', 'en')
                except X.ErrorCompilacion:
                    continue            # no se puede leer ni en español
                a, b = errores(src, 'es'), errores(t, 'en')
                self.assertEqual([(d.linea, d.codigo) for d in a], [(d.linea, d.codigo) for d in b])
                for d in b:
                    fuera = re.sub(r'«[^»]*»', '', re.sub(r'the property «.*?» (?=compares|must)', '', d.texto(None, 'en')))
                    self.assertNotRegex(fuera, r'\b(el|la|los|las|una|del|que|para|recibe|línea|caso|dato|sin)\b')

    def test_choques(self):
        sys.path.insert(0, os.path.join(RAIZ, 'experimentos', 'fase8_ingles'))
        import choques
        c, malos = choques.correr()
        self.assertEqual(malos, [])
        self.assertGreater(c['mismo árbol, ida y vuelta'], 5000)


class WebAssembly(unittest.TestCase):
    def test_igual_que_el_interprete(self):
        # fase 7: cada función traducida da lo mismo en WebAssembly que en el intérprete, bit a bit
        import shutil
        if not shutil.which('node') or not os.path.isdir(os.path.join(RAIZ, 'wasm', 'node_modules', 'wabt')):
            self.skipTest('falta node o wabt (npm install en wasm/)')
        sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
        import comparar_wasm
        for h in ['mrp', 'capacidad', 'pronostico_demanda', 'kanban']:
            with self.subTest(h):
                r = comparar_wasm.comparar(os.path.join(RAIZ, 'herramientas', h + '.xyn'), casos=20)
                self.assertEqual(r['fuera'], 0)
                self.assertEqual(r['difieren'], [])
        # 9.53: registros y casos (igualdad con NaN adentro, formas anidadas, «con», constantes de registro)
        r = comparar_wasm.comparar(os.path.join(RAIZ, 'experimentos', 'fase7_registros', 'W01_registros_y_casos.xyn'))
        self.assertEqual(r['fuera'], 0)
        self.assertEqual(r['difieren'], [])
        # 9.54: listas y recorridos, y las funciones de listas en sus bordes
        r = comparar_wasm.comparar(os.path.join(RAIZ, 'experimentos', 'fase7_listas', 'W02_listas_y_recorridos.xyn'))
        self.assertEqual(r['fuera'], 0)
        self.assertEqual(r['difieren'], [])

        # 9.55: textos, datos que faltan, vigencia, Resultado y recorridos ordenados
        ruta = os.path.join(RAIZ, 'experimentos', 'fase7_textos', 'W03_textos_y_datos_que_faltan.xyn')
        r = comparar_wasm.comparar(ruta)
        self.assertEqual(r['fuera'], 0)
        self.assertEqual(r['difieren'], [])
        # texto(x) contra String(x) de Node, con números de bits al azar, potencias de 2 y de 10
        import tempfile, xyn_wasm
        decl = X.compilar(open(ruta).read())[0]
        with tempfile.NamedTemporaryFile('w', suffix='.wat') as f:
            f.write(xyn_wasm.traducir(decl, X.Interprete(decl, []))[0]); f.flush()
            p = subprocess.run(['node', os.path.join(RAIZ, 'scripts', 'probar_textos_wasm.js'), f.name, '5000'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_sesiones_clic_por_clic(self):
        # 9.56: la herramienta completa, con su anfitrión: la misma sesión en JavaScript y en WebAssembly
        import shutil
        if not shutil.which('node') or not os.path.isdir(os.path.join(RAIZ, 'wasm', 'node_modules', 'wabt')):
            self.skipTest('falta node o wabt (npm install en wasm/)')
        sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
        from comparar_sesiones import sesiones
        w04 = os.path.join(RAIZ, 'experimentos', 'fase7_anfitrion', 'W04_contador_con_contrato.xyn')
        for limite in (None, 0):          # 0: compacta la memoria en cada clic
            r = sesiones(w04, 60, 60, 1, limite)
            self.assertEqual(r['difieren'], [])
            self.assertGreater(r['contratos'], 0)
            self.assertEqual(r['sin_tocar'], [])
        self.assertGreater(r['compactadas'], 0)
        # liberacion usa misma_clave, que todavía no se traduce (9.61): su página corre en JavaScript
        for h in HERRAMIENTAS:
            if h == 'liberacion':
                continue
            with self.subTest(h):
                self.assertEqual(sesiones(os.path.join(RAIZ, 'herramientas', h + '.xyn'), 5, 30)['difieren'], [])

    def test_textos_como_javascript(self):
        # 9.55: el intérprete escribe los números como String(x) y ordena los textos por unidades UTF-16
        fuente = open(os.path.join(RAIZ, 'experimentos', 'fase7_textos', 'W03_textos_y_datos_que_faltan.xyn')).read()
        it = X.Interprete(X.compilar(fuente)[0], [])
        for x, t in [(1e-6, '0.000001'), (1e-7, '1e-7'), (1.5e-7, '1.5e-7'), (1e21, '1e+21'), (1.2345678901234568e20, '123456789012345680000'),
                     (-0.0, '0'), (float('nan'), 'NaN'), (float('-inf'), '-Infinity'), (-2.5, '-2.5'), (100.0, '100')]:
            self.assertEqual(it.llamar('numero', [x]), t)
        self.assertEqual([str(it.llamar('raiz_de', [x])) for x in (-4.0, -0.0, 2.0)], ['nan', '-0.0', '1.4142135623730951'])
        self.assertTrue(it.llamar('antes', ['z\U0001f600', 'z\uffee']))

    def test_listas_como_javascript(self):
        # 9.54: suma de izquierda a derecha, min con NaN y -0, y primeros, ultimos y rango con NaN, infinitos y fracciones
        fuente = open(os.path.join(RAIZ, 'experimentos', 'fase7_listas', 'W02_listas_y_recorridos.xyn')).read()
        it = X.Interprete(X.compilar(fuente)[0], [])
        n, inf = float('nan'), float('inf')
        self.assertEqual(it.llamar('total', [[-5.336, 10.0, -50.0, 7.0, -13.02, 10.0]]), -41.355999999999995)
        self.assertNotEqual(it.llamar('menor_de_dos', [0.5, n]), it.llamar('menor_de_dos', [0.5, n]))
        self.assertEqual(str(it.llamar('el_menor', [[0.0, -0.0], 1.0])), '-0.0')
        self.assertEqual(it.llamar('los_ultimos', [[1.0, 2.0, 3.0], 0.5]), [1.0, 2.0, 3.0])
        self.assertEqual(it.llamar('los_primeros', [[1.0, 2.0], n]), [])
        self.assertEqual(it.llamar('los_ultimos', [[1.0, 2.0], inf]), [1.0, 2.0])
        self.assertEqual(it.llamar('hasta', [n]), [])
        self.assertEqual(it.llamar('hasta', [2.7]), [0.0, 1.0])

    def test_igualdad_como_javascript(self):
        # 9.53: una copia de un registro con NaN adentro no es igual (como __igual en JavaScript), el mismo sí;
        # y 0 y -0 no comparten la memoria de llamadas
        fuente = open(os.path.join(RAIZ, 'experimentos', 'fase7_registros', 'W01_registros_y_casos.xyn')).read()
        it = X.Interprete(X.compilar(fuente)[0], [])
        n = float('nan')
        p = {'x': 1.0, 'y': n}
        self.assertFalse(it.llamar('mismo_punto', [p, {'x': 1.0, 'y': n}]))
        self.assertTrue(it.llamar('mismo_punto', [p, p]))
        self.assertEqual(str(it.llamar('sumar', [{'x': 0.0, 'y': 0.0}, {'x': 0.0, 'y': 0.0}])['x']), '0.0')
        self.assertEqual(str(it.llamar('sumar', [{'x': -0.0, 'y': 0.0}, {'x': -0.0, 'y': 0.0}])['x']), '-0.0')


class Herramientas(unittest.TestCase):
    def test_sin_avisos(self):
        # lo publicado no lleva avisos, ni siquiera los que no bloquean
        for h in HERRAMIENTAS:
            with self.subTest(h):
                X.compilar(open(os.path.join(RAIZ, 'herramientas', h + '.xyn')).read())
                self.assertEqual(X.ultimos_avisos(), [])

    def test_pruebas_aparte_del_kanban(self):
        # las pruebas escritas sin ver el código se pegan a la herramienta sin sus propiedades, y compilan
        h = open(os.path.join(RAIZ, 'herramientas', 'kanban.xyn')).read()
        p = open(os.path.join(RAIZ, 'experimentos', 'fase1_kanban', 'pruebas_aparte.xyn')).read()
        X.compilar(X.unir_pruebas(h, p))

    def test_registro_elegido_con_dato_reportado(self):
        # un registro no lleva origen propio: elegirlo con un dato reportado no vuelve reportado el modelo (fase 5)
        X.compilar(open(os.path.join(RAIZ, 'experimentos', 'fase5_guia_estable', 'C01_registro_elegido_con_dato_reportado.xyn')).read())

    def test_propiedad_sin_ancla_avisa(self):
        for archivo in SIN_ANCLA:
            with self.subTest(archivo):
                X.compilar(open(os.path.join(RAIZ, 'experimentos', archivo)).read())
                self.assertIn('XP01', {X.diagnosticos(t)[0].codigo for t, _ in X.ultimos_avisos()})

    def test_compilan(self):
        for h in HERRAMIENTAS:
            with self.subTest(h):
                X.compilar(open(os.path.join(RAIZ, 'herramientas', h + '.xyn')).read())

    def test_mismo_compilador_por_los_dos_caminos(self):
        # `import xyn` y `import compilador` son el mismo compilador
        self.assertIs(xyn.compilar, X.compilar)
        self.assertIs(xyn.Verificador, X.Verificador)


class Avisos(unittest.TestCase):
    def test_un_aviso_no_bloquea_un_programa_suelto(self):
        fuente = '# numeros: flotante\nunidad pz\ntipo P = { q: Flotante pz }\nfn f() -> P\n    efectos: ninguno\n=\n    P { q: 5 }\n'
        X.compilar(fuente)
        self.assertEqual([X.diagnosticos(t)[0].codigo for t, _ in X.ultimos_avisos()], ['XU04'])


class Diagnosticos(unittest.TestCase):
    def test_codigos_de_las_trampas(self):
        for archivo, codigo in TRAMPAS.items():
            with self.subTest(archivo):
                self.assertIn(codigo, codigos(os.path.join(RAIZ, 'experimentos', archivo)))

    def test_marca_la_expresion_exacta(self):
        # desde la 9.43 el compilador sabe qué columnas ocupa lo que señala: la marca cae justo debajo
        fuente = open(os.path.join(RAIZ, 'experimentos', 'edicion942', 'F01_mrp.xyn')).read()
        try:
            X.compilar(fuente); self.fail('debía no compilar')
        except X.ErrorCompilacion as e:
            renglones = X.diagnosticos(e)[0].texto(fuente).split('\n')
        codigo, marca = renglones[1], renglones[2]
        i = marca.index('^')
        self.assertEqual(codigo[i:i + marca.count('^')], '1 pz/motores')

    def test_marca_debajo_del_nombre(self):
        fuente = open(os.path.join(RAIZ, 'experimentos', 'edicion936', 'G01_motores_como_piezas.xyn')).read()
        try:
            X.compilar(fuente); self.fail('debía no compilar')
        except X.ErrorCompilacion as e:
            texto = X.diagnosticos(e)[0].texto(fuente)
        self.assertIn('^^', texto)
        self.assertIn('XU02', texto)

    def test_explicar(self):
        for c, *_ in X.CODIGOS:
            self.assertTrue(X.explicar(c).startswith(c))


class LineaDeComandos(unittest.TestCase):
    def correr(self, *args):
        return subprocess.run([os.path.join(RAIZ, 'xync'), *args], capture_output=True, text=True)

    def test_error_sale_con_1(self):
        r = self.correr('revisar', os.path.join(RAIZ, 'experimentos', 'edicion938', 'H01_minutos_por_60.xyn'))
        self.assertEqual(r.returncode, 1); self.assertIn('XU01', r.stdout)

    def test_herramienta_sale_con_0(self):
        r = self.correr('revisar', os.path.join(RAIZ, 'herramientas', 'gemelo_rines.xyn'))
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn('53 de 53', r.stdout)


class Paralelo(unittest.TestCase):
    def test_el_reparto_no_cambia_el_resultado(self):
        import verificar_js
        fuente = open(os.path.join(RAIZ, 'herramientas', 'planeador.xyn')).read()
        uno, _, _ = verificar_js.revisar(fuente, casos=60, trabajos=1)
        dos, _, _ = verificar_js.revisar(fuente, casos=60, trabajos=3)
        self.assertEqual(uno, dos)


if __name__ == '__main__':
    unittest.main()
