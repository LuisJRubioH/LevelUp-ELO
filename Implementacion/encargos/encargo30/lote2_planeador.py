"""Lote 2 del encargo 30: 10 figuras de fenómenos periódicos (Trigonometría 10.°, periodo 2):
ruedas, norias, molinos, resortes, mareas, un elevador y un balón. La figura dibuja la situación con
los datos del enunciado; no dibuja la gráfica de la función ni la línea media cuando se pregunta
por ella."""
from math import cos, degrees, radians, sin, sqrt

from comun_planeador import (angle, arc, arco_grueso, circ, dim, escribir, fila, flecha, line,
                             poly, polar, pregunta, pt, seg, txt)

PER = "items/source/mapa_10_11/nuevos/periodicas_01.json"
TRIGS = "items/source/mapa_10_11/nuevos/trigonometricas_01.json"
PRE = "items/source/mapa_10_11/nuevos/preuniversitario_trig_01.json"
figs, filas = [], []


def fig(name, ident, fuente, xlim, ylim, prims):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


def giro(c, r, a, b, s):
    """Flecha curva de giro antihorario de a a b grados alrededor de c."""
    tip, prev = polar(c, r, b), polar(c, r, b - 4)
    d = (tip[0] - prev[0], tip[1] - prev[1])
    n = sqrt(d[0] ** 2 + d[1] ** 2)
    from comun_planeador import punta
    return [arco_grueso(c, r, a, b - 2), punta(tip, (d[0] / n, d[1] / n), s)]


def rayos(c, r, n, desde=90):
    return [seg(c, polar(c, r, desde + 360 * k / n)) for k in range(n)]


def resorte(x, y0, y1, n=8, w=0.5):
    """Resorte vertical en zigzag entre las alturas y0 (arriba) y y1 (abajo)."""
    pts = [(x, y0), (x, y0 - 0.3)]
    paso = (y0 - y1 - 0.6) / n
    for k in range(n):
        pts.append((x + (w if k % 2 == 0 else -w), y0 - 0.3 - paso * (k + 0.5)))
    pts += [(x, y1 + 0.3), (x, y1)]
    return line(pts)


# 1 · TG10-db67b89033: rueda de bicicleta de radio 35 cm, válvula en el suelo en t = 0
q = pregunta("TG10-db67b89033")
assert "$35$ cm" in q["content"] and "$0{,}5$ s" in q["content"]
C = (0, 35)
fig("p2_periodicos_01.png", "TG10-db67b89033", PER, [-62, 62], [-14, 84], [
    seg((-58, 0), (58, 0)), circ(C, 35), circ(C, 31), *rayos(C, 31, 12), circ(C, 3, "negro"),
    pt((0, 4)), txt((0, -7), "válvula ($t=0$)", size=14),
    dim(C, polar(C, 35, 35), (0, 0), "$35$ cm"),
    *giro(C, 42, 110, 200, 4.5), txt((-44, 62), "1 vuelta cada $0{,}5$ s", ha="right", size=14)])

# 2 · TG10-5038503a7e: puerto con bajamar a 3 m y pleamar a 11 m de profundidad
q = pregunta("TG10-5038503a7e")
assert "$3$ m" in q["content"] and "$11$ m" in q["content"]
fig("p2_periodicos_02.png", "TG10-5038503a7e", PER, [-3.0, 15.0], [-1.6, 14.4], [
    poly([(-2.6, 0), (0, 0), (0, 13.6), (-2.6, 13.6)], "gris"), txt((-1.3, 14.0), "muelle", size=13),
    seg((0, 0), (14.6, 0)), txt((10.5, -0.7), "fondo", size=13),
    seg((0, 11), (14.6, 11), dashed=True), txt((14.4, 11.4), "pleamar", ha="right", size=14),
    seg((0, 3), (14.6, 3), dashed=True), txt((14.4, 3.4), "bajamar", ha="right", size=14),
    dim((3.0, 0), (3.0, 11), (0, 0), "$11$ m"), dim((7.0, 0), (7.0, 3), (0, 0), "$3$ m")])

