"""Lote 3 del encargo 30: 6 figuras de coordenadas polares y esféricas y de transformaciones
(Precálculo y cálculo 11.°, periodo 2). La figura dibuja el punto, el ángulo o la situación del
enunciado; las coordenadas que se piden van con letra."""
from math import atan2, cos, degrees, isclose, radians, sin

from comun_planeador import (angle, arc, circ, dim, escribir, fila, flecha, line, polar, pregunta,
                             pt, recto, seg, txt)

F2 = "items/source/mapa_10_11/nuevos/funciones_02.json"
EXTRAS = "items/source/mapa_10_11/nuevos/calculo_extras_01.json"
CORTOS = "items/source/mapa_10_11/nuevos/pasos_cortos_pc_01.json"
figs, filas = [], []
EJES = {"step": 1, "x_label": "$x$", "y_label": "$y$", "numbers": False}


def fig(name, ident, fuente, xlim, ylim, prims, ejes=None):
    f = {"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims}
    if ejes:
        f["axes"] = ejes
    figs.append(f)
    filas.append(fila(ident, fuente, name))


# 1 · PC11-41944f3928: radar; avión a 50 km en la dirección de 210° (x al este, y al norte)
q = pregunta("PC11-41944f3928")
assert "$50$ km" in q["content"] and "$210^\\circ$" in q["content"]
A = polar((0, 0), 5, 210)
fig("p2_polares_01.png", "PC11-41944f3928", F2, [-5.6, 3.6], [-3.6, 3.4], [
    seg((0, 0), A), pt(A), txt((A[0] - 0.15, A[1] - 0.35), "avión", ha="right", size=15),
    txt(polar((0, 0), 2.9, 205), "$50$ km", size=15),
    arc((0, 0), 0.9, 0, 210), txt((0.95, 0.75), "$210°$", ha="left", size=15),
    pt((0, 0)), txt((0.2, -0.35), "radar", ha="left", size=14)],
    ejes={**EJES, "x_label": "este", "y_label": "norte"})

# 2 · PC11-ef4353474e: dron a 100 m; la línea forma 60° con la vertical y θ = 45°; altura h
q = pregunta("PC11-ef4353474e")
assert "$100$ m" in q["content"] and "$60^\\circ$" in q["content"] and "\\theta=45^\\circ" in q["content"]
rho, phi, th = 10, radians(60), radians(45)
X, Y, Z = rho * sin(phi) * cos(th), rho * sin(phi) * sin(th), rho * cos(phi)
assert isclose(Z * 10, 50)
OX = (-0.55, -0.45)
pr = lambda x, y, z: (y + OX[0] * x, z + OX[1] * x)
D, D0 = pr(X, Y, Z), pr(X, Y, 0)
fig("p2_polares_02.png", "PC11-ef4353474e", EXTRAS, [-6.4, 10.6], [-4.8, 10.2], [
    *flecha((0, 0), (0, 9.6), 0.35), txt((0.3, 9.6), "$z$", ha="left", size=16),
    *flecha((0, 0), (9.8, 0), 0.35), txt((9.9, -0.4), "$y$", size=16),
    *flecha((0, 0), pr(10, 0, 0), 0.35), txt(pr(10.6, 0, 0), "$x$", size=16),
    seg((0, 0), D), pt(D), txt((D[0] + 0.3, D[1] + 0.3), "dron", ha="left", size=15),
    seg(D, D0, dashed=True), seg((0, 0), D0, dashed=True), pt(D0, open=True),
    txt((D[0] + 0.3, -1.4), "$h$", ha="left", size=17),
    txt((1.6, 0.5), "$100$ m", size=15),
    arc((0, 0), 1.6, degrees(atan2(D[1], D[0])), 90), txt((0.75, 2.4), "$60°$", size=15),
    arc((0, 0), 1.4, degrees(atan2(OX[1], OX[0])) + 360, degrees(atan2(D0[1], D0[0])) + 360),
    txt((0.15, -2.2), "$45°$", size=15),
    pt((0, 0)), txt((-0.35, 0.4), "estación", ha="right", size=14)])

# 3 · PC11-91d42df407: la Tierra de radio 6400 km; ciudad a 60° de latitud norte; se pide z
q = pregunta("PC11-91d42df407")
assert "$6400$ km" in q["content"] and "$60^\\circ$ de latitud" in q["content"]
Rt = 6.4
Cc = polar((0, 0), Rt, 60)
fig("p2_polares_03.png", "PC11-91d42df407", F2, [-8.0, 9.4], [-7.4, 8.4], [
    circ((0, 0), Rt), seg((-7.4, 0), (7.4, 0), dashed=True), txt((7.5, 0), "ecuador", ha="left", size=14),
    *flecha((0, -7.2), (0, 8.0), 0.35), txt((0.3, 8.0), "$z$", ha="left", size=16),
    txt((0.3, 6.75), "polo norte", ha="left", size=13),
    seg((0, 0), Cc), pt(Cc), txt((Cc[0] + 0.3, Cc[1] + 0.3), "ciudad", ha="left", size=15),
    txt((1.3, 4.7), "$6400$ km", size=15),
    *angle((0, 0), 1.3, 0, 60, "$60°$", 2.1),
    seg(Cc, (Cc[0], 0), dashed=True), txt((Cc[0] + 0.3, Cc[1] / 2), "$z$", ha="left", size=17),
    recto((Cc[0], 0), (-1, 0), (0, 1), 0.3)])

# 4 · PC11-1e3a311ca7: punto polar (4, π/3); se piden sus coordenadas cartesianas (x, y)
q = pregunta("PC11-1e3a311ca7")
assert "\\left(4,\\ \\tfrac{\\pi}{3}\\right)" in q["content"]
P4 = polar((0, 0), 4, 60)
fig("p2_polares_04.png", "PC11-1e3a311ca7", F2, [-1.2, 4.6], [-1.0, 4.4], [
    seg((0, 0), P4), pt(P4), txt((P4[0] + 0.15, P4[1] + 0.2), "$P$", ha="left", size=17),
    seg(P4, (P4[0], 0), dashed=True), seg(P4, (0, P4[1]), dashed=True),
    txt((P4[0], -0.35), "$x$", size=17), txt((-0.3, P4[1]), "$y$", size=17),
    txt((0.7, 2.05), "$4$", size=17), *angle((0, 0), 0.6, 0, 60, "$\\dfrac{\\pi}{3}$", 1.05)],
    ejes={**EJES, "x_label": "", "y_label": ""})

# 5 · PC11-eebd7623a7: el punto (−3, 3); se piden r y θ
q = pregunta("PC11-eebd7623a7")
assert "$(-3,\\ 3)$" in q["content"]
fig("p2_polares_05.png", "PC11-eebd7623a7", F2, [-4.4, 2.4], [-1.4, 4.2], [
    seg((0, 0), (-3, 3)), pt((-3, 3)), txt((-3.15, 3.35), "$(-3,\\ 3)$", ha="right", size=16),
    seg((-3, 3), (-3, 0), dashed=True),
    txt((-1.75, 1.25), "$r$", size=17), arc((0, 0), 0.55, 0, 135), txt((0.5, 0.65), "$\\theta$", size=17)],
    ejes={**EJES, "x_ticks": [[-3, "−3"]], "y_ticks": [[3, "3"]], "numbers": True})

# 6 · PC11-e783f5ce73: rampa de perfil h(x) y otra el doble de alta, corrida 3 m a la derecha
q = pregunta("PC11-e783f5ce73")
assert "doble de alta" in q["content"] and "$3$ m a la derecha" in q["content"]
perfil = lambda x: 0 if x < 1 else (min(x, 4) - 1) * 0.6
xs = [k / 4 for k in range(0, 23)]
orig = [(x, perfil(x)) for x in xs]
nueva = [(x + 3, 2 * perfil(x)) for x in xs]
fig("p2_polares_06.png", "PC11-e783f5ce73", CORTOS, [-1.2, 9.4], [-1.2, 4.6], [
    line(orig), line(nueva, dashed=True),
    txt((2.0, 1.3), "$h(x)$", ha="right", size=17), txt((5.6, 3.0), "nueva rampa", ha="right", size=15),
    *flecha((1.0, -0.5), (4.0, -0.5), 0.25), txt((2.5, -0.85), "$3$ m", size=15),
    seg((0, 1.8), (4.0, 1.8), dashed=True), seg((0, 3.6), (7.0, 3.6), dashed=True),
    txt((-0.3, 1.8), "$a$", ha="right", size=17), txt((-0.3, 3.6), "$2a$", ha="right", size=17)],
    ejes={**EJES, "x_label": "$x$ (m)", "y_label": "altura"})

escribir(__file__, 3, figs, filas)
