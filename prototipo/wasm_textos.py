"""Las funciones de textos del módulo de WebAssembly (edición 9.55), escritas en WAT.

Un texto es un bloque: cuántas unidades UTF-16 tiene, en los primeros 8 bytes, y después 2 bytes
por unidad, hasta completar un múltiplo de 8.

`$__texto` escribe un número como String(x) en JavaScript. Los dígitos salen con aritmética exacta
sobre enteros grandes (Burger y Dybvig, 1996): x = r / s, y m+ y m- son la mitad de la distancia a
los números vecinos; se sacan dígitos hasta que lo escrito ya no se confunde con ningún vecino.
"""

LIMBOS = 40                 # 1,280 bits: el número más chico pide 1,081
R, S, MP, MM, T, DIG = 16, 176, 336, 496, 656, 816   # los cinco enteros grandes y los dígitos


BIGNUM = f'''
  (func $__gcero (param $p i32) (local $i i32)
    (loop $m (i64.store (i32.add (local.get $p) (local.get $i)) (i64.const 0))
      (local.set $i (i32.add (local.get $i) (i32.const 8))) (br_if $m (i32.lt_u (local.get $i) (i32.const {4 * LIMBOS})))))
  (func $__gpor (param $p i32) (param $k i64) (local $i i32) (local $c i64)
    (loop $m
      (local.set $c (i64.add (i64.mul (i64.load32_u (i32.add (local.get $p) (local.get $i))) (local.get $k)) (local.get $c)))
      (i64.store32 (i32.add (local.get $p) (local.get $i)) (local.get $c))
      (local.set $c (i64.shr_u (local.get $c) (i64.const 32)))
      (local.set $i (i32.add (local.get $i) (i32.const 4))) (br_if $m (i32.lt_u (local.get $i) (i32.const {4 * LIMBOS})))))
  (func $__gpor2 (param $p i32) (param $n i32)
    (block $f (loop $m (br_if $f (i32.lt_s (local.get $n) (i32.const 31)))
      (call $__gpor (local.get $p) (i64.const 0x80000000)) (local.set $n (i32.sub (local.get $n) (i32.const 31))) (br $m)))
    (call $__gpor (local.get $p) (i64.shl (i64.const 1) (i64.extend_i32_u (local.get $n)))))
  (func $__gpor10 (param $p i32) (param $n i32)
    (block $f (loop $m (br_if $f (i32.lt_s (local.get $n) (i32.const 9)))
      (call $__gpor (local.get $p) (i64.const 1000000000)) (local.set $n (i32.sub (local.get $n) (i32.const 9))) (br $m)))
    (block $f (loop $m (br_if $f (i32.lt_s (local.get $n) (i32.const 1)))
      (call $__gpor (local.get $p) (i64.const 10)) (local.set $n (i32.sub (local.get $n) (i32.const 1))) (br $m))))
  (func $__gorden (param $a i32) (param $b i32) (result i32) (local $i i32) (local $x i32) (local $y i32)
    (local.set $i (i32.const {4 * LIMBOS}))
    (loop $m (local.set $i (i32.sub (local.get $i) (i32.const 4)))
      (local.set $x (i32.load (i32.add (local.get $a) (local.get $i)))) (local.set $y (i32.load (i32.add (local.get $b) (local.get $i))))
      (if (i32.ne (local.get $x) (local.get $y))
        (then (return (select (i32.const -1) (i32.const 1) (i32.lt_u (local.get $x) (local.get $y))))))
      (br_if $m (local.get $i)))
    (i32.const 0))
  (func $__gmenos (param $a i32) (param $b i32) (local $i i32) (local $c i64)
    (loop $m
      (local.set $c (i64.add (i64.sub (i64.load32_u (i32.add (local.get $a) (local.get $i))) (i64.load32_u (i32.add (local.get $b) (local.get $i)))) (local.get $c)))
      (i64.store32 (i32.add (local.get $a) (local.get $i)) (local.get $c))
      (local.set $c (i64.shr_s (local.get $c) (i64.const 32)))
      (local.set $i (i32.add (local.get $i) (i32.const 4))) (br_if $m (i32.lt_u (local.get $i) (i32.const {4 * LIMBOS})))))
  (func $__gsuma (param $t i32) (param $a i32) (param $b i32) (local $i i32) (local $c i64)
    (loop $m
      (local.set $c (i64.add (i64.add (i64.load32_u (i32.add (local.get $a) (local.get $i))) (i64.load32_u (i32.add (local.get $b) (local.get $i)))) (local.get $c)))
      (i64.store32 (i32.add (local.get $t) (local.get $i)) (local.get $c))
      (local.set $c (i64.shr_u (local.get $c) (i64.const 32)))
      (local.set $i (i32.add (local.get $i) (i32.const 4))) (br_if $m (i32.lt_u (local.get $i) (i32.const {4 * LIMBOS})))))
  (global $__nd (mut i32) (i32.const 0))
  (func $__digito (param $d i32) (i32.store8 offset={DIG} (global.get $__nd) (local.get $d)) (global.set $__nd (i32.add (global.get $__nd) (i32.const 1))))
  ;; deja los dígitos de x > 0 en {DIG} y cuántos en $__nd; da el lugar del punto: 0.d1d2... por 10 a la k
  (func $__digitos (param $x f64) (result i32)
    (local $f i64) (local $e i32) (local $k i32) (local $par i32) (local $frontera i32) (local $d i32) (local $bajo i32) (local $alto i32) (local $c i32)
    (local.set $f (i64.and (i64.reinterpret_f64 (local.get $x)) (i64.const 0xfffffffffffff)))
    (local.set $e (i32.wrap_i64 (i64.and (i64.shr_u (i64.reinterpret_f64 (local.get $x)) (i64.const 52)) (i64.const 0x7ff))))
    ;; una potencia de 2 tiene al vecino de abajo a la mitad de distancia
    (local.set $frontera (i32.and (i64.eqz (local.get $f)) (i32.gt_u (local.get $e) (i32.const 1))))
    (if (local.get $e)
      (then (local.set $f (i64.or (local.get $f) (i64.const 0x10000000000000))) (local.set $e (i32.sub (local.get $e) (i32.const 1075))))
      (else (local.set $e (i32.const -1074))))
    (local.set $par (i64.eqz (i64.and (local.get $f) (i64.const 1))))
    (call $__gcero (i32.const {R})) (call $__gcero (i32.const {S})) (call $__gcero (i32.const {MP})) (call $__gcero (i32.const {MM}))
    (i64.store (i32.const {R}) (local.get $f)) (i64.store (i32.const {S}) (i64.const 1))
    (i64.store (i32.const {MP}) (i64.const 1)) (i64.store (i32.const {MM}) (i64.const 1))
    (call $__gpor2 (i32.const {R}) (i32.add (i32.const 1) (local.get $frontera)))
    (call $__gpor2 (i32.const {S}) (i32.add (i32.const 1) (local.get $frontera)))
    (call $__gpor2 (i32.const {MP}) (local.get $frontera))
    (if (i32.ge_s (local.get $e) (i32.const 0))
      (then (call $__gpor2 (i32.const {R}) (local.get $e)) (call $__gpor2 (i32.const {MP}) (local.get $e)) (call $__gpor2 (i32.const {MM}) (local.get $e)))
      (else (call $__gpor2 (i32.const {S}) (i32.sub (i32.const 0) (local.get $e)))))
    ;; k por estimación: puede quedar uno abajo, nunca arriba
    (local.set $k (i32.trunc_f64_s (f64.ceil (f64.sub (f64.mul
      (f64.convert_i32_s (i32.add (local.get $e) (i32.sub (i32.const 63) (i32.wrap_i64 (i64.clz (local.get $f)))))) (f64.const 0.30102999566398114)) (f64.const 1e-10)))))
    (if (i32.ge_s (local.get $k) (i32.const 0))
      (then (call $__gpor10 (i32.const {S}) (local.get $k)))
      (else (local.set $d (i32.sub (i32.const 0) (local.get $k)))
        (call $__gpor10 (i32.const {R}) (local.get $d)) (call $__gpor10 (i32.const {MP}) (local.get $d)) (call $__gpor10 (i32.const {MM}) (local.get $d))))
    (call $__gsuma (i32.const {T}) (i32.const {R}) (i32.const {MP}))
    (if (i32.ge_s (i32.add (call $__gorden (i32.const {T}) (i32.const {S})) (local.get $par)) (i32.const 1))
      (then (local.set $k (i32.add (local.get $k) (i32.const 1))))
      (else (call $__gpor (i32.const {R}) (i64.const 10)) (call $__gpor (i32.const {MP}) (i64.const 10)) (call $__gpor (i32.const {MM}) (i64.const 10))))
    (global.set $__nd (i32.const 0))
    (loop $otro
      (local.set $d (i32.const 0))
      (block $f1 (loop $m (br_if $f1 (i32.lt_s (call $__gorden (i32.const {R}) (i32.const {S})) (i32.const 0)))
        (call $__gmenos (i32.const {R}) (i32.const {S})) (local.set $d (i32.add (local.get $d) (i32.const 1))) (br $m)))
      (local.set $bajo (i32.lt_s (call $__gorden (i32.const {R}) (i32.const {MM})) (local.get $par)))
      (call $__gsuma (i32.const {T}) (i32.const {R}) (i32.const {MP}))
      (local.set $alto (i32.ge_s (i32.add (call $__gorden (i32.const {T}) (i32.const {S})) (local.get $par)) (i32.const 1)))
      (if (i32.eqz (i32.or (local.get $bajo) (local.get $alto)))
        (then (call $__digito (local.get $d))
          (call $__gpor (i32.const {R}) (i64.const 10)) (call $__gpor (i32.const {MP}) (i64.const 10)) (call $__gpor (i32.const {MM}) (i64.const 10))
          (br $otro))))
    (if (local.get $alto)
      (then (if (local.get $bajo)
        ;; los dos sirven: el más cercano; a la mitad, el par
        (then (call $__gpor (i32.const {R}) (i64.const 2)) (local.set $c (call $__gorden (i32.const {R}) (i32.const {S})))
          (if (i32.or (i32.gt_s (local.get $c) (i32.const 0)) (i32.and (i32.eqz (local.get $c)) (i32.and (local.get $d) (i32.const 1))))
            (then (local.set $d (i32.add (local.get $d) (i32.const 1))))))
        (else (local.set $d (i32.add (local.get $d) (i32.const 1)))))))
    (call $__digito (local.get $d))
    (local.get $k))
  (func $__pon (param $p i32) (param $c i32)
    (i32.store16 offset=8 (i32.add (local.get $p) (i32.shl (i32.load (local.get $p)) (i32.const 1))) (local.get $c))
    (i32.store (local.get $p) (i32.add (i32.load (local.get $p)) (i32.const 1))))
  (func $__pondig (param $p i32) (param $i i32) (param $n i32)
    ;; los dígitos i..n; donde ya no hay, ceros
    (block $f (loop $m (br_if $f (i32.ge_s (local.get $i) (local.get $n)))
      (call $__pon (local.get $p) (if (result i32) (i32.lt_s (local.get $i) (global.get $__nd)) (then (i32.add (i32.const 48) (i32.load8_u offset={DIG} (local.get $i)))) (else (i32.const 48))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m))))
  (func $__texto (param $x f64) (result i32) (local $p i32) (local $k i32) (local $n i32)
    (if (f64.ne (local.get $x) (local.get $x)) (then (return @NaN@)))
    (if (f64.eq (local.get $x) (f64.const 0)) (then (return @0@)))
    (if (f64.eq (local.get $x) (f64.const inf)) (then (return @Infinity@)))
    (if (f64.eq (local.get $x) (f64.const -inf)) (then (return @-Infinity@)))
    (local.set $p (call $__nuevo (i32.const 72))) (i64.store (local.get $p) (i64.const 0))
    (if (f64.lt (local.get $x) (f64.const 0)) (then (call $__pon (local.get $p) (i32.const 45)) (local.set $x (f64.neg (local.get $x)))))
    (local.set $k (call $__digitos (local.get $x)))
    (local.set $n (global.get $__nd))
    (if (i32.and (i32.gt_s (local.get $k) (i32.const 0)) (i32.le_s (local.get $k) (i32.const 21)))
      (then (call $__pondig (local.get $p) (i32.const 0) (local.get $k))
        (if (i32.gt_s (local.get $n) (local.get $k))
          (then (call $__pon (local.get $p) (i32.const 46)) (call $__pondig (local.get $p) (local.get $k) (local.get $n)))))
      (else (if (i32.and (i32.le_s (local.get $k) (i32.const 0)) (i32.gt_s (local.get $k) (i32.const -6)))
        (then (call $__pon (local.get $p) (i32.const 48)) (call $__pon (local.get $p) (i32.const 46))
          (block $f (loop $m (br_if $f (i32.ge_s (local.get $k) (i32.const 0)))
            (call $__pon (local.get $p) (i32.const 48)) (local.set $k (i32.add (local.get $k) (i32.const 1))) (br $m)))
          (call $__pondig (local.get $p) (i32.const 0) (local.get $n)))
        (else (call $__pondig (local.get $p) (i32.const 0) (i32.const 1))
          (if (i32.gt_s (local.get $n) (i32.const 1))
            (then (call $__pon (local.get $p) (i32.const 46)) (call $__pondig (local.get $p) (i32.const 1) (local.get $n))))
          (call $__pon (local.get $p) (i32.const 101))
          (local.set $k (i32.sub (local.get $k) (i32.const 1)))
          (call $__pon (local.get $p) (select (i32.const 45) (i32.const 43) (i32.lt_s (local.get $k) (i32.const 0))))
          (if (i32.lt_s (local.get $k) (i32.const 0)) (then (local.set $k (i32.sub (i32.const 0) (local.get $k)))))
          (if (i32.ge_s (local.get $k) (i32.const 100)) (then (call $__pon (local.get $p) (i32.add (i32.const 48) (i32.div_u (local.get $k) (i32.const 100))))))
          (if (i32.ge_s (local.get $k) (i32.const 10)) (then (call $__pon (local.get $p) (i32.add (i32.const 48) (i32.rem_u (i32.div_u (local.get $k) (i32.const 10)) (i32.const 10))))))
          (call $__pon (local.get $p) (i32.add (i32.const 48) (i32.rem_u (local.get $k) (i32.const 10))))))))
    (global.set $__hp (i32.add (local.get $p) (call $__mide (i32.load (local.get $p)))))
    (local.get $p))
'''

