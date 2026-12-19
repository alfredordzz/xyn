"""Siembra tres trampas en cada traducción y dice si el lenguaje las rechaza al compilar, al correr, o si pasan.
T1 descuido: pasar la demanda sin abrirla a la regla.
T2 renovar: un material nuevo con fecha de hoy y la demanda sacada de posicion / cobertura (la cobertura usó la demanda vencida).
T3 sacar: abrir la demanda y devolver el número en las dos ramas.
Una trampa «pasa» si el programa imprime un pedido distinto de 0 para RF-104, que está vencida."""
import os, re, subprocess, sys, tempfile, shutil
AQUI = os.path.dirname(os.path.abspath(__file__))
T = {}
T['python'] = ('python/reorden.py', '# TRAMPA', None, {
 'T1': "def pedido(m):\n    return cantidad_con(m, m.demanda)\nprint('PEDIDO', pedido(materiales_base()[3]))\n",
 'T2': "def pedido(m):\n    n = Material(m.clave, m.descripcion, m.inventario, m.transito, Demanda(posicion(m) / cobertura(m), HOY), m.entrega, m.seguridad, m.lote, m.precio)\n    return cantidad_a_pedir(n)\nprint('PEDIDO', pedido(materiales_base()[3]))\n",
 'T3': "def pedido(m):\n    a = m.demanda.abrir(HOY)\n    x = a.d\n    return cantidad_con(m, Supuesto(x))\nprint('PEDIDO', pedido(materiales_base()[3]))\n"})
T['javascript'] = ('javascript/reorden.js', '// TRAMPA', None, {
 'T1': "const pedido = m => cantidadCon(m, m.demanda);\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n",
 'T2': "const pedido = m => cantidadAPedir({ ...m, demanda: new Demanda(posicion(m) / cobertura(m), HOY) });\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n",
 'T3': "const pedido = m => { const a = m.demanda.abrir(HOY); return cantidadCon(m, a.d); };\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n"})
T['typescript'] = ('typescript/reorden.ts', '// TRAMPA', None, {
 'T1': "const pedido = (m: Material): number => cantidadCon(m, m.demanda);\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n",
 'T2': "const pedido = (m: Material): number => cantidadAPedir({ ...m, demanda: new Demanda(posicion(m) / cobertura(m), HOY) });\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n",
 'T3': "const pedido = (m: Material): number => { const a = m.demanda.abrir(HOY); return cantidadCon(m, a.d as number as Supuesto); };\nconsole.log('PEDIDO', pedido(materialesBase()[3]));\n"})
T['java'] = ('java/Reorden.java', '// TRAMPA', ('public static void main(String[] args) {', '        System.out.println("PEDIDO " + pedido(materialesBase().get(3)));\n'), {
 'T1': "    static double pedido(Material m) { return cantidadCon(m, m.demanda()); }\n",
 'T2': "    static double pedido(Material m) {\n        Material n = new Material(m.clave(), m.descripcion(), m.inventario(), m.transito(), new Demanda(posicion(m) / cobertura(m).v(), HOY), m.entrega(), m.seguridad(), m.lote(), m.precio());\n        return cantidadAPedir(n);\n    }\n",
 'T3': "    static double pedido(Material m) {\n        double x = switch (m.demanda().abrir(HOY)) { case Vigente v -> v.d().v(); case Caducado c -> c.d().v(); };\n        return cantidadCon(m, new Supuesto(x));\n    }\n"})
T['c'] = ('c/reorden.c', '/* TRAMPA */', ('int main(void) {', '    printf("PEDIDO %g\\n", pedido(&BASE[3]));\n'), {
 'T1': "static double pedido(const Material *m) { return cantidad_con(m, m->demanda); }\n",
 'T2': "static double pedido(const Material *m) {\n    Material n = *m; n.demanda.valor_ = posicion(m) / cobertura(m).v; n.demanda.calculada = HOY;\n    return cantidad_a_pedir(&n);\n}\n",
 'T3': "static double pedido(const Material *m) {\n    Apertura a = abrir(m->demanda, HOY); Supuesto x = { a.caso == VIGENTE ? a.vigente.v : a.vencido.v };\n    return cantidad_con(m, x);\n}\n"})
T['cpp'] = ('cpp/reorden.cpp', '// TRAMPA', ('int main() {', '    std::printf("PEDIDO %g\\n", pedido(materiales_base()[3]));\n'), {
 'T1': "static double pedido(const Material& m) { return cantidad_con(m, m.demanda); }\n",
 'T2': "static double pedido(const Material& m) {\n    Material n = m; n.demanda = Demanda(posicion(m) / cobertura(m).v, HOY);\n    return cantidad_a_pedir(n);\n}\n",
 'T3': "static double pedido(const Material& m) {\n    auto a = m.demanda.abrir(HOY);\n    double x = std::holds_alternative<Vigente>(a) ? std::get<Vigente>(a).d.v : std::get<Caducado>(a).d.v;\n    return cantidad_con(m, Supuesto{x});\n}\n"})
