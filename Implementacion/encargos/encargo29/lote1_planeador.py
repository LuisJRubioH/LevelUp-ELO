"""Lote 1 del encargo 29: 9 figuras de ángulos de elevación y depresión (Trigonometría 10.°,
unidad 1). El texto de cada pregunta no cambia; la figura solo dibuja los datos del enunciado y
marca lo que se pide con una letra, sin la respuesta."""
from math import tan, sin, cos, radians, degrees, atan, sqrt, isclose

from comun_planeador import (BASE, angle, dim, escribir, fila, line, poly, pt, recto, seg, txt,
                             circ, pregunta)

NUEVO = "items/source/mapa_10_11/nuevos/calidad_rectangulo_01.json"
figs, filas = [], []
T = lambda d: tan(radians(d))


def fig(name, ident, fuente, xlim, ylim, prims):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


def arbol(x, h):
    """Un árbol esquemático de altura h con la base en (x, 0): tronco gris y copa clara."""
    r = min(h * 0.22, 1.25)
    return [poly([(x - h * 0.04, 0), (x + h * 0.04, 0), (x + h * 0.04, h - 1.6 * r),
                  (x - h * 0.04, h - 1.6 * r)], "gris"),
            circ((x, h - r), r, "claro")]


def suelo(a, b):
    return seg((a, 0), (b, 0))


# 1 · trig8: sombra 10 m, elevación 30°, altura h
q = pregunta("trig8")
assert "$10$ m" in q["content"] and "$30°$" in q["content"] and q["correct_option"] == "$5.77$ m"
h = 10 * T(30)
assert isclose(round(h, 2), 5.77)
fig("p1_elevacion_01.png", "trig8", BASE, [-2.6, 11.6], [-1.8, 7.0], [
    suelo(-2, 11.2), *arbol(0, h), seg((0, h), (10, 0), dashed=True),
    *angle((10, 0), 1.4, 180 - 30, 180, "$30°$", 2.3),
    recto((0, 0), (1, 0), (0, 1), 0.45),
    dim((0, 0), (10, 0), (0, -0.9), "$10$ m"), dim((0, 0), (0, h), (-1.3, 0), "$h$")])

# 2 · trig18: poste 6 m, sombra 6 m, ángulo θ
q = pregunta("trig18")
assert "$6$ m de altura" in q["content"] and q["correct_option"] == "$45°$"
fig("p1_elevacion_02.png", "trig18", BASE, [-2.4, 8.0], [-1.8, 7.2], [
    suelo(-1.8, 7.6), poly([(-0.15, 0), (0.15, 0), (0.15, 6), (-0.15, 6)], "gris"),
    seg((0, 6), (6, 0), dashed=True), *angle((6, 0), 1.0, 135, 180, r"$\theta$", 1.7),
    recto((0.15, 0), (1, 0), (0, 1), 0.4),
    dim((0, 0), (6, 0), (0, -0.9), "$6$ m"), dim((0, 0), (0, 6), (-1.2, 0), "$6$ m")])

# 3 · trig33: montaña, 45° a 500 m de la base, altura h (dibujo en cientos de metros)
q = pregunta("trig33")
assert "$45°$" in q["content"] and "$500$ m" in q["content"] and q["correct_option"] == "$500$ m"
S = (5, 5)
fig("p1_elevacion_03.png", "trig33", BASE, [-1.2, 9.6], [-1.6, 6.0], [
    poly([(2.2, 0), (3.6, 2.6), (4.3, 3.4), S, (6.1, 3.9), (7.2, 2.2), (9.2, 0)], "claro"),
    suelo(-1, 9.4), seg((0, 0), S, dashed=True), seg(S, (5, 0), dashed=True),
    recto((5, 0), (-1, 0), (0, 1), 0.3), pt((0, 0)), txt((0, -0.45), "observador", size=13),
    *angle((0, 0), 1.0, 0, 45, "$45°$", 1.6),
    dim((0, 0), (5, 0), (0, -1.0), "$500$ m"), txt((5.35, 2.4), "$h$", size=16)])

# 4 · trig39: torre 20 m, sombra 20√3 m, ángulo θ (dibujo en metros / 5)
q = pregunta("trig39")
assert "$20\\sqrt{3}$ m" in q["content"] and q["correct_option"] == "$30°$"
L = 20 * sqrt(3) / 5
fig("p1_elevacion_04.png", "trig39", BASE, [-2.4, L + 1.4], [-1.8, 5.0], [
    suelo(-1.8, L + 1.0), poly([(-0.35, 0), (0.35, 0), (0.25, 4), (-0.25, 4)], "gris"),
    seg((0, 4), (L, 0), dashed=True), *angle((L, 0), 1.2, 150, 180, r"$\theta$", 2.0),
    dim((0, 0), (L, 0), (0, -0.9), r"$20\sqrt{3}$ m"), dim((0, 0), (0, 4), (-1.3, 0), "$20$ m")])

# 5 · trig80: árbol 8 m, sombra 6 m, ángulo θ
q = pregunta("trig80")
assert "$8$ m" in q["content"] and "$6$ m" in q["content"] and q["correct_option"] == "$53.13°$"
fig("p1_elevacion_05.png", "trig80", BASE, [-2.6, 7.6], [-1.8, 8.8], [
    suelo(-2, 7.2), *arbol(0, 8), seg((0, 8), (6, 0), dashed=True),
    *angle((6, 0), 1.0, 180 - degrees(atan(8 / 6)), 180, r"$\theta$", 1.7),
    recto((0, 0), (1, 0), (0, 1), 0.4),
    dim((0, 0), (6, 0), (0, -0.9), "$6$ m"), dim((0, 0), (0, 8), (-1.4, 0), "$8$ m")])

