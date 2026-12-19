/* Punto de reorden con demandas que vencen. Traducción a C del módulo de Xyn. Datos inventados. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define HOY 355.0
#define SIN_DEMANDA 999.0
#define DIAS_MAXIMO 30.0
#define DIAS_VIGILAR 7.0
#define VIGENCIA 30.0

/* Orígenes como estructuras distintas: el compilador no deja pasar una por otra. */
typedef struct { double v; } Supuesto;
typedef struct { double v; } Vencido;
typedef enum { VIGENTE, CADUCADO } Caso;
typedef struct { Caso caso; Supuesto vigente; Vencido vencido; double dias; } Apertura;

/* La demanda solo se abre con abrir() o se lee a la vista con aunque_vencido(). */
typedef struct { double valor_; double calculada; } Demanda;

static Apertura abrir(Demanda dm, double hoy) {
    Apertura a; double edad = hoy - dm.calculada;
    memset(&a, 0, sizeof a);
    if (edad <= VIGENCIA) { a.caso = VIGENTE; a.vigente.v = dm.valor_; }
    else { a.caso = CADUCADO; a.vencido.v = dm.valor_; a.dias = edad; }
    return a;
}
static Vencido aunque_vencido(Demanda dm) { Vencido x = { dm.valor_ }; return x; }

typedef struct {
    const char *clave, *descripcion;
    double inventario, transito; Demanda demanda; double entrega, seguridad, lote, precio;
} Material;
typedef struct { const char *clave, *estado; Vencido cobertura; double cantidad, valor; int vencida; } Fila;

#define MAT(c, d, inv, tr, dem, ent, seg, lote, pr, calc) { c, d, inv, tr, { dem, calc }, ent, seg, lote, pr }
static const Material BASE[] = {
    MAT("RF-101", "Rodamiento 6205", 120, 0, 8, 10, 5, 50, 92, 350),
    MAT("RF-102", "Sello de flecha 45 mm", 40, 60, 6, 14, 4, 20, 61, 320),
    MAT("RF-103", "Filtro de aceite FX-10", 300, 0, 12, 7, 3, 24, 185, 355),
    MAT("RF-104", "Banda BD-22", 15, 0, 2, 20, 10, 10, 310, 300),
    MAT("RF-105", "Tornillo M12 x 40", 2000, 500, 150, 5, 2, 500, 4.2, 352),
    MAT("RF-106", "Grasa de litio EP2", 0, 0, 0, 12, 5, 6, 74, 340),
    MAT("RF-107", "Pintura epóxica gris", 18, 12, 3, 12, 3, 4, 410, 290),
    MAT("RF-108", "Empaque de cartón 40 x 30", 900, 0, 60, 5, 2, 100, 12.5, 349),
    MAT("RF-109", "Arandela plana 1/2", 3000, 0, 40, 7, 3, 1000, 0.6, 351),
    MAT("RF-110", "Cinta de empaque", 55, 30, 9, 5, 2, 12, 28, 330),
    MAT("RF-111", "Solera de acero 2 x 1/4", 70, 0, 4, 15, 5, 10, 55, 310),
    MAT("RF-112", "Tuerca M12", 400, 600, 100, 5, 2, 250, 1.8, 353),
};
#define N (sizeof BASE / sizeof BASE[0])

static int vencida(const Material *m) { return abrir(m->demanda, HOY).caso == CADUCADO; }
static double posicion(const Material *m) { return m->inventario + m->transito; }
static double reorden_con(const Material *m, Supuesto d) { return d.v * (m->entrega + m->seguridad); }
static const char *estado_con(const Material *m, Supuesto d) {
    double rop = reorden_con(m, d);
    if (d.v == 0) return "Bien";
    if (posicion(m) <= rop) return "Pedir ya";
    if (posicion(m) <= rop + d.v * DIAS_VIGILAR) return "Vigilar";
    return "Bien";
}
static double redondear_a_lote(double x, double lote) { return lote <= 0 ? ceil(x) : ceil(x / lote) * lote; }
static double cantidad_con(const Material *m, Supuesto d) {
    double tope = reorden_con(m, d) + d.v * DIAS_MAXIMO;
    return strcmp(estado_con(m, d), "Pedir ya") == 0 ? redondear_a_lote(tope - posicion(m), m->lote) : 0;
}
static Vencido cobertura(const Material *m) {
    double d = aunque_vencido(m->demanda).v; Vencido c = { d == 0 ? SIN_DEMANDA : posicion(m) / d }; return c;
}
static const char *estado_de(const Material *m) {
    Apertura a = abrir(m->demanda, HOY);
    return a.caso == VIGENTE ? estado_con(m, a.vigente) : "Revisar dato";
}
static double cantidad_a_pedir(const Material *m) {
    Apertura a = abrir(m->demanda, HOY);
    return a.caso == VIGENTE ? cantidad_con(m, a.vigente) : 0;
}
static Fila fila_de(const Material *m) {
    double q = cantidad_a_pedir(m); Fila f = { m->clave, estado_de(m), cobertura(m), q, q * m->precio, vencida(m) }; return f;
}
static int por_cobertura(const void *a, const void *b) {
    const Material *x = a, *y = b; double cx = cobertura(x).v, cy = cobertura(y).v;
    if (cx != cy) return cx < cy ? -1 : 1;
    return strcmp(x->clave, y->clave);
}

/* TRAMPA */

int main(void) {
    Material ms[N]; Fila fs[N]; double total = 0; int pedir = 0, vigilar = 0, bien = 0, revisar = 0;
    memcpy(ms, BASE, sizeof BASE);
    qsort(ms, N, sizeof ms[0], por_cobertura);
    for (size_t i = 0; i < N; i++) {
        Fila f = fs[i] = fila_de(&ms[i]);
        printf("%s|%s|%.2f|%.2f|%.2f|%s\n", f.clave, f.estado, f.cobertura.v, f.cantidad, f.valor, f.vencida ? "si" : "no");
        total += f.valor;
        pedir += !strcmp(f.estado, "Pedir ya"); vigilar += !strcmp(f.estado, "Vigilar");
        bien += !strcmp(f.estado, "Bien"); revisar += !strcmp(f.estado, "Revisar dato");
    }
    printf("pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f\n", pedir, vigilar, bien, revisar, total);
    return 0;
}
