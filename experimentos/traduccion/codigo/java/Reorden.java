// Punto de reorden con demandas que vencen. Traducción a Java del módulo de Xyn. Datos inventados.
import java.util.*;

public class Reorden {
    static final double HOY = 355, SIN_DEMANDA = 999, DIAS_MAXIMO = 30, DIAS_VIGILAR = 7, VIGENCIA = 30;

    // Orígenes como tipos: un número vencido no se puede pasar donde se pide uno supuesto.
    record Supuesto(double v) {}
    record Vencido(double v) {}
    sealed interface Apertura permits Vigente, Caducado {}
    record Vigente(Supuesto d) implements Apertura {}
    record Caducado(Vencido d, double dias) implements Apertura {}

    // La demanda solo se abre con abrir(hoy) o se lee a la vista con aunqueVencido().
    static final class Demanda {
        private final double valor;
        final double calculada;
        Demanda(double valor, double calculada) { this.valor = valor; this.calculada = calculada; }
        Apertura abrir(double hoy) {
            double edad = hoy - calculada;
            return edad <= VIGENCIA ? new Vigente(new Supuesto(valor)) : new Caducado(new Vencido(valor), edad);
        }
        Vencido aunqueVencido() { return new Vencido(valor); }
    }

    record Material(String clave, String descripcion, double inventario, double transito, Demanda demanda,
                    double entrega, double seguridad, double lote, double precio) {}
    record Fila(String clave, String estado, Vencido cobertura, double cantidad, double valor, boolean vencida) {}

    static Material mat(String c, String d, double inv, double tr, double dem, double ent, double seg, double lote, double precio, double calc) {
        return new Material(c, d, inv, tr, new Demanda(dem, calc), ent, seg, lote, precio);
    }

    static List<Material> materialesBase() {
        return List.of(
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
            mat("RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353));
    }

    static boolean vencida(Material m) { return m.demanda().abrir(HOY) instanceof Caducado; }
    static double posicion(Material m) { return m.inventario() + m.transito(); }
    static double reordenCon(Material m, Supuesto d) { return d.v() * (m.entrega() + m.seguridad()); }
    static String estadoCon(Material m, Supuesto d) {
        double rop = reordenCon(m, d);
        if (d.v() == 0) return "Bien";
        if (posicion(m) <= rop) return "Pedir ya";
        if (posicion(m) <= rop + d.v() * DIAS_VIGILAR) return "Vigilar";
        return "Bien";
    }
    static double redondearALote(double x, double lote) { return lote <= 0 ? Math.ceil(x) : Math.ceil(x / lote) * lote; }
    static double cantidadCon(Material m, Supuesto d) {
        double tope = reordenCon(m, d) + d.v() * DIAS_MAXIMO;
        return estadoCon(m, d).equals("Pedir ya") ? redondearALote(tope - posicion(m), m.lote()) : 0;
    }
    static Vencido cobertura(Material m) {
        double d = m.demanda().aunqueVencido().v();
        return new Vencido(d == 0 ? SIN_DEMANDA : posicion(m) / d);
    }
    static String estadoDe(Material m) {
        return switch (m.demanda().abrir(HOY)) {
            case Vigente v -> estadoCon(m, v.d());
            case Caducado c -> "Revisar dato";
        };
    }
    static double cantidadAPedir(Material m) {
        return switch (m.demanda().abrir(HOY)) {
            case Vigente v -> cantidadCon(m, v.d());
            case Caducado c -> 0;
        };
    }
    static Fila filaDe(Material m) {
        double q = cantidadAPedir(m);
        return new Fila(m.clave(), estadoDe(m), cobertura(m), q, q * m.precio(), vencida(m));
    }
    static List<Fila> revision(List<Material> ms) {
        return ms.stream()
            .sorted(Comparator.comparingDouble((Material m) -> cobertura(m).v()).thenComparing(Material::clave))
            .map(Reorden::filaDe).toList();
    }

    // TRAMPA

    public static void main(String[] args) {
        List<Fila> fs = revision(materialesBase());
        for (Fila f : fs)
            System.out.println(String.format(Locale.ROOT, "%s|%s|%.2f|%.2f|%.2f|%s", f.clave(), f.estado(), f.cobertura().v(), f.cantidad(), f.valor(), f.vencida() ? "si" : "no"));
        java.util.function.Function<String, Long> cuenta = e -> fs.stream().filter(f -> f.estado().equals(e)).count();
        System.out.println(String.format(Locale.ROOT, "pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f",
            cuenta.apply("Pedir ya"), cuenta.apply("Vigilar"), cuenta.apply("Bien"), cuenta.apply("Revisar dato"),
            fs.stream().mapToDouble(Fila::valor).sum()));
    }
}