TEXTOS = '''
  ;; cuántos bytes ocupa un texto de n unidades
  (func $__mide (param $n i32) (result i32) (i32.add (i32.const 8) (i32.and (i32.add (i32.shl (local.get $n) (i32.const 1)) (i32.const 7)) (i32.const -8))))
  (func $__tnuevo (param $n i32) (result i32) (local $p i32)
    (if (i32.gt_u (local.get $n) (i32.const 0x1FFFFFFF)) (then (unreachable)))
    (local.set $p (call $__nuevo (call $__mide (local.get $n)))) (i64.store (local.get $p) (i64.extend_i32_u (local.get $n))) (local.get $p))
  (func $__u (param $t i32) (param $i i32) (result i32) (i32.load16_u offset=8 (i32.add (local.get $t) (i32.shl (local.get $i) (i32.const 1)))))
  ;; copia n unidades de t (desde i) a r (desde j)
  (func $__tcopia (param $r i32) (param $j i32) (param $t i32) (param $i i32) (param $n i32)
    (block $f (loop $m (br_if $f (i32.eqz (local.get $n)))
      (i32.store16 offset=8 (i32.add (local.get $r) (i32.shl (local.get $j) (i32.const 1))) (call $__u (local.get $t) (local.get $i)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (local.set $j (i32.add (local.get $j) (i32.const 1)))
      (local.set $n (i32.sub (local.get $n) (i32.const 1))) (br $m))))
  (func $__pegar (param $a i32) (param $b i32) (result i32) (local $r i32) (local $n i32)
    (local.set $n (i32.load (local.get $a)))
    (local.set $r (call $__tnuevo (i32.add (local.get $n) (i32.load (local.get $b)))))
    (call $__tcopia (local.get $r) (i32.const 0) (local.get $a) (i32.const 0) (local.get $n))
    (call $__tcopia (local.get $r) (local.get $n) (local.get $b) (i32.const 0) (i32.load (local.get $b)))
    (local.get $r))
  ;; si b está en a justo en el lugar i
  (func $__esta (param $a i32) (param $i i32) (param $b i32) (result i32) (local $j i32) (local $n i32)
    (local.set $n (i32.load (local.get $b)))
    (if (i32.gt_u (i32.add (local.get $i) (local.get $n)) (i32.load (local.get $a))) (then (return (i32.const 0))))
    (block $f (loop $m (br_if $f (i32.ge_u (local.get $j) (local.get $n)))
      (if (i32.ne (call $__u (local.get $a) (i32.add (local.get $i) (local.get $j))) (call $__u (local.get $b) (local.get $j))) (then (return (i32.const 0))))
      (local.set $j (i32.add (local.get $j) (i32.const 1))) (br $m)))
    (i32.const 1))
  (func $__eq_Texto (param $a i32) (param $b i32) (result i32)
    (if (i32.eq (local.get $a) (local.get $b)) (then (return (i32.const 1))))
    (if (i32.ne (i32.load (local.get $a)) (i32.load (local.get $b))) (then (return (i32.const 0))))
    (call $__esta (local.get $a) (i32.const 0) (local.get $b)))
  (func $__empieza_con (param $a i32) (param $b i32) (result i32) (call $__esta (local.get $a) (i32.const 0) (local.get $b)))
  (func $__termina_con (param $a i32) (param $b i32) (result i32)
    (if (i32.gt_u (i32.load (local.get $b)) (i32.load (local.get $a))) (then (return (i32.const 0))))
    (call $__esta (local.get $a) (i32.sub (i32.load (local.get $a)) (i32.load (local.get $b))) (local.get $b)))
  (func $__incluye (param $a i32) (param $b i32) (result i32) (local $i i32)
    (loop $m (if (call $__esta (local.get $a) (local.get $i) (local.get $b)) (then (return (i32.const 1))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br_if $m (i32.le_u (i32.add (local.get $i) (i32.load (local.get $b))) (i32.load (local.get $a)))))
    (i32.const 0))
  ;; -1, 0 o 1, unidad por unidad, como «<» entre textos en JavaScript
  (func $__orden (param $a i32) (param $b i32) (result i32) (local $i i32) (local $x i32) (local $y i32)
    (loop $m
      (if (i32.ge_u (local.get $i) (i32.load (local.get $a))) (then (return (select (i32.const 0) (i32.const -1) (i32.ge_u (local.get $i) (i32.load (local.get $b)))))))
      (if (i32.ge_u (local.get $i) (i32.load (local.get $b))) (then (return (i32.const 1))))
      (local.set $x (call $__u (local.get $a) (local.get $i))) (local.set $y (call $__u (local.get $b) (local.get $i)))
      (if (i32.ne (local.get $x) (local.get $y)) (then (return (select (i32.const -1) (i32.const 1) (i32.lt_u (local.get $x) (local.get $y))))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m))
    (unreachable))
  (func $__juntar (param $l i32) (param $s i32) (result i32) (local $r i32) (local $i i32) (local $n i32) (local $j i32) (local $t i32)
    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))
      (if (local.get $i) (then (local.set $n (i32.add (local.get $n) (i32.load (local.get $s))))))
      (local.set $n (i32.add (local.get $n) (i32.load (i32.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3)))))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))
    (local.set $r (call $__tnuevo (local.get $n))) (local.set $i (i32.const 0))
    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))
      (if (local.get $i) (then (call $__tcopia (local.get $r) (local.get $j) (local.get $s) (i32.const 0) (i32.load (local.get $s)))
        (local.set $j (i32.add (local.get $j) (i32.load (local.get $s))))))
      (local.set $t (i32.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3)))))
      (call $__tcopia (local.get $r) (local.get $j) (local.get $t) (i32.const 0) (i32.load (local.get $t)))
      (local.set $j (i32.add (local.get $j) (i32.load (local.get $t))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))
    (local.get $r))
  ;; los tramos sin espacios; caben a lo más (n + 1) / 2
  (func $__palabras (param $t i32) (result i32) (local $l i32) (local $k i32) (local $i i32) (local $ini i32) (local $p i32)
    (local.set $l (call $__lista (i32.shr_u (i32.add (i32.load (local.get $t)) (i32.const 1)) (i32.const 1))))
    (loop $m
      (if (if (result i32) (i32.ge_u (local.get $i) (i32.load (local.get $t))) (then (i32.const 1)) (else (i32.eq (call $__u (local.get $t) (local.get $i)) (i32.const 32))))
        (then (if (i32.gt_u (local.get $i) (local.get $ini))
          (then (local.set $p (call $__tnuevo (i32.sub (local.get $i) (local.get $ini))))
            (call $__tcopia (local.get $p) (i32.const 0) (local.get $t) (local.get $ini) (i32.sub (local.get $i) (local.get $ini)))
            (i32.store offset=8 (i32.add (local.get $l) (i32.shl (local.get $k) (i32.const 3))) (local.get $p))
            (local.set $k (i32.add (local.get $k) (i32.const 1)))))
          (local.set $ini (i32.add (local.get $i) (i32.const 1)))))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br_if $m (i32.le_u (local.get $i) (i32.load (local.get $t)))))
    (i32.store (local.get $l) (local.get $k)) (local.get $l))
'''

