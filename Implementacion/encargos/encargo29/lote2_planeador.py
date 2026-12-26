"""Lote 2 del encargo 29: 10 figuras de triángulos rectángulos en situaciones (escaleras, cables,
recorridos, Pitágoras), Trigonometría 10.°, unidad 1. El texto no cambia; la figura dibuja los
datos y marca lo que se pide con una letra."""
from math import tan, sin, cos, radians, degrees, asin, sqrt, isclose

from comun_planeador import BASE, angle, dim, escribir, fila, flecha, poly, pt, punta, recto, seg, txt, pregunta

figs, filas = [], []
T = lambda d: tan(radians(d))


def fig(name, ident, xlim, ylim, prims, fuente=BASE):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


def pared(x, h, w=0.5):
    return poly([(x, 0), (x + w, 0), (x + w, h), (x, h)], "claro")


def tramo(a, b, s):
    """Un tramo recorrido: el segmento y una punta de flecha en su mitad, en el sentido del recorrido."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    d = (b[0] - a[0], b[1] - a[1]); n = sqrt(d[0] ** 2 + d[1] ** 2)
    return [seg(a, b), punta((m[0] + d[0] / n * s / 2, m[1] + d[1] / n * s / 2), (d[0] / n, d[1] / n), s)]


def norte(c, s=0.9):
    return [*flecha((c[0], c[1] - s / 2), (c[0], c[1] + s / 2), s * 0.3), txt((c[0], c[1] + s / 2 + 0.35), "N", bold=True)]


# 1 · trig22: escalera de 5 m a 60° con el suelo, altura h
q = pregunta("trig22")
assert "$5$ m" in q["content"] and "$60°$" in q["content"] and q["correct_option"] == "$4.33$ m"
x0, H = 5 * cos(radians(60)), 5 * sin(radians(60))
fig("p1_rectangulo_01.png", "trig22", [-1.4, 5.0], [-0.9, 5.3], [
    seg((-1.0, 0), (x0 + 0.9, 0)), pared(x0, 5.0), seg((0, 0), (x0, H)),
    *angle((0, 0), 0.6, 0, 60, "$60°$", 1.0), txt((x0 / 2 - 0.45, H / 2 + 0.2), "$5$ m", size=15),
    recto((x0, 0), (-1, 0), (0, 1), 0.25),
    dim((x0 + 0.5, 0), (x0 + 0.5, H), (0.5, 0), "$h$"), seg((x0, H), (x0 + 1.0, H), dashed=True)])

# 2 · trig29: ángulo de 30°, hipotenusa 10, cateto opuesto x
q = pregunta("trig29")
assert "$30°$" in q["content"] and "$10$" in q["content"] and q["correct_option"] == "$5$"
B = (10 * cos(radians(30)), 10 * sin(radians(30)))
fig("p1_rectangulo_02.png", "trig29", [-1.2, 10.4], [-1.0, 6.0], [
    poly([(0, 0), (B[0], 0), B]), recto((B[0], 0), (-1, 0), (0, 1), 0.45),
    *angle((0, 0), 1.4, 0, 30, "$30°$", 2.2), txt((B[0] / 2 - 0.4, B[1] / 2 + 0.55), "$10$", size=16),
    txt((B[0] + 0.5, B[1] / 2), "$x$", size=16)])

# 3 · trig48: 15 km al este y 8 km al norte, distancia d
q = pregunta("trig48")
assert "$15$ km hacia el este" in q["content"] and "$8$ km hacia el norte" in q["content"]
fig("p1_rectangulo_03.png", "trig48", [-2.2, 17.4], [-2.0, 9.6], [
    *tramo((0, 0), (15, 0), 0.5), *tramo((15, 0), (15, 8), 0.5), seg((0, 0), (15, 8), dashed=True),
    pt((0, 0)), txt((0, -0.6), "salida"), recto((15, 0), (-1, 0), (0, 1), 0.5),
    txt((7.5, -0.8), "$15$ km", size=15), txt((16.1, 4), "$8$ km", ha="left", size=15),
    txt((6.6, 4.6), "$d$", size=16), *norte((-1.2, 7.6))])

# 4 · trig54: el avión despega a 15° y recorre 2000 m, altura h (dibujo en metros / 100)
q = pregunta("trig54")
assert "$15°$" in q["content"] and "$2000$ m" in q["content"] and q["correct_option"] == "$517.6$ m"
E = (20 * cos(radians(15)), 20 * sin(radians(15)))
fig("p1_rectangulo_04.png", "trig54", [-1.4, 22.4], [-1.8, 7.0], [
    seg((-1.0, 0), (22.0, 0)), seg((0, 0), E), seg(E, (E[0], 0), dashed=True),
    poly([(E[0] - 0.7, E[1] - 0.1), (E[0] + 0.5, E[1] + 0.25), (E[0] + 0.3, E[1] + 0.45), (E[0] - 0.5, E[1] + 0.2)], "gris"),
    recto((E[0], 0), (-1, 0), (0, 1), 0.4), *angle((0, 0), 3.0, 0, 15, "$15°$", 4.2),
    txt((E[0] / 2 - 0.6, E[1] / 2 + 0.7), "$2000$ m", size=15), txt((E[0] + 0.6, E[1] / 2), "$h$", ha="left", size=16)])

# 5 · trig59: 4 km al norte y luego 3 km al oeste, distancia d
q = pregunta("trig59")
assert "$4$ km hacia el norte" in q["content"] and "$3$ km hacia el oeste" in q["content"]
fig("p1_rectangulo_05.png", "trig59", [-5.4, 2.4], [-1.2, 5.4], [
    *tramo((0, 0), (0, 4), 0.3), *tramo((0, 4), (-3, 4), 0.3), seg((0, 0), (-3, 4), dashed=True),
    pt((0, 0)), txt((0, -0.45), "salida"), recto((0, 4), (0, -1), (-1, 0), 0.3),
    txt((0.35, 2), "$4$ km", ha="left", size=15), txt((-1.5, 4.4), "$3$ km", size=15),
    txt((-1.9, 1.8), "$d$", size=16), *norte((1.6, 4.2), 0.8)])

# 6 · trig67: cable de 10 m a 30° con el suelo, sujeto a una torre a la altura h
q = pregunta("trig67")
assert "$10$ m" in q["content"] and "$30°$" in q["content"] and q["correct_option"] == "$5$ m"
x0, H = 10 * cos(radians(30)), 10 * sin(radians(30))
fig("p1_rectangulo_06.png", "trig67", [-1.4, 12.2], [-1.0, 8.4], [
    seg((-1.0, 0), (11.0, 0)), poly([(x0, 0), (x0 + 0.6, 0), (x0 + 0.45, 7.6), (x0 + 0.15, 7.6)], "claro"),
    seg((0, 0), (x0, H)), pt((x0, H)), *angle((0, 0), 1.4, 0, 30, "$30°$", 2.2),
    txt((x0 / 2 - 0.4, H / 2 + 0.6), "$10$ m", size=15), recto((x0, 0), (-1, 0), (0, 1), 0.4),
    dim((x0 + 0.6, 0), (x0 + 0.6, H), (0.9, 0), "$h$"), seg((x0 + 0.3, H), (x0 + 1.5, H), dashed=True)])

# 7 · trig75: escalera de 6 m que llega a 5 m de altura, ángulo θ con el suelo
q = pregunta("trig75")
assert "$6$ m" in q["content"] and "$5$ m de altura" in q["content"] and q["correct_option"] == "$56.44°$"
x0 = sqrt(36 - 25)
fig("p1_rectangulo_07.png", "trig75", [-1.4, 6.0], [-0.9, 6.2], [
    seg((-1.0, 0), (x0 + 1.4, 0)), pared(x0, 5.9), seg((0, 0), (x0, 5)), pt((x0, 5)),
    *angle((0, 0), 0.6, 0, degrees(asin(5 / 6)), r"$\theta$", 1.0),
    txt((x0 / 2 - 0.45, 2.6), "$6$ m", size=15), recto((x0, 0), (-1, 0), (0, 1), 0.25),
    dim((x0 + 0.5, 0), (x0 + 0.5, 5), (0.5, 0), "$5$ m"), seg((x0, 5), (x0 + 1.0, 5), dashed=True)])

# 8 · trig98: antena de 12 m, cable desde la punta al suelo a 40°, longitud L
q = pregunta("trig98")
assert "$12$ m" in q["content"] and "$40°$" in q["content"] and q["correct_option"] == "$18.67$ m"
x0 = 12 / T(40)
fig("p1_rectangulo_08.png", "trig98", [-1.4, x0 + 2.4], [-1.0, 13.6], [
    seg((-1.0, 0), (x0 + 2.0, 0)), poly([(-0.25, 0), (0.25, 0), (0.12, 12), (-0.12, 12)], "gris"),
    seg((0, 12), (x0, 0)), pt((x0, 0)), *angle((x0, 0), 1.6, 140, 180, "$40°$", 2.6),
    recto((0.25, 0), (1, 0), (0, 1), 0.5), dim((0, 0), (0, 12), (-0.9, 0), "$12$ m"),
    txt((x0 / 2 + 0.7, 6.6), "$L$", size=16)])

# 9 · trig3: hipotenusa 10 y un cateto 6, el otro cateto x
q = pregunta("trig3")
assert "hipotenusa mide $10$" in q["content"] and "$6$" in q["content"] and q["correct_option"] == "$8$"
fig("p1_rectangulo_09.png", "trig3", [-1.4, 9.4], [-1.2, 7.0], [
    poly([(0, 0), (8, 0), (0, 6)]), recto((0, 0), (1, 0), (0, 1), 0.5),
    txt((-0.6, 3), "$6$", size=16), txt((4, -0.6), "$x$", size=16), txt((4.4, 3.5), "$10$", size=16)])

# 10 · trig13: hipotenusa 2 y un cateto √3, el otro cateto x
q = pregunta("trig13")
assert "hipotenusa mide $2$" in q["content"] and "$\\sqrt{3}$" in q["content"] and q["correct_option"] == "$1$"
s3 = sqrt(3)
fig("p1_rectangulo_10.png", "trig13", [-0.5, 2.3], [-0.45, 1.35], [
    poly([(0, 0), (s3, 0), (s3, 1)]), recto((s3, 0), (-1, 0), (0, 1), 0.12),
    txt((s3 / 2, -0.2), r"$\sqrt{3}$", size=16), txt((s3 + 0.15, 0.5), "$x$", size=16),
    txt((s3 / 2 - 0.12, 0.66), "$2$", size=16)])

escribir(__file__, 2, figs, filas)
