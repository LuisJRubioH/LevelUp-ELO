"""Lote 3 del encargo 29: 10 figuras de triángulos especiales, sectores y giros (Trigonometría
10.°, unidad 1). El texto no cambia; la figura dibuja los datos y marca lo que se pide."""
from math import cos, sin, radians, acos, degrees, sqrt, pi, atan2

from comun_planeador import (BASE, angle, arc, arco_grueso, circ, dim, escribir, fila, line,
                             polar, poly, pt, punta, recto, sector, seg, txt, pregunta)

ANG = "items/source/mapa_10_11/nuevos/angulos_01.json"
CORT = "items/source/mapa_10_11/nuevos/pasos_cortos_trig_01.json"
PRE = "items/source/mapa_10_11/nuevos/preuniversitario_trig_01.json"
CAL = "items/source/mapa_10_11/nuevos/calidad_rectangulo_01.json"
figs, filas = [], []


def fig(name, ident, fuente, xlim, ylim, prims):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


def giro(c, r, a, b, s=0.4):
    """Flecha curva de giro contra el reloj, de a a b grados, con punta de tamaño s."""
    tip = polar(c, r, b)
    d = (-sin(radians(b)), cos(radians(b)))
    return [arco_grueso(c, r, a, b - degrees(s / r) * 0.8, 20), punta(tip, d, s)]


# 1 · TG10-3aa0e2bb7e: triángulo equilátero de lado 6 con una altura
q = pregunta("TG10-3aa0e2bb7e")
assert "equilátero de lado $6$" in q["content"]
A, B, C = (0, 0), (6, 0), (3, 3 * sqrt(3))
fig("p1_giros_01.png", "TG10-3aa0e2bb7e", PRE, [-1.0, 7.0], [-1.0, 6.0], [
    poly([A, B, C]), seg(C, (3, 0), dashed=True), recto((3, 0), (1, 0), (0, 1), 0.35),
    *angle(A, 0.8, 0, 60, "$60°$", 1.35), txt((1.1, 2.9), "$6$", size=16), txt((4.9, 2.9), "$6$", size=16),
    txt((1.5, -0.5), "$3$", size=15), txt((4.5, -0.5), "$3$", size=15), txt((3.35, 2.0), "$h$", ha="left", size=16)])

# 2 · TG10-f4284c14c7: lados de 7 cm y 9 cm que forman 100°; el tercer lado es lo que se discute
q = pregunta("TG10-f4284c14c7")
assert "$7$ cm" in q["content"] and "$9$ cm" in q["content"] and "$100°$" in q["content"]
C2 = polar((0, 0), 7, 100)
fig("p1_giros_02.png", "TG10-f4284c14c7", CAL, [-2.6, 10.2], [-1.2, 7.8], [
    seg((0, 0), (9, 0)), seg((0, 0), C2), seg(C2, (9, 0), dashed=True),
    *angle((0, 0), 0.9, 0, 100, "$100°$", 1.6), txt((4.5, -0.55), "$9$ cm", size=15),
    txt((C2[0] / 2 - 0.75, C2[1] / 2), "$7$ cm", size=15), txt((4.6, 4.0), "?", size=18)])

# 3 · trig27: radio 4 cm, ángulo central 60°, arco s
q = pregunta("trig27")
assert "radio $4$ cm" in q["content"] and "$60°$" in q["content"]
O = (0, 0)
fig("p1_giros_03.png", "trig27", BASE, [-5.0, 5.0], [-5.0, 5.0], [
    circ(O, 4), seg(O, polar(O, 4, 0)), seg(O, polar(O, 4, 60)), arco_grueso(O, 4, 0, 60),
    pt(O), *angle(O, 0.9, 0, 60, "$60°$", 1.5), txt((2.0, -0.4), "$4$ cm", size=15),
    txt(polar(O, 4.55, 30), "$s$", size=17)])

# 4 · TG10-3615ae896f: limpiaparabrisas de 0,4 m que barre 3π/4 rad (dibujo en decímetros)
q = pregunta("TG10-3615ae896f")
assert "$0{,}4$ m" in q["content"] and "$3\\pi/4$" in q["content"]
fig("p1_giros_04.png", "TG10-3615ae896f", ANG, [-5.0, 5.0], [-1.2, 5.0], [
    seg((-4.8, 0), (4.8, 0)), sector(O, 4, 22.5, 157.5), seg(O, polar(O, 4, 22.5)),
    pt(O), txt((0, -0.5), "eje de giro", size=13), *angle(O, 0.9, 22.5, 157.5, r"$3\pi/4$", 1.5),
    txt(polar(O, 2.2, 14), "$0{,}4$ m", size=15)])

# 5 · TG10-a3c408fcca: abanico de radio 4 cm y ángulo π/2 rad
q = pregunta("TG10-a3c408fcca")
assert "radio $4$ cm" in q["content"] and "$\\pi/2$" in q["content"]
fig("p1_giros_05.png", "TG10-a3c408fcca", ANG, [-3.8, 3.8], [-0.8, 4.6], [
    sector(O, 4, 45, 135), pt(O), *angle(O, 0.8, 45, 135, r"$\pi/2$", 1.4),
    txt(polar(O, 2.0, 56), "$4$ cm", ha="left", size=15)])

