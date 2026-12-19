<?php
// Punto de reorden con demandas que vencen. Traducción a PHP del módulo de Xyn. Datos inventados.
declare(strict_types=1);

const HOY = 355.0, SIN_DEMANDA = 999.0, DIAS_MAXIMO = 30.0, DIAS_VIGILAR = 7.0, VIGENCIA = 30.0;

// Orígenes como clases: con tipos declarados, PHP rechaza al correr un número vencido donde se pide uno supuesto.
final class Supuesto { public function __construct(public readonly float $v) {} }
final class Vencido { public function __construct(public readonly float $v) {} }
final class Vigente { public function __construct(public readonly Supuesto $d) {} }
final class Caducado { public function __construct(public readonly Vencido $d, public readonly float $dias) {} }

// La demanda solo se abre con abrir() o se lee a la vista con aunqueVencido().
final class Demanda {
    public function __construct(private readonly float $valor, public readonly float $calculada) {}
    public function abrir(float $hoy): Vigente|Caducado {
        $edad = $hoy - $this->calculada;
        return $edad <= VIGENCIA ? new Vigente(new Supuesto($this->valor)) : new Caducado(new Vencido($this->valor), $edad);
    }
    public function aunqueVencido(): Vencido { return new Vencido($this->valor); }
}

final class Material {
    public function __construct(
        public readonly string $clave, public readonly string $descripcion, public readonly float $inventario,
        public readonly float $transito, public readonly Demanda $demanda, public readonly float $entrega,
        public readonly float $seguridad, public readonly float $lote, public readonly float $precio) {}
}
final class Fila {
    public function __construct(public readonly string $clave, public readonly string $estado, public readonly Vencido $cobertura,
        public readonly float $cantidad, public readonly float $valor, public readonly bool $vencida) {}
}

function mat(string $c, string $d, float $inv, float $tr, float $dem, float $ent, float $seg, float $lote, float $pr, float $calc): Material {
    return new Material($c, $d, $inv, $tr, new Demanda($dem, $calc), $ent, $seg, $lote, $pr);
}

/** @return Material[] */
function materialesBase(): array {
    return [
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
    ];
}

function vencida(Material $m): bool { return $m->demanda->abrir(HOY) instanceof Caducado; }
function posicion(Material $m): float { return $m->inventario + $m->transito; }
function reordenCon(Material $m, Supuesto $d): float { return $d->v * ($m->entrega + $m->seguridad); }
function estadoCon(Material $m, Supuesto $d): string {
    $rop = reordenCon($m, $d);
    if ($d->v == 0) return "Bien";
    if (posicion($m) <= $rop) return "Pedir ya";
    if (posicion($m) <= $rop + $d->v * DIAS_VIGILAR) return "Vigilar";
    return "Bien";
}
function redondearALote(float $x, float $lote): float { return $lote <= 0 ? ceil($x) : ceil($x / $lote) * $lote; }
function cantidadCon(Material $m, Supuesto $d): float {
    $tope = reordenCon($m, $d) + $d->v * DIAS_MAXIMO;
    return estadoCon($m, $d) === "Pedir ya" ? redondearALote($tope - posicion($m), $m->lote) : 0.0;
}
function cobertura(Material $m): Vencido {
    $d = $m->demanda->aunqueVencido()->v;
    return new Vencido($d == 0 ? SIN_DEMANDA : posicion($m) / $d);
}
function estadoDe(Material $m): string {
    $a = $m->demanda->abrir(HOY);
    return match (true) { $a instanceof Vigente => estadoCon($m, $a->d), default => "Revisar dato" };
}
function cantidadAPedir(Material $m): float {
    $a = $m->demanda->abrir(HOY);
    return match (true) { $a instanceof Vigente => cantidadCon($m, $a->d), default => 0.0 };
}
function filaDe(Material $m): Fila {
    $q = cantidadAPedir($m);
    return new Fila($m->clave, estadoDe($m), cobertura($m), $q, $q * $m->precio, vencida($m));
}
/** @param Material[] $ms @return Fila[] */
function revision(array $ms): array {
    usort($ms, fn(Material $a, Material $b) => [cobertura($a)->v, $a->clave] <=> [cobertura($b)->v, $b->clave]);
    return array_map('filaDe', $ms);
}

// TRAMPA

$fs = revision(materialesBase());
foreach ($fs as $f)
    printf("%s|%s|%.2f|%.2f|%.2f|%s\n", $f->clave, $f->estado, $f->cobertura->v, $f->cantidad, $f->valor, $f->vencida ? "si" : "no");
$cuenta = fn(string $e) => count(array_filter($fs, fn(Fila $f) => $f->estado === $e));
printf("pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f\n", $cuenta("Pedir ya"), $cuenta("Vigilar"), $cuenta("Bien"), $cuenta("Revisar dato"),
    array_sum(array_map(fn(Fila $f) => $f->valor, $fs)));