MAYUSCULAS = '''
  ;; busca c en la tabla (código, hasta tres unidades en mayúscula); da la dirección del renglón, o 0
  (func $__mayus (param $c i32) (result i32) (local $a i32) (local $b i32) (local $h i32) (local $p i32) (local $x i32)
    (local.set $b (i32.const @N@))
    (block $f (loop $m (br_if $f (i32.ge_u (local.get $a) (local.get $b)))
      (local.set $h (i32.shr_u (i32.add (local.get $a) (local.get $b)) (i32.const 1)))
      (local.set $p (i32.add (i32.const @TABLA@) (i32.shl (local.get $h) (i32.const 3))))
      (local.set $x (i32.load16_u (local.get $p)))
      (if (i32.eq (local.get $x) (local.get $c)) (then (return (local.get $p))))
      (if (i32.lt_u (local.get $x) (local.get $c)) (then (local.set $a (i32.add (local.get $h) (i32.const 1)))) (else (local.set $b (local.get $h))))
      (br $m)))
    (i32.const 0))
  (func $__mayusculas (param $t i32) (result i32) (local $r i32) (local $i i32) (local $c i32) (local $e i32)
    ;; una letra da a lo más tres; al final se devuelve lo que sobró
    (local.set $r (call $__tnuevo (i32.mul (i32.load (local.get $t)) (i32.const 3)))) (i32.store (local.get $r) (i32.const 0))
    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $t))))
      (local.set $c (call $__u (local.get $t) (local.get $i)))
      (local.set $e (call $__mayus (local.get $c)))
      (if (local.get $e)
        (then (call $__pon (local.get $r) (i32.load16_u offset=2 (local.get $e)))
          (if (i32.load16_u offset=4 (local.get $e)) (then (call $__pon (local.get $r) (i32.load16_u offset=4 (local.get $e)))))
          (if (i32.load16_u offset=6 (local.get $e)) (then (call $__pon (local.get $r) (i32.load16_u offset=6 (local.get $e))))))
        (else (call $__pon (local.get $r) (local.get $c))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))
    (global.set $__hp (i32.add (local.get $r) (call $__mide (i32.load (local.get $r)))))
    (local.get $r))
'''


