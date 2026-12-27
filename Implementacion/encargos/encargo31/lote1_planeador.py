"""Lote 1 del encargo 31: 10 figuras de identidades y ecuaciones trigonométricas (Trigonometría
10.°, periodo 3): triángulos de referencia, el círculo unitario y situaciones con suma de ángulos,
ángulo doble y una marea. El texto de cada pregunta no cambia; la figura solo dibuja los datos del
enunciado y marca lo que se pide con una letra, sin la respuesta."""
from math import acos, asin, atan, cos, degrees, isclose, radians, sin, sqrt, tan

from comun_planeador import (angle, arc, circ, dim, escribir, fila, line, poly, polar, pregunta,
                             pt, recto, seg, txt)

CALIDAD = "items/source/mapa_10_11/nuevos/calidad_identidades_01.json"
IDENT = "items/source/mapa_10_11/nuevos/identidades_01.json"
CORTOS = "items/source/mapa_10_11/nuevos/pasos_cortos_trig_01.json"
PRE = "items/source/mapa_10_11/nuevos/preuniversitario_trig_01.json"
figs, filas = [], []
EJES = {"step": 0.5, "x_label": "$x$", "y_label": "$y$", "numbers": False}


def fig(name, ident, fuente, xlim, ylim, prims, ejes=None):
    f = {"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims}
    if ejes:
        f["axes"] = ejes
    figs.append(f)
    filas.append(fila(ident, fuente, name))


def triangulo(base, alto, ang, rot_op=None, rot_ady=None, rot_hip=None, s=1.0):
    """Triángulo rectángulo con el ángulo `ang` en el origen, cateto adyacente horizontal de largo
    `base` y opuesto vertical de largo `alto`. Los rótulos van en el medio de cada lado."""
    A, B, C = (0, 0), (base, 0), (base, alto)
    out = [poly([A, B, C]), recto(B, (-1, 0), (0, 1), 0.06 * max(base, alto)),
           *angle(A, 0.18 * base, 0, degrees(atan(alto / base)), ang, 0.3 * base)]
    if rot_ady:
        out.append(txt((base / 2, -0.07 * max(base, alto)), rot_ady, size=17 * s))
    if rot_op:
        out.append(txt((base + 0.05 * max(base, alto), alto / 2), rot_op, ha="left", size=17 * s))
    if rot_hip:
        out.append(txt((base / 2 - 0.06 * max(base, alto), alto / 2 + 0.06 * max(base, alto)), rot_hip,
                       ha="right", size=17 * s))
    return out


# 1 · TG10-a70804d13e: 35° → (0,82; 0,57) en el círculo unitario; se pide el punto de 125°
q = pregunta("TG10-a70804d13e")
assert "$35°$" in q["content"] and "$125°$" in q["content"] and "(0{,}82;\\ 0{,}57)" in q["content"]
P, Q = polar((0, 0), 1, 35), polar((0, 0), 1, 125)
fig("p3_identidades_01.png", "TG10-a70804d13e", CALIDAD, [-1.6, 1.6], [-1.35, 1.45], [
    circ((0, 0), 1), seg((0, 0), P), pt(P), txt((P[0] + 0.06, P[1] + 0.1), "$(0{,}82;\\ 0{,}57)$", ha="left", size=15),
    seg((0, 0), Q), pt(Q), txt((Q[0] - 0.06, Q[1] + 0.1), "$(?;\\ ?)$", ha="right", size=15),
    arc((0, 0), 0.25, 0, 35), txt(polar((0, 0), 0.42, 17), "$35°$", size=14),
    arc((0, 0), 0.5, 0, 125), txt(polar((0, 0), 0.66, 100), "$125°$", size=14)], ejes=EJES)

# 2 · TG10-bef9971bd1: marea entre 3 m y 7 m, baja a la medianoche, ciclo de 12 h; se pide cuándo hay 6 m
q = pregunta("TG10-bef9971bd1")
assert "$3$ m y $7$ m" in q["content"] and "$12$ horas" in q["content"] and "$6$ m" in q["content"]
fig("p3_identidades_02.png", "TG10-bef9971bd1", CALIDAD, [-3.0, 13.6], [-1.6, 9.2], [
    poly([(-2.6, 0), (0, 0), (0, 8.6), (-2.6, 8.6)], "gris"), txt((-1.3, 8.95), "muelle", size=13),
    seg((0, 0), (13.2, 0)), txt((10.5, -0.7), "fondo", size=13),
    seg((0, 7), (13.2, 7), dashed=True), txt((13.0, 7.35), "marea alta: $7$ m", ha="right", size=14),
    seg((0, 6), (13.2, 6), dashed=True), txt((13.0, 5.6), "$6$ m: ¿a qué horas?", ha="right", size=14),
    seg((0, 3), (13.2, 3), dashed=True), txt((13.0, 3.35), "marea baja: $3$ m ($t=0$)", ha="right", size=14),
    txt((-2.6, -1.1), "el ciclo se repite cada $12$ h", ha="left", size=14)])

# 3 · TG10-2c9e947652: riel a 45° y otro 30° más arriba; tramo del segundo con 2 m horizontales
q = pregunta("TG10-2c9e947652")
assert "$45^\\circ$" in q["content"] and "$30^\\circ$" in q["content"] and "2 m" in q["content"]
J = polar((0, 0), 3.2, 45)
E = (J[0] + 2, J[1] + 2 * tan(radians(75)))
assert isclose(2 * tan(radians(75)), 2 * sqrt(3) + 4)
fig("p3_identidades_03.png", "TG10-2c9e947652", IDENT, [-1.2, 7.6], [-1.0, 10.6], [
    seg((-0.8, 0), (7.2, 0)), seg((0, 0), J), seg(J, E), pt(J),
    *angle((0, 0), 0.9, 0, 45, "$45°$", 1.5),
    seg(J, (J[0] + 2.6, J[1]), dashed=True), seg(J, polar(J, 2.2, 45), dashed=True),
    *angle(J, 0.9, 45, 75, "$30°$", 1.55),
    seg((E[0], J[1]), E, dashed=True), recto((E[0], J[1]), (-1, 0), (0, 1), 0.25),
    dim(J, (E[0], J[1]), (0, -0.55), "$2$ m"), txt((E[0] + 0.25, (J[1] + E[1]) / 2), "$d$", ha="left", size=17),
    txt((1.0, 2.0), "primer riel", ha="right", size=13), txt((J[0] + 0.5, J[1] + 3.6), "segundo riel", ha="right", size=13)])

# 4 · TG10-032b78b90c: brazos de 5 m con ángulo β (cos β = 7/25), tirante y bisectriz
q = pregunta("TG10-032b78b90c")
assert "5 m" in q["content"] and "\\cos\\beta=7/25" in q["content"] and q["correct_option"] == "$6$ m"
b = acos(7 / 25)
L, Rr = polar((0, 0), 5, 90 + degrees(b) / 2), polar((0, 0), 5, 90 - degrees(b) / 2)
assert isclose(Rr[0] - L[0], 6)
fig("p3_identidades_04.png", "TG10-032b78b90c", IDENT, [-4.6, 4.6], [-1.0, 5.4], [
    seg((0, 0), L), seg((0, 0), Rr), seg(L, Rr), seg((0, 0), (0, L[1]), dashed=True),
    recto((0, L[1]), (1, 0), (0, -1), 0.25), pt((0, 0)), txt((0, -0.45), "pivote", size=14),
    arc((0, 0), 1.0, 90 - degrees(b) / 2, 90 + degrees(b) / 2), txt((0.35, 1.35), "$\\beta$", size=17),
    txt((-1.9, 2.0), "$5$ m", ha="right", size=16), txt((1.9, 2.0), "$5$ m", ha="left", size=16),
    txt((0.9, L[1] + 0.35), "tirante $t$", ha="left", size=15)])

# 5 · TG10-804b56cd18: proyectil lanzado con ángulo θ (sen θ = 4/5); alcance R
q = pregunta("TG10-804b56cd18")
assert "\\sin\\theta=\\frac{4}{5}" in q["content"]
th = asin(0.8)
Rg = sin(2 * th)
tray = [(x, x * tan(th) - x ** 2 * tan(th) / Rg) for x in [Rg * k / 60 for k in range(61)]]
fig("p3_identidades_05.png", "TG10-804b56cd18", CORTOS, [-0.12, 1.08], [-0.24, 0.42], [
    seg((-0.08, 0), (1.04, 0)), line(tray, dashed=True), seg((0, 0), polar((0, 0), 0.25, degrees(th))),
    *angle((0, 0), 0.08, 0, degrees(th), "$\\theta$", 0.13), dim((0, 0), (Rg, 0), (0, -0.1), "$R$")])

# 6 · TG10-6a4bc53030: rampa que sube 6 m en 18 m; la nueva sube 9 m en la misma base
q = pregunta("TG10-6a4bc53030")
assert "$6$ m" in q["content"] and "$18$ m" in q["content"] and "$9$ m" in q["content"]
fig("p3_identidades_06.png", "TG10-6a4bc53030", PRE, [-1.6, 21.6], [-2.8, 11.0], [
    seg((0, 0), (18, 0)), seg((18, 0), (18, 9.6)), seg((0, 0), (18, 6)), seg((0, 0), (18, 9), dashed=True),
    recto((18, 0), (-1, 0), (0, 1), 0.6),
    *angle((0, 0), 4.0, 0, degrees(atan(6 / 18)), "$\\alpha$", 5.6),
    *angle((0, 0), 7.5, degrees(atan(6 / 18)), degrees(atan(9 / 18)), "$\\theta$", 8.8),
    dim((0, 0), (18, 0), (0, -1.5), "$18$ m"), dim((18, 0), (18, 6), (1.3, 0), "$6$ m"),
    dim((18, 0), (18, 9), (2.8, 0), "$9$ m"), txt((10.0, 2.6), "rampa", size=14),
    txt((9.0, 5.6), "rampa nueva", ha="right", size=14)])

# 7 · TG10-e9f02b3ec6: triángulo rectángulo con sus ángulos agudos α y β
q = pregunta("TG10-e9f02b3ec6")
assert "ángulos agudos de un triángulo rectángulo" in q["content"]
fig("p3_identidades_07.png", "TG10-e9f02b3ec6", PRE, [-0.8, 7.0], [-0.8, 4.6], [
    poly([(0, 0), (6, 0), (6, 3.8)]), recto((6, 0), (-1, 0), (0, 1), 0.35),
    *angle((0, 0), 1.1, 0, degrees(atan(3.8 / 6)), "$\\alpha$", 1.7),
    *angle((6, 3.8), 0.8, 180 + degrees(atan(3.8 / 6)), 270, "$\\beta$", 1.3)])

# 8 · TG10-0a21a947af: sen a = 8/17 y cos b = 3/5 con a, b agudos (dos triángulos de referencia)
q = pregunta("TG10-0a21a947af")
assert "\\frac{8}{17}" in q["content"] and "\\frac{3}{5}" in q["content"]
k = 0.3
ta = [(0, 0), (15 * k, 0), (15 * k, 8 * k)]
ox = 6.4
tb = [(ox, 0), (ox + 3 * 1.0, 0), (ox + 3 * 1.0, 4 * 1.0)]
fig("p3_identidades_08.png", "TG10-0a21a947af", PRE, [-0.8, 10.6], [-0.9, 4.8], [
    poly(ta), recto(ta[1], (-1, 0), (0, 1), 0.25), *angle((0, 0), 0.9, 0, degrees(atan(8 / 15)), "$a$", 1.4),
    txt((15 * k + 0.2, 4 * k), "$8$", ha="left", size=17), txt((2.0, 1.8), "$17$", ha="right", size=17),
    poly(tb), recto(tb[1], (-1, 0), (0, 1), 0.25), *angle((ox, 0), 0.7, 0, degrees(atan(4 / 3)), "$b$", 1.15),
    txt((ox + 1.5, -0.45), "$3$", size=17), txt((ox + 1.2, 2.4), "$5$", ha="right", size=17)])

# 9 · TG10-12d8fa57a3: sen α = 5/13 con α agudo
q = pregunta("TG10-12d8fa57a3")
assert "\\sin\\alpha=5/13" in q["content"]
fig("p3_identidades_09.png", "TG10-12d8fa57a3", IDENT, [-0.9, 13.8], [-1.2, 6.4], [
    *triangulo(12, 5, "$\\alpha$", rot_op="$5$", rot_hip="$13$")])

# 10 · TG10-f07d52f3c8: cos θ = 3/5 con θ agudo
q = pregunta("TG10-f07d52f3c8")
assert "\\cos\\theta=\\frac{3}{5}" in q["content"]
fig("p3_identidades_10.png", "TG10-f07d52f3c8", CORTOS, [-0.9, 4.4], [-0.9, 4.6], [
    *triangulo(3, 4, "$\\theta$", rot_ady="$3$", rot_hip="$5$")])

escribir(__file__, 1, figs, filas)
