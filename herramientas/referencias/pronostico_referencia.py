"""Referencia independiente del pronóstico, escrita desde la especificación."""
D = {'FX-10': [445, 485, 435, 503, 518, 490, 414, 388, 394, 344, 388, 376, 468, 471, 544, 596, 591, 561, 441, 475, 417, 388, 448, 496, 583, 549, 629, 493, 586, 573, 520, 538, 474, 508, 523, 490],
     'BD-22': [158, 162, 162, 154, 152, 163, 142, 141, 153, 150, 141, 128, 121, 150, 149, 162, 159, 138, 136, 133, 130, 133, 143, 134, 135, 131, 127, 127, 125, 130, 136, 108, 103, 116, 142, 100],
     'SL-05': [82, 104, 116, 119, 123, 103, 82, 82, 64, 68, 71, 85, 95, 109, 121, 135, 116, 120, 104, 97, 67, 74, 83, 85, 119, 119, 132, 156, 148, 135, 116, 92, 73, 90, 102, 100]}
def un_paso(d, metodo, n=3, a=0.3, b=0.1):
    """dict mes -> pronóstico a un paso (meses 2..37) y lista de los meses 37..42"""
    F = {}
    if metodo == 'PM':
        for t in range(n + 1, 38): F[t] = sum(d[t - n - 1:t - 1]) / n
        fut = [sum(d[-n:]) / n] * 6
    elif metodo == 'SES':
        F[2] = d[0]
        for t in range(2, 37): F[t + 1] = a * d[t - 1] + (1 - a) * F[t]
        fut = [F[37]] * 6
    elif metodo == 'Holt':
        L, T = d[0], d[1] - d[0]; F[2] = L + T
        for t in range(2, 37):
            L2 = a * d[t - 1] + (1 - a) * (L + T); T = b * (L2 - L) + (1 - b) * T; L = L2; F[t + 1] = L + T
        fut = [L + h * T for h in range(1, 7)]
    else:
        for t in range(13, 38): F[t] = d[t - 13]
        fut = [d[36 + h - 12 - 1] for h in range(1, 7)]
    return F, fut
def errores(d, F):
    e = [(d[t - 1], F[t]) for t in range(31, 37)]
    return (sum(abs(x - f) / x for x, f in e) / 6 * 100, sum(abs(x - f) for x, f in e) / 6, sum(f - x for x, f in e) / 6)
def candidatos():
    for n in range(2, 13): yield ('PM', n, 0.3, 0.1)
    for i in range(1, 10): yield ('SES', 3, i / 10, 0.1)
    for i in range(1, 10):
        for j in range(1, 10): yield ('Holt', 3, i / 10, j / 10)
    yield ('Est', 3, 0.3, 0.1)
def mejor(d):
    best = None
    for c in candidatos():
        m = errores(d, un_paso(d, *c)[0])[0]
        if best is None or m < best[0] - 1e-12: best = (m, c)
    return best
if __name__ == '__main__':
    for k, d in D.items():
        print(k, 'mejor', mejor(d))
        for c in [('PM', 3, .3, .1), ('SES', 3, .3, .1), ('Holt', 3, .3, .1), ('Est', 3, .3, .1)]:
            F, fut = un_paso(d, *c); m = errores(d, F)
            print('  ', c[0], [round(x, 1) for x in m], 'total', round(sum(fut)))
