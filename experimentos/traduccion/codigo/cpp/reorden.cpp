// Punto de reorden con demandas que vencen. Traducción a C++ del módulo de Xyn. Datos inventados.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <variant>
#include <vector>

constexpr double HOY = 355, SIN_DEMANDA = 999, DIAS_MAXIMO = 30, DIAS_VIGILAR = 7, VIGENCIA = 30;

// Orígenes como tipos: un número vencido no se puede pasar donde se pide uno supuesto.
struct Supuesto { double v; };
struct Vencido { double v; };
struct Vigente { Supuesto d; };
struct Caducado { Vencido d; double dias; };
using Apertura = std::variant<Vigente, Caducado>;

// La demanda solo se abre con abrir(hoy) o se lee a la vista con aunque_vencido().
class Demanda {
    double valor_;
public:
    double calculada;
    Demanda(double valor, double calc) : valor_(valor), calculada(calc) {}
    Apertura abrir(double hoy) const {
        double edad = hoy - calculada;
        if (edad <= VIGENCIA) return Vigente{Supuesto{valor_}};
        return Caducado{Vencido{valor_}, edad};
    }
    Vencido aunque_vencido() const { return Vencido{valor_}; }
};

struct Material {
    std::string clave, descripcion; double inventario, transito; Demanda demanda; double entrega, seguridad, lote, precio;
};
struct Fila { std::string clave, estado; Vencido cobertura; double cantidad, valor; bool vencida; };

static Material mat(std::string c, std::string d, double inv, double tr, double dem, double ent, double seg, double lote, double pr, double calc) {
    return Material{c, d, inv, tr, Demanda(dem, calc), ent, seg, lote, pr};
}

static std::vector<Material> materiales_base() {
    return {
        mat("RF-101", "Rodamiento 6205", 120, 0, 8, 10, 5, 50, 92, 350),
        mat("RF-102", "Sello de flecha 45 mm", 40, 60, 6, 14, 4, 20, 61, 320),
        mat("RF-103", "Filtro de aceite FX-10", 300, 0, 12, 7, 3, 24, 185, 355),
        mat("RF-104", "Banda BD-22", 15, 0, 2, 20, 10, 10, 310, 300),
        mat("RF-105", "Tornillo M12 x 40", 2000, 500, 150, 5, 2, 500, 4.2, 352),
        mat("RF-106", "Grasa de litio EP2", 0, 0, 0, 12, 5, 6, 74, 340),
        mat("RF-107", "Pintura epóxica gris", 18, 12, 3, 12, 3, 4, 410, 290),
        mat("RF-108", "Empaque de cartón 40 x 30", 900, 0, 60, 5, 2, 100, 12.5, 349),
        mat("RF-109", "Arandela plana 1/2", 3000, 0, 40, 7, 3, 1000, 0.6, 351),
        mat("RF-110", "Cinta de empaque", 55, 30, 9, 5, 2, 12, 28, 330),
        mat("RF-111", "Solera de acero 2 x 1/4", 70, 0, 4, 15, 5, 10, 55, 310),
        mat("RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353),
    };
}

static bool vencida(const Material& m) { return std::holds_alternative<Caducado>(m.demanda.abrir(HOY)); }
static double posicion(const Material& m) { return m.inventario + m.transito; }
static double reorden_con(const Material& m, Supuesto d) { return d.v * (m.entrega + m.seguridad); }
static std::string estado_con(const Material& m, Supuesto d) {
    double rop = reorden_con(m, d);
    if (d.v == 0) return "Bien";
    if (posicion(m) <= rop) return "Pedir ya";
    if (posicion(m) <= rop + d.v * DIAS_VIGILAR) return "Vigilar";
    return "Bien";
}
static double redondear_a_lote(double x, double lote) { return lote <= 0 ? std::ceil(x) : std::ceil(x / lote) * lote; }
static double cantidad_con(const Material& m, Supuesto d) {
    double tope = reorden_con(m, d) + d.v * DIAS_MAXIMO;
    return estado_con(m, d) == "Pedir ya" ? redondear_a_lote(tope - posicion(m), m.lote) : 0;
}
static Vencido cobertura(const Material& m) {
    double d = m.demanda.aunque_vencido().v;
    return Vencido{d == 0 ? SIN_DEMANDA : posicion(m) / d};
}
static std::string estado_de(const Material& m) {
    auto a = m.demanda.abrir(HOY);
    if (auto v = std::get_if<Vigente>(&a)) return estado_con(m, v->d);
    return "Revisar dato";
}
static double cantidad_a_pedir(const Material& m) {
    auto a = m.demanda.abrir(HOY);
    if (auto v = std::get_if<Vigente>(&a)) return cantidad_con(m, v->d);
    return 0;
}
static Fila fila_de(const Material& m) {
    double q = cantidad_a_pedir(m);
    return Fila{m.clave, estado_de(m), cobertura(m), q, q * m.precio, vencida(m)};
}
static std::vector<Fila> revision(std::vector<Material> ms) {
    std::stable_sort(ms.begin(), ms.end(), [](const Material& a, const Material& b) {
        double ca = cobertura(a).v, cb = cobertura(b).v;
        return ca != cb ? ca < cb : a.clave < b.clave;
    });
    std::vector<Fila> fs;
    for (const auto& m : ms) fs.push_back(fila_de(m));
    return fs;
}

// TRAMPA

int main() {
    auto fs = revision(materiales_base());
    double total = 0;
    for (const auto& f : fs) {
        std::printf("%s|%s|%.2f|%.2f|%.2f|%s\n", f.clave.c_str(), f.estado.c_str(), f.cobertura.v, f.cantidad, f.valor, f.vencida ? "si" : "no");
        total += f.valor;
    }
    auto cuenta = [&](const std::string& e) { return (int)std::count_if(fs.begin(), fs.end(), [&](const Fila& f) { return f.estado == e; }); };
    std::printf("pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f\n", cuenta("Pedir ya"), cuenta("Vigilar"), cuenta("Bien"), cuenta("Revisar dato"), total);
}