# 3 · TG10-64cef9fbc1: masa en un resorte que oscila entre −5 cm y 5 cm
q = pregunta("TG10-64cef9fbc1")
assert "x(t)=5\\cos(4\\pi t)" in q["content"]
fig("p2_periodicos_03.png", "TG10-64cef9fbc1", PER, [-9, 13], [-11, 14], [
    poly([(-3, 12.5), (3, 12.5), (3, 13.3), (-3, 13.3)], "gris"), resorte(0, 12.5, 2),
    poly([(-1.6, 2), (1.6, 2), (1.6, -1.2), (-1.6, -1.2)], "claro"),
    seg((-4, 0.4), (8.5, 0.4), dashed=True), txt((8.7, 0.4), "$0$", ha="left", size=15),
    seg((-4, 5.4), (8.5, 5.4), dashed=True), txt((8.7, 5.4), "$5$ cm", ha="left", size=15),
    seg((-4, -4.6), (8.5, -4.6), dashed=True), txt((8.7, -4.6), "$-5$ cm", ha="left", size=15),
    *flecha((5.5, -3.2), (5.5, 4.0), 0.8), *flecha((5.5, 4.0), (5.5, -3.2), 0.8),
    txt((0, -8.2), "$x$: posición de la masa", size=14)])

# 4 · TG10-3e9c354136: molino; la punta del aspa va de 2 m a 42 m, en t = 0 está abajo
q = pregunta("TG10-3e9c354136")
assert "$2$ m a $42$ m" in q["content"] and "$10$ s" in q["content"]
H, Ra = 22, 20
fig("p2_periodicos_04.png", "TG10-3e9c354136", PER, [-30, 38], [-4, 47], [
    seg((-28, 0), (36, 0)), poly([(-2.2, 0), (2.2, 0), (1.0, H), (-1.0, H)], "claro"),
    *[poly([(0, H), polar((0, H), Ra, a - 4), polar((0, H), Ra, a + 4)], "blanco") for a in (270, 30, 150)],
    circ((0, H), 1.2, "negro"), pt((0, 2)),
    txt((-9.0, 2.6), "punta a $2$ m del suelo ($t=0$)", ha="right", size=14),
    circ((0, H), Ra, dashed=True),
    dim((33, 0), (33, 42), (0, 0), "$42$ m"), seg((0, 42), (33, 42), dashed=True),
    *giro((0, H), 23.5, 120, 170, 2.4), txt((-29, 45.5), "1 vuelta cada $10$ s", ha="left", size=14)])

# 5 · TG10-6eaf6ff28a: rueda hidráulica de radio 3 m con el eje a 1 m sobre el agua; P arriba en t = 0
q = pregunta("TG10-6eaf6ff28a")
assert "radio $3$ m" in q["content"] and "$1$ m sobre" in q["content"]
C5 = (0, 1)
fig("p2_periodicos_05.png", "TG10-6eaf6ff28a", PER, [-5.6, 7.2], [-3.4, 5.6], [
    poly([(-5.4, 0), (7.0, 0), (7.0, -3.2), (-5.4, -3.2)], "claro", edge=False), seg((-5.4, 0), (7.0, 0)),
    txt((-5.2, -0.5), "agua", ha="left", size=14),
    circ(C5, 3), *rayos(C5, 3, 8), circ(C5, 0.2, "negro"),
    pt((0, 4)), txt((0.3, 4.4), "$P$ ($t=0$)", ha="left", size=15),
    dim(C5, polar(C5, 3, -30), (0, 0), "$3$ m"), dim((5.2, 0), (5.2, 1), (0, 0), "$1$ m"),
    seg(C5, (5.2, 1), dashed=True), *giro(C5, 3.6, 100, 160, 0.45),
    txt((6.9, 4.8), "1 vuelta cada $12$ s", ha="right", size=14)])

# 6 · TG10-f07dc79941: marea alta de 5 m a las 0 h y marea baja de 1 m
q = pregunta("TG10-f07dc79941")
assert "$5$ m a las $0$ h" in q["content"] and "$1$ m" in q["content"] and "$12$ h" in q["content"]
fig("p2_periodicos_06.png", "TG10-f07dc79941", PER, [-2.4, 12.8], [-1.0, 7.0], [
    seg((-2.0, 0), (12.4, 0)), poly([(0, 0), (0.5, 0), (0.5, 6.4), (0, 6.4)], "gris"),
    *[seg((0.5, k), (0.9, k)) for k in range(1, 7)],
    *[txt((-0.25, k), f"${k}$", ha="right", size=13) for k in range(0, 7)],
    txt((0.25, 6.75), "regla (m)", size=13),
    seg((0.5, 5), (12.4, 5), dashed=True), txt((12.2, 5.35), "marea alta, $0$ h", ha="right", size=14),
    seg((0.5, 1), (12.4, 1), dashed=True), txt((12.2, 1.35), "marea baja", ha="right", size=14),
    txt((6.4, 3.0), "el ciclo se repite cada $12$ h", size=14)])

