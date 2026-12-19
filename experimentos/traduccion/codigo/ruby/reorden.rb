# Punto de reorden con demandas que vencen. Traducción a Ruby del módulo de Xyn. Datos inventados.
HOY = 355.0
SIN_DEMANDA = 999.0
DIAS_MAXIMO = 30.0
DIAS_VIGILAR = 7.0
VIGENCIA = 30.0

Vigente = Struct.new(:d)
Caducado = Struct.new(:d, :dias)

# La demanda solo se abre con abrir(hoy) o se lee a la vista con aunque_vencido.
class Demanda
  attr_reader :calculada

  def initialize(valor, calculada)
    @valor = valor.to_f
    @calculada = calculada.to_f
    freeze
  end

  def abrir(hoy)
    edad = hoy - @calculada
    edad <= VIGENCIA ? Vigente.new(@valor) : Caducado.new(@valor, edad)
  end

  def aunque_vencido = @valor
end

Material = Struct.new(:clave, :descripcion, :inventario, :transito, :demanda, :entrega, :seguridad, :lote, :precio)
Fila = Struct.new(:clave, :estado, :cobertura, :cantidad, :valor, :vencida)

def mat(c, d, inv, tr, dem, ent, seg, lote, pr, calc)
  Material.new(c, d, inv.to_f, tr.to_f, Demanda.new(dem, calc), ent.to_f, seg.to_f, lote.to_f, pr.to_f).freeze
end

def materiales_base
  [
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
  ]
end

def vencida(m) = m.demanda.abrir(HOY).is_a?(Caducado)
def posicion(m) = m.inventario + m.transito
def reorden_con(m, d) = d * (m.entrega + m.seguridad)

def estado_con(m, d)
  rop = reorden_con(m, d)
  return "Bien" if d.zero?
  return "Pedir ya" if posicion(m) <= rop
  return "Vigilar" if posicion(m) <= rop + d * DIAS_VIGILAR
  "Bien"
end

def redondear_a_lote(x, lote) = lote <= 0 ? x.ceil.to_f : (x / lote).ceil * lote

def cantidad_con(m, d)
  tope = reorden_con(m, d) + d * DIAS_MAXIMO
  estado_con(m, d) == "Pedir ya" ? redondear_a_lote(tope - posicion(m), m.lote) : 0.0
end

def cobertura(m)
  d = m.demanda.aunque_vencido
  d.zero? ? SIN_DEMANDA : posicion(m) / d
end

def estado_de(m)
  case (a = m.demanda.abrir(HOY))
  in Vigente then estado_con(m, a.d)
  in Caducado then "Revisar dato"
  end
end

def cantidad_a_pedir(m)
  case (a = m.demanda.abrir(HOY))
  in Vigente then cantidad_con(m, a.d)
  in Caducado then 0.0
  end
end

def fila_de(m)
  q = cantidad_a_pedir(m)
  Fila.new(m.clave, estado_de(m), cobertura(m), q, q * m.precio, vencida(m))
end

def revision(ms) = ms.sort_by { |m| [cobertura(m), m.clave] }.map { |m| fila_de(m) }

# TRAMPA

fs = revision(materiales_base)
fs.each do |f|
  puts format("%s|%s|%.2f|%.2f|%.2f|%s", f.clave, f.estado, f.cobertura, f.cantidad, f.valor, f.vencida ? "si" : "no")
end
cuenta = ->(e) { fs.count { |f| f.estado == e } }
puts format("pedir=%d vigilar=%d bien=%d revisar=%d valor_total=%.2f",
            cuenta["Pedir ya"], cuenta["Vigilar"], cuenta["Bien"], cuenta["Revisar dato"], fs.sum(&:valor))
