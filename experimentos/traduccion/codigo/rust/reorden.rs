// Punto de reorden con demandas que vencen. Traducción a Rust del módulo de Xyn. Datos inventados.
const HOY: f64 = 355.0;
const SIN_DEMANDA: f64 = 999.0;
const DIAS_MAXIMO: f64 = 30.0;
const DIAS_VIGILAR: f64 = 7.0;
const VIGENCIA: f64 = 30.0;

// Orígenes como tipos: un número vencido no se puede pasar donde se pide uno supuesto.
#[derive(Clone, Copy)]
struct Supuesto(f64);
#[derive(Clone, Copy)]
struct Vencido(f64);

enum Apertura {
    Vigente(Supuesto),
    Caducado(Vencido, f64),
}

// La demanda solo se abre con abrir(hoy) o se lee a la vista con aunque_vencido().
mod demanda {
    #[derive(Clone, Copy)]
    pub struct Demanda {
        valor: f64,
        pub calculada: f64,
    }
    impl Demanda {
        pub fn nueva(valor: f64, calculada: f64) -> Self { Demanda { valor, calculada } }
        pub fn abrir(&self, hoy: f64) -> super::Apertura {
            let edad = hoy - self.calculada;
            if edad <= super::VIGENCIA { super::Apertura::Vigente(super::Supuesto(self.valor)) }
            else { super::Apertura::Caducado(super::Vencido(self.valor), edad) }
        }
        pub fn aunque_vencido(&self) -> super::Vencido { super::Vencido(self.valor) }
    }
}
use demanda::Demanda;

#[derive(Clone)]
struct Material {
    clave: &'static str, descripcion: &'static str, inventario: f64, transito: f64, demanda: Demanda,
    entrega: f64, seguridad: f64, lote: f64, precio: f64,
}
struct Fila { clave: &'static str, estado: &'static str, cobertura: Vencido, cantidad: f64, valor: f64, vencida: bool }

fn mat(c: &'static str, d: &'static str, inv: f64, tr: f64, dem: f64, ent: f64, seg: f64, lote: f64, pr: f64, calc: f64) -> Material {
    Material { clave: c, descripcion: d, inventario: inv, transito: tr, demanda: Demanda::nueva(dem, calc), entrega: ent, seguridad: seg, lote, precio: pr }
}

fn materiales_base() -> Vec<Material> {
    vec![
        mat("RF-101", "Rodamiento 6205", 120.0, 0.0, 8.0, 10.0, 5.0, 50.0, 92.0, 350.0),
        mat("RF-102", "Sello de flecha 45 mm", 40.0, 60.0, 6.0, 14.0, 4.0, 20.0, 61.0, 320.0),
        mat("RF-103", "Filtro de aceite FX-10", 300.0, 0.0, 12.0, 7.0, 3.0, 24.0, 185.0, 355.0),
        mat("RF-104", "Banda BD-22", 15.0, 0.0, 2.0, 20.0, 10.0, 10.0, 310.0, 300.0),
        mat("RF-105", "Tornillo M12 x 40", 2000.0, 500.0, 150.0, 5.0, 2.0, 500.0, 4.2, 352.0),
        mat("RF-106", "Grasa de litio EP2", 0.0, 0.0, 0.0, 12.0, 5.0, 6.0, 74.0, 340.0),
        mat("RF-107", "Pintura epóxica gris", 18.0, 12.0, 3.0, 12.0, 3.0, 4.0, 410.0, 290.0),
        mat("RF-108", "Empaque de cartón 40 x 30", 900.0, 0.0, 60.0, 5.0, 2.0, 100.0, 12.5, 349.0),
        mat("RF-109", "Arandela plana 1/2", 3000.0, 0.0, 40.0, 7.0, 3.0, 1000.0, 0.6, 351.0),
        mat("RF-110", "Cinta de empaque", 55.0, 30.0, 9.0, 5.0, 2.0, 12.0, 28.0, 330.0),
        mat("RF-111", "Solera de acero 2 x 1/4", 70.0, 0.0, 4.0, 15.0, 5.0, 10.0, 55.0, 310.0),
        mat("RF-112", "Tuerca M12", 400.0, 600.0, 100.0, 5.0, 2.0, 250.0, 1.8, 353.0),
    ]
}

fn vencida(m: &Material) -> bool { matches!(m.demanda.abrir(HOY), Apertura::Caducado(..)) }
fn posicion(m: &Material) -> f64 { m.inventario + m.transito }
fn reorden_con(m: &Material, d: Supuesto) -> f64 { d.0 * (m.entrega + m.seguridad) }
fn estado_con(m: &Material, d: Supuesto) -> &'static str {
    let rop = reorden_con(m, d);
    if d.0 == 0.0 { "Bien" }
    else if posicion(m) <= rop { "Pedir ya" }
    else if posicion(m) <= rop + d.0 * DIAS_VIGILAR { "Vigilar" }
    else { "Bien" }
}
fn redondear_a_lote(x: f64, lote: f64) -> f64 { if lote <= 0.0 { x.ceil() } else { (x / lote).ceil() * lote } }
fn cantidad_con(m: &Material, d: Supuesto) -> f64 {
    let tope = reorden_con(m, d) + d.0 * DIAS_MAXIMO;
    if estado_con(m, d) == "Pedir ya" { redondear_a_lote(tope - posicion(m), m.lote) } else { 0.0 }
}
fn cobertura(m: &Material) -> Vencido {
    let d = m.demanda.aunque_vencido().0;
    Vencido(if d == 0.0 { SIN_DEMANDA } else { posicion(m) / d })
}
fn estado_de(m: &Material) -> &'static str {
    match m.demanda.abrir(HOY) {
        Apertura::Vigente(d) => estado_con(m, d),
        Apertura::Caducado(_, _) => "Revisar dato",
    }
}
fn cantidad_a_pedir(m: &Material) -> f64 {
    match m.demanda.abrir(HOY) {
        Apertura::Vigente(d) => cantidad_con(m, d),
        Apertura::Caducado(_, _) => 0.0,
    }
}
fn fila_de(m: &Material) -> Fila {
    let q = cantidad_a_pedir(m);
    Fila { clave: m.clave, estado: estado_de(m), cobertura: cobertura(m), cantidad: q, valor: q * m.precio, vencida: vencida(m) }
}
fn revision(ms: &[Material]) -> Vec<Fila> {
    let mut ms = ms.to_vec();
    ms.sort_by(|a, b| cobertura(a).0.partial_cmp(&cobertura(b).0).unwrap().then(a.clave.cmp(b.clave)));
    ms.iter().map(fila_de).collect()
}

// TRAMPA

fn main() {
    let ms = materiales_base();
    let _ = ms[0].descripcion;
    let fs = revision(&ms);
    for f in &fs {
        println!("{}|{}|{:.2}|{:.2}|{:.2}|{}", f.clave, f.estado, f.cobertura.0, f.cantidad, f.valor, if f.vencida { "si" } else { "no" });
    }
    let cuenta = |e: &str| fs.iter().filter(|f| f.estado == e).count();
    let total: f64 = fs.iter().map(|f| f.valor).sum();
    println!("pedir={} vigilar={} bien={} revisar={} valor_total={:.2}", cuenta("Pedir ya"), cuenta("Vigilar"), cuenta("Bien"), cuenta("Revisar dato"), total);
}