# 7 · TG10-46df4c2a3a: noria de 2 m a 42 m; abajo en t = 0, arriba en t = 4, abajo en t = 8
q = pregunta("TG10-46df4c2a3a")
assert "$2$ m" in q["content"] and "$42$ m" in q["content"] and "$8$ min" in q["content"]
C7 = (0, 22)
fig("p2_periodicos_07.png", "TG10-46df4c2a3a", PER, [-46, 40], [-3, 47], [
    seg((-28, 0), (38, 0)), poly([(-9, 0), (-7, 0), (0, 22), (-1.2, 22)], "gris"),
    poly([(9, 0), (7, 0), (0, 22), (1.2, 22)], "gris"),
    circ(C7, 20), *rayos(C7, 20, 12), circ(C7, 1.2, "negro"),
    pt((0, 2)), txt((-10.5, 2.0), "$t=0$ y $t=8$: a $2$ m del suelo", ha="right", size=14),
    pt((0, 42)), txt((2.2, 43.2), "$t=4$", ha="left", size=14),
    dim((33, 0), (33, 42), (0, 0), "$42$ m"), seg((0, 42), (33, 42), dashed=True)])

# 8 · TG10-12940be4cb: resorte que oscila entre −10 cm (abajo, t = 0) y 10 cm (arriba, t = 1)
q = pregunta("TG10-12940be4cb")
assert "y(t)=-10\\cos(\\pi t)" in q["content"]
fig("p2_periodicos_08.png", "TG10-12940be4cb", PER, [-9, 15], [-15, 18], [
    poly([(-3, 16.5), (3, 16.5), (3, 17.3), (-3, 17.3)], "gris"), resorte(0, 16.5, 2),
    poly([(-1.6, 2), (1.6, 2), (1.6, -1.2), (-1.6, -1.2)], "claro"),
    seg((-4, 0.4), (8.5, 0.4), dashed=True), txt((8.7, 0.4), "$y=0$", ha="left", size=15),
    seg((-4, 10.4), (8.5, 10.4), dashed=True), txt((8.7, 10.4), "$10$ cm, $t=1$", ha="left", size=15),
    seg((-4, -9.6), (8.5, -9.6), dashed=True), txt((8.7, -9.6), "$-10$ cm, $t=0$", ha="left", size=15),
    *flecha((5.5, -8.2), (5.5, 9.0), 0.9), *flecha((5.5, 9.0), (5.5, -8.2), 0.9)])

# 9 · TG10-e39517cdb7: elevador entre 2 m y 10 m; en t = 0 está a 6 m y sube
q = pregunta("TG10-e39517cdb7")
assert "2 m y 10 m" in q["content"] and "8 s" in q["content"] and "6 m" in q["content"]
fig("p2_periodicos_09.png", "TG10-e39517cdb7", TRIGS, [-5.0, 9.0], [-1.2, 12.4], [
    seg((-4.6, 0), (8.6, 0)), poly([(-0.2, 0), (0.2, 0), (0.2, 11.6), (-0.2, 11.6)], "gris"),
    poly([(0.2, 5.6), (2.8, 5.6), (2.8, 6.4), (0.2, 6.4)], "claro"),
    *flecha((1.5, 6.6), (1.5, 8.2), 0.45), txt((1.9, 7.4), "$t=0$, sube", ha="left", size=14),
    seg((0.2, 10), (8.4, 10), dashed=True), seg((0.2, 2), (8.4, 2), dashed=True),
    dim((4.6, 0), (4.6, 2), (0, 0), "$2$ m"), dim((6.4, 0), (6.4, 6), (0, 0), "$6$ m"),
    dim((8.0, 0), (8.0, 10), (0, 0), "$10$ m"),
    txt((-4.4, 11.2), "1 ciclo cada $8$ s", ha="left", size=14)])

# 10 · TG10-27c8183bd6: balón lanzado a 30° con 20 m/s; el alcance D es lo que se pide
q = pregunta("TG10-27c8183bd6")
assert "\\theta=30^\\circ" in q["content"] and "v_0=20" in q["content"]
D = 20 ** 2 / 9.8 * sin(radians(60))
assert 35 < D < 40
tray = [(x, x * sqrt(3) / 3 - 9.8 * x ** 2 / (2 * (20 * cos(radians(30))) ** 2))
        for x in [D * k / 60 for k in range(61)]]
fig("p2_periodicos_10.png", "TG10-27c8183bd6", PRE, [-4, D + 4], [-6, 12.5], [
    seg((-3, 0), (D + 3, 0)), line(tray, dashed=True), circ((0, 0.6), 0.6, "blanco"),
    *flecha((0, 0), polar((0, 0), 9, 30), 1.0), txt(polar((0, 0), 10.5, 34), "$20$ m/s", size=15),
    *angle((0, 0), 4.0, 0, 30, "$30°$", 6.2), dim((0, 0), (D, 0), (0, -3.0), "$D$")])

escribir(__file__, 2, figs, filas)