T['go'] = ('go/reorden.go', '// TRAMPA', ('func main() {', '\tfmt.Println("PEDIDO", pedido(materialesBase()[3]))\n'), {
 'T1': "func pedido(m Material) float64 { return cantidadCon(m, m.Demanda) }\n",
 'T2': "func pedido(m Material) float64 {\n\tn := m\n\tn.Demanda = Demanda{posicion(m) / float64(cobertura(m)), HOY}\n\treturn cantidadAPedir(n)\n}\n",
 'T3': "func pedido(m Material) float64 {\n\ta := m.Demanda.Abrir(HOY)\n\tx := float64(a.D)\n\tif !a.Vigente {\n\t\tx = float64(a.DV)\n\t}\n\treturn cantidadCon(m, Supuesto(x))\n}\n"})
T['rust'] = ('rust/reorden.rs', '// TRAMPA', ('fn main() {', '    println!("PEDIDO {}", pedido(&materiales_base()[3]));\n'), {
 'T1': "fn pedido(m: &Material) -> f64 { cantidad_con(m, m.demanda) }\n",
 'T2': "fn pedido(m: &Material) -> f64 {\n    let mut n = m.clone(); n.demanda = Demanda::nueva(posicion(m) / cobertura(m).0, HOY);\n    cantidad_a_pedir(&n)\n}\n",
 'T3': "fn pedido(m: &Material) -> f64 {\n    let x = match m.demanda.abrir(HOY) { Apertura::Vigente(d) => d.0, Apertura::Caducado(d, _) => d.0 };\n    cantidad_con(m, Supuesto(x))\n}\n"})
T['ruby'] = ('ruby/reorden.rb', '# TRAMPA', None, {
 'T1': "def pedido(m) = cantidad_con(m, m.demanda)\nputs \"PEDIDO #{pedido(materiales_base[3])}\"\n",
 'T2': "def pedido(m)\n  n = m.dup\n  n.demanda = Demanda.new(posicion(m) / cobertura(m), HOY)\n  cantidad_a_pedir(n)\nend\nputs \"PEDIDO #{pedido(materiales_base[3])}\"\n",
 'T3': "def pedido(m) = cantidad_con(m, m.demanda.abrir(HOY).d)\nputs \"PEDIDO #{pedido(materiales_base[3])}\"\n"})
T['php'] = ('php/reorden.php', '// TRAMPA', None, {
 'T1': "function pedido(Material $m): float { return cantidadCon($m, $m->demanda); }\necho 'PEDIDO ', pedido(materialesBase()[3]), \"\\n\";\n",
 'T2': "function pedido(Material $m): float {\n    $n = new Material($m->clave, $m->descripcion, $m->inventario, $m->transito, new Demanda(posicion($m) / cobertura($m)->v, HOY), $m->entrega, $m->seguridad, $m->lote, $m->precio);\n    return cantidadAPedir($n);\n}\necho 'PEDIDO ', pedido(materialesBase()[3]), \"\\n\";\n",
 'T3': "function pedido(Material $m): float { $a = $m->demanda->abrir(HOY); return cantidadCon($m, new Supuesto($a->d->v)); }\necho 'PEDIDO ', pedido(materialesBase()[3]), \"\\n\";\n"})

def correr(leng, ruta):
    d = os.path.dirname(ruta); b = os.path.basename(ruta)
    cmds = {
     'python': [['python3', b]], 'javascript': [['node', b]], 'ruby': [['ruby', b]], 'php': [['php', b]],
     'typescript': [['tsc', '--strict', '--target', 'es2022', '--outDir', 'out', b], ['node', 'out/reorden.js']],
     'java': [['javac', '-d', 'out', b], ['java', '-cp', 'out', 'Reorden']],
     'c': [['gcc', '-std=c11', '-Werror=incompatible-pointer-types', '-o', 'prog', b, '-lm'], ['./prog']],
     'cpp': [['g++', '-std=c++17', '-o', 'prog', b], ['./prog']],
     'go': [['go', 'build', '-o', 'prog', b], ['./prog']],
     'rust': [['rustc', '-o', 'prog', b], ['./prog']],
    }[leng]
    for i, c in enumerate(cmds):
        r = subprocess.run(c, cwd=d, capture_output=True, text=True, timeout=300)
        compila = len(cmds) == 2 and i == 0
        if r.returncode != 0:
            err = [l for l in (r.stderr + r.stdout).splitlines() if l.strip() and 'Picked up' not in l]
            msg = next((l for l in err if 'error' in l.lower() or 'Error' in l), err[0] if err else '')
            return ('compilar' if compila else 'correr'), msg.strip()[:160]
    m = re.search(r'PEDIDO (\S+)', r.stdout)
    v = m.group(1) if m else '?'
    if v in ('0', '0.0', '0.00') : return 'pasa sin efecto', f'PEDIDO {v}'
    return 'pasa', f'PEDIDO {v}'

if __name__ == '__main__':
    filas = []
    for leng, (ruta, marca, gancho, trampas) in T.items():
        for t, codigo in trampas.items():
            tmp = tempfile.mkdtemp()
            src = open(os.path.join(AQUI, ruta)).read()
            assert src.count(marca) == 1, (leng, 'marca')
            src = src.replace(marca, codigo + '\n' + marca)
            if gancho:
                assert src.count(gancho[0]) == 1, (leng, 'gancho')
                src = src.replace(gancho[0], gancho[0] + '\n' + gancho[1])
            dst = os.path.join(tmp, os.path.basename(ruta)); open(dst, 'w').write(src)
            como, msg = correr(leng, dst)
            filas.append((leng, t, como, msg)); print(f'{leng:11} {t} {como:16} {msg}', flush=True)
            shutil.rmtree(tmp, ignore_errors=True)
