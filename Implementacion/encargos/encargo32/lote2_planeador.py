"""Lote 2 del encargo 32: 4 figuras de la derivada (Precálculo y cálculo 11.°, periodo 4): la
secante en una gráfica de posición, una piedra que cae, un tanque que se vacía y un globo
meteorológico. La figura dibuja la situación con los datos del enunciado; lo que se pide no aparece."""
from math import isclose

from comun_planeador import dim, escribir, fila, flecha, line, poly, pregunta, pt, seg, txt, circ

DERIV = "items/source/mapa_10_11/nuevos/derivada_01.json"
CALIDAD = "items/source/mapa_10_11/nuevos/calidad_derivada_01.json"
figs, filas = [], []


def fig(name, ident, fuente, xlim, ylim, prims, ejes=None):
    f = {"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims}
    if ejes:
        f["axes"] = ejes
    figs.append(f)
    filas.append(fila(ident, fuente, name))


# 1 · PC11-337344de91: gráfica de la posición s(t) de un ciclista, con P, Q y la recta secante PQ
q = pregunta("PC11-337344de91")
assert "recta secante $PQ$" in q["content"] and "$P=(t_1,\\,s(t_1))$" in q["content"]
s = lambda t: 7.5 * t / (t + 2.5)
t1, t2 = 1.2, 5.2
P, Q = (t1, s(t1)), (t2, s(t2))
m = (Q[1] - P[1]) / (Q[0] - P[0])
L = lambda t: P[1] + m * (t - P[0])
fig("p4_derivada_01.png", "PC11-337344de91", DERIV, [-1.6, 8.0], [-1.0, 7.0], [
    line([(i * 7.2 / 60, s(i * 7.2 / 60)) for i in range(61)]), seg((0.2, L(0.2)), (7.0, L(7.0))),
    pt(P), pt(Q), txt((P[0] - 0.15, P[1] + 0.35), "$P$", ha="right", size=17), txt((Q[0] - 0.1, Q[1] + 0.45), "$Q$", ha="right", size=17),
    seg((t1, 0), P, dashed=True), seg((t2, 0), Q, dashed=True), seg((0, P[1]), P, dashed=True), seg((0, Q[1]), Q, dashed=True),
    txt((t1, -0.45), "$t_1$", size=16), txt((t2, -0.45), "$t_2$", size=16),
    txt((-0.12, P[1]), "$s(t_1)$", ha="right", size=15), txt((-0.12, Q[1]), "$s(t_2)$", ha="right", size=15),
    txt((6.9, L(6.9) + 0.45), "secante $PQ$", ha="right", size=14), txt((7.3, s(7.2) - 0.1), "$s(t)$", ha="left", size=16)],
    {"step": 1, "x_label": "$t$", "y_label": "$s$", "numbers": False})

# 2 · PC11-fb6e214868: piedra que cae desde un puente; a los t s ha caído s(t)=4,9t² m
q = pregunta("PC11-fb6e214868")
assert "$s(t)=4{,}9t^2$" in q["content"] and "$t=1$ s y $t=3$ s" in q["content"]
k = 0.16  # metros a unidades del dibujo
y = lambda t: -4.9 * t * t * k
fig("p4_derivada_02.png", "PC11-fb6e214868", DERIV, [-4.6, 6.4], [-8.6, 1.6], [
    poly([(-4.2, 0), (0.3, 0), (0.3, 0.45), (-4.2, 0.45)], "gris"), txt((-2.0, 0.95), "puente", size=14),
    seg((0, 0), (0, y(3.2)), dashed=True), circ((0, 0), 0.11, "negro"), circ((0, y(1)), 0.11, "negro"), circ((0, y(3)), 0.11, "negro"),
    txt((0.35, 0), "$t=0$", ha="left", size=15), txt((0.35, y(1)), "$t=1$ s", ha="left", size=15),
    txt((0.35, y(3)), "$t=3$ s", ha="left", size=15),
    dim((0, 0), (0, y(3)), (3.6, 0), "$s(3)$"), dim((0, 0), (0, y(1)), (2.0, 0), "$s(1)$"),
    txt((-4.2, -6.2), "cae $s(t)=4{,}9t^2$ m\nen $t$ segundos", ha="left", size=15)])

# 3 · PC11-bb87d0ab39: el tanque tiene 350 L a los 10 min y 290 L a los 14 min
q = pregunta("PC11-bb87d0ab39")
assert "$V(10)=350$" in q["content"] and "$V(14)=290$" in q["content"]
H = 4.0 / 400  # litros a unidades del dibujo (el tanque lleno sería de 400 L)


def tanque(x0, litros, rot):
    h = litros * H
    return [poly([(x0, 0), (x0 + 3, 0), (x0 + 3, h), (x0, h)], "claro"),
            line([(x0, 4.4), (x0, 0), (x0 + 3, 0), (x0 + 3, 4.4)]),
            txt((x0 + 1.5, h / 2), f"${litros}$ L", size=17), txt((x0 + 1.5, -0.55), rot, size=15)]


fig("p4_derivada_03.png", "PC11-bb87d0ab39", DERIV, [-0.8, 9.8], [-1.3, 5.0], [
    *tanque(0, 350, "$t=10$ min"), *tanque(6, 290, "$t=14$ min"),
    *flecha((3.6, 2.2), (5.4, 2.2), 0.3), txt((4.5, 2.6), "$4$ min", size=14)])

# 4 · PC11-d9e568db54: la temperatura baja 6,5 °C por km de altura; el globo sube 0,4 km por minuto
q = pregunta("PC11-d9e568db54")
assert "$6{,}5$ °C por cada kilómetro" in q["content"] and "$0{,}4$ km por minuto" in q["content"]
fig("p4_derivada_04.png", "PC11-d9e568db54", CALIDAD, [-3.6, 7.4], [-1.0, 4.6], [
    seg((-3.2, 0), (7.0, 0)), seg((0, 0), (0, 4.0)),
    *[seg((-0.12, h), (0.12, h)) for h in (1, 2, 3)],
    *[txt((-0.25, h), f"${h}$ km", ha="right", size=14) for h in (1, 2, 3)],
    *[txt((0.3, h - 0.5), "$-6{,}5$ °C", ha="left", size=14) for h in (1, 2, 3)],
    txt((-3.0, 4.2), "por cada km de altura", ha="left", size=14),
    circ((4.2, 2.6), 0.55), seg((4.2, 2.05), (4.2, 1.6)), poly([(4.0, 1.6), (4.4, 1.6), (4.4, 1.3), (4.0, 1.3)], "gris"),
    *flecha((5.3, 1.8), (5.3, 3.3), 0.25), txt((5.55, 2.55), "sube $0{,}4$ km\npor minuto", ha="left", size=14)])

escribir(__file__, 2, figs, filas)