# 6 · TG10-dcc0142280: sector de radio 6 cm y ángulo π/3 rad
q = pregunta("TG10-dcc0142280")
assert "radio $6$ cm" in q["content"] and "$\\pi/3$" in q["content"]
fig("p1_giros_06.png", "TG10-dcc0142280", CORT, [-1.0, 7.0], [-1.0, 6.0], [
    sector(O, 6, 0, 60), pt(O), *angle(O, 1.0, 0, 60, r"$\pi/3$", 1.7), txt((3.0, -0.45), "$6$ cm", size=15)])

# 7 · TG10-0ad5ea3e31: pista circular de radio 50 m, el corredor recorre 2/5 de vuelta
q = pregunta("TG10-0ad5ea3e31")
assert "radio $50$ m" in q["content"] and "\\frac{2}{5}" in q["content"]
fig("p1_giros_07.png", "TG10-0ad5ea3e31", CORT, [-6.4, 6.4], [-5.8, 5.8], [
    circ(O, 5), seg(O, polar(O, 5, -90)), pt(O), arco_grueso(O, 5.4, -90, -90 + 144),
    punta(polar(O, 5.4, 54), (-sin(radians(54)), cos(radians(54))), 0.5),
    seg(polar(O, 4.6, -90), polar(O, 5.6, -90)), txt(polar(O, 5.9, -90), "salida", va="top", size=13),
    txt((0.35, -2.4), "$50$ m", ha="left", size=15), txt(polar(O, 6.0, -18), "recorrido", ha="left", size=13)])

# 8 · TG10-c5e7185cca: dos poleas unidas por una banda, radios 0,12 m y 0,30 m (dibujo en cm / 10)
q = pregunta("TG10-c5e7185cca")
assert "$0{,}12$ m" in q["content"] and "$0{,}30$ m" in q["content"] and "$5$ rad/s" in q["content"]
r1, r2, D = 1.2, 3.0, 6.0
c1, c2 = (0, 0), (D, 0)
b = degrees(acos((r1 - r2) / D))
fig("p1_giros_08.png", "TG10-c5e7185cca", ANG, [-2.6, 9.8], [-4.6, 4.2], [
    circ(c1, r1), circ(c2, r2), circ(c1, 0.15, "negro"), circ(c2, 0.15, "negro"),
    seg(polar(c1, r1, b), polar(c2, r2, b)), seg(polar(c1, r1, -b), polar(c2, r2, -b)),
    seg(c1, polar(c1, r1, -90)), seg(c2, polar(c2, r2, -30)),
    txt((0.12, -0.6), "$0{,}12$ m", ha="left", size=13), txt((7.4, -0.3), "$0{,}30$ m", ha="left", size=14),
    *giro(c1, r1 + 0.45, 130, 235, 0.35), txt((0, -2.1), "conductora\n$5$ rad/s", size=13), txt((D, -3.8), "segunda", size=13)])

# 9 · TG10-3c8a8c64a3: engranajes en contacto de radios 4 cm y 10 cm; el pequeño gira a 30 rpm
q = pregunta("TG10-3c8a8c64a3")
assert "4 cm y 10 cm" in q["content"] and "30 rpm" in q["content"]


def engranaje(c, r, n, fase):
    """Contorno de un engranaje: n dientes trapezoidales alrededor del radio r (altura ±0,35)."""
    pts = []
    for k in range(n):
        a0 = fase + 360 * k / n
        w = 360 / n
        for frac, rr in ((0.0, r - 0.35), (0.15, r + 0.35), (0.45, r + 0.35), (0.6, r - 0.35)):
            pts.append(polar(c, rr, a0 + w * frac - w * 0.3))
    pts.append(pts[0])
    return line(pts)


g1, g2 = (0, 0), (14, 0)
fig("p1_giros_09.png", "TG10-3c8a8c64a3", ANG, [-5.4, 25.0], [-11.4, 11.4], [
    engranaje(g1, 4, 8, 0), engranaje(g2, 10, 20, 180 + 9), circ(g1, 0.3, "negro"), circ(g2, 0.3, "negro"),
    seg(g1, polar(g1, 4, 135)), seg(g2, polar(g2, 10, 60)),
    txt(polar(g1, 2.0, 155), "$4$ cm", ha="right", size=14), txt(polar(g2, 5.2, 70), "$10$ cm", ha="right", size=14),
    txt((0, -5.6), "$30$ rpm", size=14)])

# 10 · TG10-dcbf0ef329: carrusel visto desde arriba, Ana a 2 m del centro y Beto a 4 m
q = pregunta("TG10-dcbf0ef329")
assert "$2$ m" in q["content"] and "$4$ m" in q["content"]
fig("p1_giros_10.png", "TG10-dcbf0ef329", CORT, [-5.6, 5.6], [-5.6, 5.6], [
    circ(O, 5, "claro"), circ(O, 2, dashed=True), circ(O, 4, dashed=True), pt(O),
    seg(O, (4, 0)), pt((2, 0)), pt((4, 0)), txt((2.15, 0.45), "Ana", ha="left", size=14), txt((3.85, 0.45), "Beto", ha="right", size=14),
    dim(O, (2, 0), (0, -0.6), "$2$ m"), dim(O, (4, 0), (0, -1.5), "$4$ m"), txt((0, 0.45), "centro", size=12),
    *giro(O, 4.55, 55, 125, 0.4)])

escribir(__file__, 3, figs, filas)
