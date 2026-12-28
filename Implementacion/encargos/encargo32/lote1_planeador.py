"""Lote 1 del encargo 32: 10 figuras de geometría analítica y cónicas (Trigonometría 10.°,
periodo 4): puntos y distancias en un plano, una pasarela, un aspersor, dos estaciones de radio,
dos reflectores parabólicos, un arco de puente y una elipse. El texto de cada pregunta no cambia;
la figura solo dibuja los datos del enunciado y marca lo que se pide, sin la respuesta."""
from math import cos, hypot, isclose, pi, sin, sqrt

from comun_planeador import circ, dim, escribir, fila, line, poly, pregunta, pt, recto, seg, txt

CALIDAD = "items/source/mapa_10_11/nuevos/calidad_conicas_01.json"
CONICAS = "items/source/mapa_10_11/nuevos/conicas_01.json"
CORTOS = "items/source/mapa_10_11/nuevos/pasos_cortos_trig_01.json"
figs, filas = [], []
EJES = {"step": 1, "x_label": "$x$", "y_label": "$y$", "numbers": False}


def fig(name, ident, fuente, xlim, ylim, prims, ejes=None):
    f = {"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims}
    if ejes:
        f["axes"] = ejes
    figs.append(f)
    filas.append(fila(ident, fuente, name))


def curva(f, a, b, n=60):
    return line([(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)])


def antena(c):
    """Un mástil de radio sobre el punto c."""
    x, y = c
    return [seg((x, y), (x, y + 1.1)), circ((x, y + 1.25), 0.15, "negro")]


def elipse(a, b, t0=0.0, t1=2 * pi, n=160):
    """Elipse de centro en el origen, muestreada por su ángulo (bordes suaves en los vértices)."""
    return line([(a * cos(t0 + (t1 - t0) * i / n), b * sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)])


# 1 · TG10-85dfad666b: estaciones en A=(−5,0) y B=(5,0); el barco está 6 km más lejos de A que de B
q = pregunta("TG10-85dfad666b")
assert "$A=(-5,0)$" in q["content"] and "$B=(5,0)$" in q["content"] and "$6$ km más lejos de $A$" in q["content"]
A, B = (-5, 0), (5, 0)
S = (4.2, 4 * sqrt(4.2 ** 2 / 9 - 1))
assert isclose(hypot(S[0] - A[0], S[1]) - hypot(S[0] - B[0], S[1]), 6, abs_tol=0.01)
fig("p4_conicas_01.png", "TG10-85dfad666b", CALIDAD, [-7.2, 8.2], [-1.6, 6.4], [
    *antena(A), *antena(B), pt(A), pt(B),
    txt((A[0], -0.6), "$A=(-5,0)$", size=15), txt((B[0], -0.6), "$B=(5,0)$", size=15),
    pt(S), txt((S[0] + 0.25, S[1] + 0.35), "barco", ha="left", size=15),
    seg(A, S, dashed=True), seg(B, S, dashed=True),
    txt((-0.6, 2.7), "$d_A$", size=17), txt((5.15, 2.4), "$d_B$", ha="left", size=17),
    txt((-6.8, 5.6), "$d_A-d_B=6$ km", ha="left", size=16)], ejes=EJES)

# 2 · TG10-87a6aa99a5: reflector de eje vertical, vértice en el origen, receptor 2,5 m sobre el vértice
q = pregunta("TG10-87a6aa99a5")
assert "$2{,}5$ m por encima del vértice" in q["content"] and q["correct_option"] == "$x^2=10y$"
fig("p4_conicas_02.png", "TG10-87a6aa99a5", CONICAS, [-6.5, 6.5], [-1.0, 4.4], [
    curva(lambda x: x * x / 10, -5.5, 5.5), seg((0, 0), (0, 3.8), dashed=True),
    pt((0, 0)), txt((0.25, -0.4), "vértice", ha="left", size=14),
    pt((0, 2.5)), txt((0.3, 2.65), "receptor (foco)", ha="left", size=14),
    dim((0, 0), (0, 2.5), (-1.3, 0), "$2{,}5$ m")], ejes=EJES)

# 3 · TG10-c019997d99: antena de 1 m de diámetro y 0,125 m de profundidad; se pide la altura del foco
q = pregunta("TG10-c019997d99")
assert "$1$ m de diámetro" in q["content"] and "$0{,}125$ m de profundidad" in q["content"]
dish = lambda x: x * x / 2
assert isclose(dish(0.5), 0.125)
fig("p4_conicas_03.png", "TG10-c019997d99", CORTOS, [-0.95, 0.95], [-0.38, 0.62], [
    curva(dish, -0.5, 0.5), seg((-0.5, 0.125), (0.5, 0.125), dashed=True),
    seg((0, 0), (0, 0.56), dashed=True), pt((0, 0)), txt((0.04, -0.05), "vértice", ha="left", size=14),
    dim((-0.5, 0.125), (0.5, 0.125), (0, 0.13), "$1$ m"), dim((0.5, 0), (0.5, 0.125), (0.22, 0), "$0{,}125$ m"),
    seg((-0.5, 0), (0.5, 0), dashed=True),
    txt((0.04, 0.5), "¿a qué altura va el receptor?", ha="left", size=14)])

# 4 · TG10-8afe52c6e8: arco semielíptico de 20 m de base y 6 m de altura; se pide la altura a 5 m del centro
q = pregunta("TG10-8afe52c6e8")
assert "$20$ m de base" in q["content"] and "$6$ m de altura" in q["content"] and "$5$ m del centro" in q["content"]
arco = lambda x: 6 * sqrt(max(0.0, 1 - x * x / 100))
fig("p4_conicas_04.png", "TG10-8afe52c6e8", CORTOS, [-12.5, 12.5], [-3.2, 8.6], [
    poly([(-12, 0), (-10, 0), (-10, 7.2), (-12, 7.2)], "gris"), poly([(10, 0), (12, 0), (12, 7.2), (10, 7.2)], "gris"),
    seg((-12, 7.2), (12, 7.2)), seg((-12.5, 0), (12.5, 0)), elipse(10, 6, 0, pi),
    seg((0, 0), (0, 6), dashed=True), seg((5, 0), (5, arco(5)), dashed=True),
    txt((5.3, arco(5) / 2), "¿altura?", ha="left", size=15),
    dim((-10, 0), (10, 0), (0, -1.9), "$20$ m"), dim((0, 0), (5, 0), (0, -0.8), "$5$ m"),
    txt((-0.3, 3.0), "$6$ m", ha="right", size=15)])

# 5 · TG10-22217630b9: sensores en (−4,−2) y (8,3); repetidor en el punto medio y un cable entre ellos
q = pregunta("TG10-22217630b9")
assert "$(-4,-2)$" in q["content"] and "$(8,3)$" in q["content"]
S1, S2 = (-4, -2), (8, 3)
Mi = ((S1[0] + S2[0]) / 2, (S1[1] + S2[1]) / 2)
fig("p4_conicas_05.png", "TG10-22217630b9", CONICAS, [-6.0, 10.5], [-3.6, 5.0], [
    seg(S1, S2), pt(S1), pt(S2), poly([(Mi[0] - 0.22, Mi[1] - 0.22), (Mi[0] + 0.22, Mi[1] - 0.22),
                                       (Mi[0] + 0.22, Mi[1] + 0.22), (Mi[0] - 0.22, Mi[1] + 0.22)], "blanco"),
    txt((S1[0], S1[1] - 0.6), "sensor $(-4,-2)$", size=15), txt((S2[0], S2[1] + 0.6), "sensor $(8,3)$", size=15),
    txt((Mi[0] - 0.4, Mi[1] + 0.6), "repetidor: ¿dónde?", ha="right", size=14),
    txt((5.6, 1.1), "cable: ¿cuánto mide?", ha="left", size=14)], ejes=EJES)

# 6 · TG10-572a1a88d7: poste A=(−1,4); la fuente M=(3,−1) queda en la mitad entre A y el poste B
q = pregunta("TG10-572a1a88d7")
assert "$A=(-1,4)$" in q["content"] and "$M=(3,-1)$" in q["content"]
A6, M6 = (-1, 4), (3, -1)
B6 = (2 * M6[0] - A6[0], 2 * M6[1] - A6[1])
fig("p4_conicas_06.png", "TG10-572a1a88d7", CALIDAD, [-3.5, 10.0], [-7.6, 5.6], [
    seg(A6, M6), seg(M6, B6, dashed=True), pt(A6), pt(B6), circ(M6, 0.3, "claro"), pt(M6),
    txt((A6[0] + 0.35, A6[1] + 0.35), "poste $A=(-1,4)$", ha="left", size=15),
    txt((M6[0] + 0.45, M6[1] + 0.2), "fuente $M=(3,-1)$", ha="left", size=15),
    txt((B6[0] + 0.35, B6[1] + 0.1), "poste $B=(?,\\ ?)$", ha="left", size=15)], ejes=EJES)

# 7 · TG10-8a4f62f64e: aspersor en (2,−1), plano en metros, moja hasta 300 cm
q = pregunta("TG10-8a4f62f64e")
assert "$(2,-1)$" in q["content"] and "$300$ cm" in q["content"]
C7 = (2, -1)
fig("p4_conicas_07.png", "TG10-8a4f62f64e", CONICAS, [-2.6, 6.8], [-5.0, 3.4], [
    circ(C7, 3, "claro", dashed=True), pt(C7), seg(C7, (C7[0] + 3, C7[1])),
    txt((C7[0] + 1.5, C7[1] + 0.3), "$300$ cm", size=15), txt((C7[0], C7[1] - 0.5), "aspersor $(2,-1)$", size=15),
    txt((C7[0] - 2.3, C7[1] + 3.0), "zona regada", ha="right", size=14)], ejes=EJES)

# 8 · TG10-e65fe091d4: pasarela de (2,3) a (6,5); ramal perpendicular desde la entrada (0,8)
q = pregunta("TG10-e65fe091d4")
assert "$(2,3)$" in q["content"] and "$(6,5)$" in q["content"] and "$(0,8)$" in q["content"]
P1, P2, E8 = (2, 3), (6, 5), (0, 8)
Pie = (2.4, 3.2)
assert isclose((Pie[0] - E8[0]) * (P2[0] - P1[0]) + (Pie[1] - E8[1]) * (P2[1] - P1[1]), 0, abs_tol=1e-9)
assert isclose(Pie[1], P1[1] + (Pie[0] - P1[0]) / 2)
u = (2 / sqrt(5), 1 / sqrt(5))
v = (-1 / sqrt(5), 2 / sqrt(5))
fig("p4_conicas_08.png", "TG10-e65fe091d4", CONICAS, [-1.6, 8.6], [-0.8, 9.6], [
    seg(P1, P2), pt(P1), pt(P2), pt(E8), seg(E8, Pie, dashed=True), recto(Pie, u, v, 0.3),
    txt((P1[0] + 0.2, P1[1] - 0.5), "$(2,3)$", size=15), txt((P2[0] + 0.25, P2[1] - 0.3), "$(6,5)$", ha="left", size=15),
    txt((4.7, 4.75), "pasarela", ha="right", size=14), txt((E8[0] + 0.3, E8[1] + 0.25), "entrada $(0,8)$", ha="left", size=15),
    txt((1.5, 5.8), "ramal: ¿ecuación?", ha="left", size=14)], ejes=EJES)

# 9 · TG10-3d62efbbba: casa en (−1,2), escuela en (11,7), en kilómetros; el niño camina a 4 km/h
q = pregunta("TG10-3d62efbbba")
assert "$(-1,2)$" in q["content"] and "$(11,7)$" in q["content"] and "$4$ km/h" in q["content"]
Ca, Es = (-1, 2), (11, 7)
fig("p4_conicas_09.png", "TG10-3d62efbbba", CORTOS, [-3.4, 13.6], [-1.2, 9.4], [
    poly([(-1.5, 2), (-0.5, 2), (-0.5, 2.8), (-1.5, 2.8)], "blanco"), poly([(-1.7, 2.8), (-1, 3.4), (-0.3, 2.8)], "gris"),
    poly([(10.4, 7), (11.6, 7), (11.6, 8.0), (10.4, 8.0)], "blanco"), seg((11, 8.0), (11, 8.6)),
    poly([(11, 8.6), (11.5, 8.45), (11, 8.3)], "negro"), seg(Ca, Es, dashed=True), pt(Ca), pt(Es),
    txt((Ca[0], Ca[1] - 0.55), "casa $(-1,2)$", size=15), txt((Es[0] + 0.8, Es[1] - 0.45), "escuela $(11,7)$", ha="left", size=15),
    txt((5.6, 4.0), "camina a $4$ km/h", ha="left", size=15)], ejes=EJES)

# 10 · TG10-1428992bcb: elipse de centro en el origen, vértices (±5,0) y focos (±3,0)
q = pregunta("TG10-1428992bcb")
assert "vértices en $(\\pm5,0)$" in q["content"] and "focos en $(\\pm3,0)$" in q["content"]
fig("p4_conicas_10.png", "TG10-1428992bcb", CORTOS, [-7.0, 7.0], [-5.4, 5.4], [
    elipse(5, 4),
    pt((-5, 0)), pt((5, 0)), pt((-3, 0)), pt((3, 0)),
    txt((-5.2, 0.45), "$V_1(-5,0)$", ha="right", size=14), txt((5.2, 0.45), "$V_2(5,0)$", ha="left", size=14),
    txt((-3, -0.6), "$F_1(-3,0)$", size=14), txt((3, -0.6), "$F_2(3,0)$", size=14)], ejes=EJES)

escribir(__file__, 1, figs, filas)
