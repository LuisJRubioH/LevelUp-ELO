"""Lote 1 del encargo 30: 8 figuras de círculo unitario, ángulos en posición normal y funciones
inversas en situaciones (Trigonometría 10.°, periodo 2). El texto de cada pregunta no cambia; la
figura solo dibuja los datos del enunciado y marca lo que se pide con una letra, sin la respuesta."""
from math import asin, atan, atan2, degrees, isclose, sqrt

from comun_planeador import (BASE, angle, arc, circ, dim, escribir, fila, poly, pregunta, pt,
                             recto, seg, txt)

CALIDAD = "items/source/mapa_10_11/nuevos/calidad_trigonometricas_01.json"
PRE = "items/source/mapa_10_11/nuevos/preuniversitario_trig_01.json"
CORTOS = "items/source/mapa_10_11/nuevos/pasos_cortos_trig_01.json"
TRIGS = "items/source/mapa_10_11/nuevos/trigonometricas_01.json"
figs, filas = [], []
EJES = {"step": 1, "x_label": "$x$", "y_label": "$y$", "numbers": False}


def fig(name, ident, fuente, xlim, ylim, prims, ejes=None):
    f = {"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims}
    if ejes:
        f["axes"] = ejes
    figs.append(f)
    filas.append(fila(ident, fuente, name))


# 1 · trig50: sen θ = 4/5 en el II cuadrante; triángulo de referencia con hipotenusa 5 y lado x
q = pregunta("trig50")
assert "dfrac{4}{5}" in q["content"] and "segundo cuadrante" in q["content"]
assert q["correct_option"] == "$-\\dfrac{3}{5}$"
P1 = (-3, 4)
fig("p2_circulo_01.png", "trig50", BASE, [-5.4, 2.4], [-1.6, 5.6], [
    seg((0, 0), P1), pt(P1), seg(P1, (P1[0], 0), dashed=True),
    recto((P1[0], 0), (0, 1), (1, 0), 0.32),
    arc((0, 0), 0.8, 0, degrees(atan2(4, -3))), txt((0.75, 0.95), "$\\theta$", size=17),
    txt((-1.85, 2.45), "$5$", size=17), txt((-3.35, 2.0), "$4$", size=17),
    txt((-1.5, -0.45), "$x$", size=17)], ejes=EJES)

# 2 · trig58: cos θ = −√3/2 en el III cuadrante; hipotenusa 2, lado horizontal √3, y desconocido
q = pregunta("trig58")
assert "dfrac{\\sqrt{3}}{2}" in q["content"] and "tercer cuadrante" in q["content"]
assert q["correct_option"] == "$-\\dfrac{1}{2}$"
P2 = (-sqrt(3), -1)
fig("p2_circulo_02.png", "trig58", BASE, [-2.8, 1.6], [-1.9, 1.5], [
    seg((0, 0), P2), pt(P2), seg(P2, (P2[0], 0), dashed=True),
    recto((P2[0], 0), (0, -1), (1, 0), 0.16),
    arc((0, 0), 0.38, 0, 210), txt((0.42, 0.42), "$\\theta$", size=17),
    txt((-0.72, -0.78), "$2$", size=17), txt((-0.87, 0.22), "$\\sqrt{3}$", size=16),
    txt((-1.98, -0.5), "$y$", size=17)], ejes={**EJES, "step": 0.5})

# 3 · TG10-07b9a29be8: el lado terminal corta el círculo unitario en P(−0,6; 0,8)
q = pregunta("TG10-07b9a29be8")
assert "P(-0{,}6;\\ 0{,}8)" in q["content"] and q["correct_option"] == "$-\\dfrac{4}{3}$"
P3 = (-0.6, 0.8)
assert isclose(P3[0] ** 2 + P3[1] ** 2, 1)
fig("p2_circulo_03.png", "TG10-07b9a29be8", CALIDAD, [-1.55, 1.55], [-1.4, 1.45], [
    circ((0, 0), 1), seg((0, 0), P3), pt(P3), txt((-0.66, 0.96), "$P(-0{,}6;\\ 0{,}8)$", ha="right", size=16),
    arc((0, 0), 0.22, 0, 180 - degrees(atan(0.8 / 0.6))), txt((0.2, 0.27), "$\\theta$", size=17),
    txt((1.04, -0.1), "$1$", ha="left", size=15)], ejes={**EJES, "step": 0.5})

# 4 · TG10-83823e726d: punto del círculo unitario por debajo del eje x con abscisa 0,28
q = pregunta("TG10-83823e726d")
assert "debajo del eje $x$" in q["content"] and "0{,}28" in q["content"]
assert q["correct_option"] == "$-0{,}96$"
P4 = (0.28, -0.96)
fig("p2_circulo_04.png", "TG10-83823e726d", CALIDAD, [-1.55, 1.55], [-1.45, 1.4], [
    circ((0, 0), 1), seg((0, 0), P4), pt(P4), seg(P4, (0.28, 0), dashed=True),
    txt((0.28, 0.12), "$0{,}28$", size=15), txt((0.36, -0.42), "$y$", ha="left", size=17),
    txt((0.38, -1.06), "$P$", ha="left", size=16),
    arc((0, 0), 0.18, 0, 360 - 73.74), txt((-0.22, 0.2), "$\\theta$", size=17)],
    ejes={**EJES, "step": 0.5})

# 5 · TG10-20a1bdcca6: lado final de α en el III cuadrante sobre la recta y = 3x
q = pregunta("TG10-20a1bdcca6")
assert "y=3x" in q["content"] and "tercer cuadrante" in q["content"]
q5 = degrees(atan(3)) + 180
fig("p2_circulo_05.png", "TG10-20a1bdcca6", PRE, [-2.4, 2.4], [-3.5, 3.5], [
    seg((-1.1, -3.3), (1.1, 3.3), dashed=True), seg((0, 0), (-1.0, -3.0)),
    txt((1.2, 3.0), "$y=3x$", ha="left", size=16), pt((-1.0, -3.0)),
    arc((0, 0), 0.55, 0, q5), txt((0.55, 0.55), "$\\alpha$", size=17)],
    ejes={**EJES, "step": 1})

# 6 · TG10-1d27130f8d: escalera de 5 m con la base a 2,5 m de la pared
q = pregunta("TG10-1d27130f8d")
assert "$5$ m" in q["content"] and "$2{,}5$ m" in q["content"]
h6 = sqrt(5 ** 2 - 2.5 ** 2)
fig("p2_circulo_06.png", "TG10-1d27130f8d", CORTOS, [-1.2, 4.4], [-1.3, 5.0], [
    seg((-0.6, 0), (4.0, 0)), poly([(3.0, 0), (3.5, 0), (3.5, 4.8), (3.0, 4.8)], "claro"),
    seg((0.5, 0), (3.0, h6)), recto((3.0, 0), (-1, 0), (0, 1), 0.28),
    *angle((0.5, 0), 0.6, 0, 60, "$\\theta$", 1.0),
    txt((1.45, 2.35), "$5$ m", ha="right", size=16), dim((0.5, 0), (3.0, 0), (0, -0.6), "$2{,}5$ m"),
    txt((3.25, 4.95), "pared", size=13)])

# 7 · TG10-d1a87cb664: rampa de 10 m que salva 6 m de altura
q = pregunta("TG10-d1a87cb664")
assert "10 m" in q["content"] and "6 m" in q["content"] and q["correct_option"] == "$\\arcsin(3/5)$"
fig("p2_circulo_07.png", "TG10-d1a87cb664", TRIGS, [-1.4, 9.8], [-1.0, 7.4], [
    poly([(0, 0), (8, 0), (8, 6)], "claro"), recto((8, 0), (-1, 0), (0, 1), 0.4),
    *angle((0, 0), 1.3, 0, degrees(asin(0.6)), "$\\theta$", 2.0),
    txt((3.6, 3.4), "$10$ m", ha="right", size=16), dim((8, 0), (8, 6), (0.8, 0), "$6$ m")])

# 8 · TG10-9fca79e4fa: refracción aire→agua con a = 30°; b desconocido (dibujado con su valor real)
q = pregunta("TG10-9fca79e4fa")
assert "a=30^\\circ" in q["content"] and "1{,}33" in q["content"]
b8 = degrees(asin(0.5 / 1.33))
assert 20 < b8 < 25
fig("p2_circulo_08.png", "TG10-9fca79e4fa", PRE, [-4.2, 4.2], [-4.0, 4.0], [
    poly([(-4.0, 0), (4.0, 0), (4.0, -3.8), (-4.0, -3.8)], "claro", edge=False), seg((-4.0, 0), (4.0, 0)),
    seg((0, 3.7), (0, -3.7), dashed=True),
    seg((-3.6 * 0.5 / 0.866, 3.6), (0, 0)), seg((0, 0), (3.4 * (0.5 / 1.33) / sqrt(1 - (0.5 / 1.33) ** 2), -3.4)),
    *angle((0, 0), 1.2, 90, 120, "$a=30°$", 2.2), *angle((0, 0), 1.2, 270, 270 + b8, "$b$", 2.0),
    txt((-3.2, 0.4), "aire", ha="left", size=15), txt((-3.2, -0.45), "agua", ha="left", size=15)])

escribir(__file__, 1, figs, filas)
