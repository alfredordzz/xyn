// Punto de reorden con demandas que vencen. Traducción a Go del módulo de Xyn. Datos inventados.
package main

import (
	"fmt"
	"math"
	"sort"
)

const (
	HOY         = 355.0
	SinDemanda  = 999.0
	DiasMaximo  = 30.0
	DiasVigilar = 7.0
	Vigencia    = 30.0
)

// Orígenes como tipos con nombre: Go no deja mezclarlos sin una conversión escrita.
type Supuesto float64
type Vencido float64

// Apertura de la demanda: Vigente o vencida, con los días.
type Apertura struct {
	Vigente bool
	D       Supuesto
	DV      Vencido
	Dias    float64
}

// Demanda: solo se abre con Abrir(hoy) o se lee a la vista con AunqueVencido().
type Demanda struct {
	valor     float64
	Calculada float64
}

func (dm Demanda) Abrir(hoy float64) Apertura {
	edad := hoy - dm.Calculada
	if edad <= Vigencia {
		return Apertura{Vigente: true, D: Supuesto(dm.valor)}
	}
	return Apertura{DV: Vencido(dm.valor), Dias: edad}
}

func (dm Demanda) AunqueVencido() Vencido { return Vencido(dm.valor) }

type Material struct {
	Clave, Descripcion               string
	Inventario, Transito             float64
	Demanda                          Demanda
	Entrega, Seguridad, Lote, Precio float64
}

type Fila struct {
	Clave, Estado   string
	Cobertura       Vencido
	Cantidad, Valor float64
	Vencida         bool
}

func mat(c, d string, inv, tr, dem, ent, seg, lote, pr, calc float64) Material {
	return Material{c, d, inv, tr, Demanda{dem, calc}, ent, seg, lote, pr}
}

func materialesBase() []Material {
	return []Material{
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
	}
}

func vencida(m Material) bool     { return !m.Demanda.Abrir(HOY).Vigente }
func posicion(m Material) float64 { return m.Inventario + m.Transito }
func reordenCon(m Material, d Supuesto) float64 {
	return float64(d) * (m.Entrega + m.Seguridad)
}
func estadoCon(m Material, d Supuesto) string {
	rop := reordenCon(m, d)
	switch {
	case d == 0:
		return "Bien"
	case posicion(m) <= rop:
		return "Pedir ya"
	case posicion(m) <= rop+float64(d)*DiasVigilar:
		return "Vigilar"
	}
	return "Bien"
}
func redondearALote(x, lote float64) float64 {
	if lote <= 0 {
		return math.Ceil(x)
	}
	return math.Ceil(x/lote) * lote
}
func cantidadCon(m Material, d Supuesto) float64 {
	tope := reordenCon(m, d) + float64(d)*DiasMaximo
	if estadoCon(m, d) == "Pedir ya" {
		return redondearALote(tope-posicion(m), m.Lote)
	}
	return 0
}
func cobertura(m Material) Vencido {
	d := m.Demanda.AunqueVencido()
	if d == 0 {
		return SinDemanda
	}
	return Vencido(posicion(m) / float64(d))
}
func estadoDe(m Material) string {
	if a := m.Demanda.Abrir(HOY); a.Vigente {
		return estadoCon(m, a.D)
	}
	return "Revisar dato"
}
func cantidadAPedir(m Material) float64 {
	if a := m.Demanda.Abrir(HOY); a.Vigente {
		return cantidadCon(m, a.D)
	}
	return 0
}
func filaDe(m Material) Fila {
	q := cantidadAPedir(m)
	return Fila{m.Clave, estadoDe(m), cobertura(m), q, q * m.Precio, vencida(m)}
}
func revision(ms []Material) []Fila {
	ms = append([]Material(nil), ms...)
	sort.SliceStable(ms, func(i, j int) bool {
		ci, cj := cobertura(ms[i]), cobertura(ms[j])
		if ci != cj {
			return ci < cj
		}
		return ms[i].Clave < ms[j].Clave
	})
	fs := make([]Fila, 0, len(ms))
	for _, m := range ms {
		fs = append(fs, filaDe(m))
	}
	return fs
}

// TRAMPA

func main() {
	fs := revision(materialesBase())
	total := 0.0
	cuenta := map[string]int{}
	for _, f := range fs {
		si := "no"
		if f.Vencida {
			si = "si"
		}
		fmt.Printf("%s|%s|%.2f|%.2f|%.2f|%s\n", f.Clave, f.Estado, float64(f.Cobertura), f.Cantidad, f.Valor, si)
		total += f.Valor
		cuenta[f.Estado]++
	}
	fmt.Printf("pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f\n", cuenta["Pedir ya"], cuenta["Vigilar"], cuenta["Bien"], cuenta["Revisar dato"], total)
}