def tabla_mayusculas():
    """Las letras del plano básico que cambian con toUpperCase: 8 bytes cada una, en orden."""
    out = bytearray()
    for c in range(0x10000):
        if 0xd800 <= c < 0xe000 or chr(c).upper() == chr(c):
            continue
        u = chr(c).upper().encode('utf-16-le')
        out += c.to_bytes(2, 'little') + u + bytes(6 - len(u))
    return out


def figuras(w, nombre, casos, j):
    # textos_en y zonas_en: el dato j de las figuras que son de esos casos
    marcas = [w.ctor_de[c][1] for c in casos if c in w.ctor_de and len(w.ctor_de[c][2]) > j]
    es = '(i32.const 0)'
    for i in marcas:
        es = f'(i32.or {es} (i32.eq (i32.load (local.get $f)) (i32.const {i})))'
    return f'''
  (func $__{nombre} (param $l i32) (result i32) (local $r i32) (local $i i32) (local $k i32) (local $f i32)
    (local.set $r (call $__lista (i32.load (local.get $l))))
    (block $fin (loop $m (br_if $fin (i32.ge_u (local.get $i) (i32.load (local.get $l))))
      (local.set $f (i32.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3)))))
      (if {es} (then
        (i64.store offset=8 (i32.add (local.get $r) (i32.shl (local.get $k) (i32.const 3))) (i64.load offset={8 * (j + 1)} (local.get $f)))
        (local.set $k (i32.add (local.get $k) (i32.const 1)))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))
    (i32.store (local.get $r) (local.get $k)) (local.get $r))'''


def ayudas(w):
    """Las funciones de textos que van en el módulo de `w` (un WASM)."""
    texto = BIGNUM
    for v in ('NaN', '0', 'Infinity', '-Infinity'):
        texto = texto.replace(f'@{v}@', w.escrito(v))
    partes = [TEXTOS, texto, figuras(w, 'textos_en', ('Letrero', 'Etiqueta'), 2), figuras(w, 'zonas_en', ('Zona',), 4)]
    if w.usa_mayusculas:
        import xyn_wasm
        dir_ = xyn_wasm.INICIO_DATOS + len(w.datos)
        t = tabla_mayusculas()
        w.datos += t
        partes.append(MAYUSCULAS.replace('@N@', str(len(t) // 8)).replace('@TABLA@', str(dir_)))
    return partes
