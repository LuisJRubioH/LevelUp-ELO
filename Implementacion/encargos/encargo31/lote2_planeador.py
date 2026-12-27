"""Lote 2 del encargo 31: 4 figuras de sucesiones, aproximación y error (Precálculo y cálculo 11.°,
periodo 3). La figura dibuja la situación con los datos del enunciado; lo que se pide no aparece."""
from math import sqrt

from comun_planeador import dim, escribir, fila, flecha, line, poly, polar, pregunta, pt, seg, txt, circ

LIM1 = "items/source/mapa_10_11/nuevos/limites_01.json"
LIM2 = "items/source/mapa_10_11/nuevos/limites_02.json"
EXTRAS = "items/source/mapa_10_11/nuevos/calculo_extras_01.json"
figs, filas = [], []


def fig(name, ident, fuente, xlim, ylim, prims):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


# 1 · PC11-da924469e4: pelota soltada desde 2 m; cada rebote sube el 60 % de la altura anterior
q = pregunta("PC11-da924469e4")
assert "$2$ m" in q["content"] and "$60\\,\\%$" in q["content"]
alturas = [2 * 0.6 ** k for k in range(4)]
prims = [seg((-0.6, 0), (6.0, 0)), pt((0, 2)), seg((0, 2), (0, 0), dashed=True)]
x0 = 0.0
for k in range(1, 4):
    w = 1.7 * sqrt(0.6) ** (k - 1)
    h = alturas[k]
    pts = [(x0 + w * i / 30, 4 * h * (i / 30) * (1 - i / 30)) for i in range(31)]
    prims.append(line(pts, dashed=True))
    x0 += w
prims += [dim((-0.35, 0), (-0.35, 2), (0, 0), "$2$ m"),
          txt((0.95, alturas[1] + 0.12), "$60\\,\\%$ de $2$ m", size=14),
          txt((2.45, alturas[2] + 0.12), "$60\\,\\%$ de la anterior", size=14),
          txt((5.6, 0.9), "¿y después\ndel 5.° rebote?", size=14)]
fig("p3_limites_01.png", "PC11-da924469e4", LIM1, [-0.9, 6.4], [-0.3, 2.4], prims)

# 2 · PC11-347ce87717: polígonos regulares inscritos en un círculo de radio 1 (n = 6 y n = 12)
q = pregunta("PC11-347ce87717")
assert "círculo de radio $1$" in q["content"]
hexa = [polar((0, 0), 1, 90 + 60 * k) for k in range(6)]
doce = [polar((2.7, 0), 1, 90 + 30 * k) for k in range(12)]
fig("p3_limites_02.png", "PC11-347ce87717", EXTRAS, [-1.4, 4.1], [-1.55, 1.3], [
    circ((0, 0), 1, dashed=True), poly(hexa, "claro"), seg((0, 0), hexa[0]), pt((0, 0)),
    txt((0.12, 0.5), "$1$", ha="left", size=16), txt((0, -1.32), "$n=6$", size=16),
    circ((2.7, 0), 1, dashed=True), poly(doce, "claro"), pt((2.7, 0)),
    txt((2.7, -1.32), "$n=12$", size=16)])

# 3 · PC11-1d06ede802: rectángulo de 8,0 ± 0,1 cm por 5,0 ± 0,1 cm (los márgenes, exagerados)
q = pregunta("PC11-1d06ede802")
assert "8{,}0\\pm0{,}1" in q["content"] and "5{,}0\\pm0{,}1" in q["content"]
e = 0.35
fig("p3_limites_03.png", "PC11-1d06ede802", LIM2, [-1.8, 11.4], [-1.8, 6.9], [
    poly([(0, 0), (8, 0), (8, 5), (0, 5)], "claro"),
    poly([(-e, -e), (8 + e, -e), (8 + e, 5 + e), (-e, 5 + e)], dashed=True),
    poly([(e, e), (8 - e, e), (8 - e, 5 - e), (e, 5 - e)], dashed=True),
    dim((0, 0), (8, 0), (0, -1.1), "$8{,}0\\pm0{,}1$ cm"), dim((8, 0), (8, 5), (1.7, 0), "$5{,}0\\pm0{,}1$ cm"),
    txt((4, 2.5), "área reportada: $40$ cm²", size=15),
    txt((4, 6.2), "líneas punteadas: los lados más largos y más cortos posibles (exagerados)", size=12)])

# 4 · PC11-cfdee6ab3e: bisección para √10 desde [3, 4]: los dos primeros pasos
q = pregunta("PC11-cfdee6ab3e")
assert "\\sqrt{10}" in q["content"] and "$[3,4]$" in q["content"] and "0{,}01" in q["content"]
r10 = sqrt(10)
S = 8.0
X = lambda v: (v - 3) * S
barra = lambda a, b, y, et: [poly([(X(a), y), (X(b), y), (X(b), y + 0.28), (X(a), y + 0.28)], "claro"),
                             txt((X(a) - 0.3, y + 0.14), et, ha="right", size=14)]
fig("p3_limites_04.png", "PC11-cfdee6ab3e", LIM2, [-3.0, 9.0], [-1.0, 3.4], [
    seg((-0.4, 0), (8.4, 0)), *[seg((X(v), -0.12), (X(v), 0.12)) for v in (3, 3.25, 3.5, 3.75, 4)],
    txt((X(3), -0.45), "$3$", size=15), txt((X(3.5), -0.45), "$3{,}5$", size=15), txt((X(4), -0.45), "$4$", size=15),
    txt((X(3.25), -0.45), "$3{,}25$", size=13), pt((X(r10), 0)), txt((X(r10), 0.35), "$\\sqrt{10}$", size=15),
    *barra(3, 4, 0.9, "inicio"), *barra(3, 3.5, 1.6, "paso 1"), *barra(3, 3.25, 2.3, "paso 2"),
    txt((X(3.4), 2.44), "y así, hasta que mida menos de $0{,}01$", ha="left", size=13)])

escribir(__file__, 2, figs, filas)