# 6 · trig84: barco a 500 m del faro, elevación 10°, altura h (dibujo en metros / 50)
q = pregunta("trig84")
assert "$500$ m" in q["content"] and "$10°$" in q["content"] and q["correct_option"] == "$88.16$ m"
H = 10 * T(10)
assert isclose(round(H * 50, 2), 88.16)
fig("p1_elevacion_06.png", "trig84", BASE, [-1.6, 12.0], [-2.0, 3.0], [
    suelo(-1.2, 11.6), poly([(10, 0), (10.5, 0), (10.38, H), (10.12, H)], "claro"),
    poly([(10.06, H), (10.44, H), (10.44, H + 0.3), (10.06, H + 0.3)], "gris"),
    seg((0, 0), (10.25, H), dashed=True), pt((0, 0)),
    poly([(-0.6, 0), (0.6, 0), (0.4, -0.3), (-0.4, -0.3)], "gris"),
    *angle((0, 0), 2.6, 0, 10, "$10°$", 3.5),
    dim((0, 0), (10.25, 0), (0, -1.1), "$500$ m"), txt((11.3, H / 2), "$h$", size=16)])

# 7 · trig104: acantilado visto con 20° y luego con 35° tras avanzar 100 m (dibujo en metros / 25)
q = pregunta("trig104")
assert "$20°$" in q["content"] and "$35°$" in q["content"] and "$100$ m" in q["content"]
hh = 100 / (1 / T(20) - 1 / T(35))
assert q["correct_option"] == "$75.8$ m" and isclose(round(hh, 1), 75.8)
xb = 100 / 25
xc = xb + hh / T(35) / 25
yc = hh / 25
fig("p1_elevacion_07.png", "trig104", BASE, [-1.6, xc + 2.6], [-2.0, yc + 1.2], [
    poly([(xc, 0), (xc + 2.2, 0), (xc + 2.2, yc), (xc, yc)], "claro"), seg((-1.2, 0), (xc, 0)),
    seg((0, 0), (xc, yc), dashed=True), seg((xb, 0), (xc, yc), dashed=True),
    pt((0, 0)), pt((xb, 0)), txt((0, -0.45), "$A$", size=15), txt((xb, -0.45), "$B$", size=15),
    *angle((0, 0), 1.6, 0, 20, "$20°$", 2.5), *angle((xb, 0), 1.2, 0, 35, "$35°$", 1.9),
    dim((0, 0), (xb, 0), (0, -1.2), "$100$ m"), dim((xc, 0), (xc, yc), (-0.5, 0), "$h$")])

# 8 · TG10-b0857089be: edificio 30 m, depresión 25° hasta el auto, distancia d (metros / 5)
q = pregunta("TG10-b0857089be")
assert "$30$ m" in q["content"] and "$25°$" in q["content"]
d = 30 / T(25) / 5
E = (0, 6)
fig("p1_elevacion_08.png", "TG10-b0857089be", NUEVO, [-3.2, d + 2.2], [-2.0, 7.4], [
    poly([(-1.6, 0), (0, 0), (0, 6), (-1.6, 6)], "claro"), seg((-2.6, 0), (d + 1.8, 0)),
    seg(E, (d + 0.6, 6), dashed=True), seg(E, (d, 0), dashed=True),
    poly([(d - 0.6, 0.05), (d + 0.6, 0.05), (d + 0.5, 0.45), (d - 0.45, 0.45)], "gris"),
    pt(E), *angle(E, 2.2, -25, 0, "$25°$", 3.2),
    dim((0, 0), (d, 0), (0, -1.0), "$d$"), dim((-1.6, 0), (-1.6, 6), (-0.8, 0), "$30$ m")])

# 9 · TG10-3617db0894: cometa, mano a 1,5 m, hilo de 60 m a 50°, altura h del suelo (metros / 6)
q = pregunta("TG10-3617db0894")
assert "$1{,}5$ m" in q["content"] and "$60$ m" in q["content"] and "$50°$" in q["content"]
kx, ky = 60 * cos(radians(50)) / 6, (1.5 + 60 * sin(radians(50))) / 6
assert q["correct_option"] == "$47{,}5$ m" and isclose(round(ky * 6, 1), 47.5)
M = (0, 0.25)
fig("p1_elevacion_09.png", "TG10-3617db0894", NUEVO, [-2.0, kx + 2.4], [-1.3, ky + 1.0], [
    seg((-1.6, 0), (kx + 2.0, 0)), seg((0, 0), M), pt(M),
    txt((-0.2, -0.55), "mano a $1{,}5$ m del suelo", ha="left", size=13),
    seg(M, (kx, ky)), seg(M, (3.0, 0.25), dashed=True),
    poly([(kx, ky + 0.45), (kx + 0.3, ky), (kx, ky - 0.55), (kx - 0.3, ky)], "claro"),
    *angle(M, 1.4, 0, 50, "$50°$", 2.1), txt(((kx) / 2 - 0.6, ky / 2 + 0.5), "$60$ m", size=15),
    dim((kx, 0), (kx, ky), (1.2, 0), "$h$")])

escribir(__file__, 1, figs, filas)
