"""Lote 2 del encargo 27: 11 preguntas de geometría adaptadas de un simulacro local de matemáticas
(datos y redacción cambiados), con la especificación exacta de cada figura. Cada respuesta y cada
coordenada se comprueba aquí. Las figuras son del tipo `plano` (o `plano_panels`): una lista de
primitivas en coordenadas de la figura, con la misma escala en x y en y."""
import json
from math import sqrt, pi, isclose, atan2, degrees, cos, sin, radians
from pathlib import Path

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
items, figures = [], {}


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, gen, comp, ctx, d, content, correct, wrong, figure=None):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Geometría", subtopic=sub, generico=gen, competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=FUENTE)
    if figure:
        it["image"] = figure
    items.append(it)


R = lambda v: round(v, 3)
P = lambda x, y: [R(x), R(y)]
seg = lambda a, b, **k: {"type": "segment", "from": P(*a), "to": P(*b), **k}
pt = lambda a: {"type": "point", "at": P(*a)}
txt = lambda a, s, **k: {"type": "text", "at": P(*a), "text": s, **k}
dim = lambda a, b, off, s: {"type": "dimension", "from": P(*a), "to": P(*b), "offset": P(*off), "text": s}
poly = lambda pts, fill="none", **k: {"type": "polygon", "points": [P(*p) for p in pts], "fill": fill, **k}
circ = lambda c, r, fill="none", **k: {"type": "circle", "center": P(*c), "r": R(r), "fill": fill, **k}

PITAGORAS, CARTESIANAS, PLANAS = "teoremas de Pitágoras y Tales", "coordenadas cartesianas", "figuras planas y sus medidas"

# 1 · coordenadas, sin figura
assert sqrt(9**2 + 12**2) == 15
q(CARTESIANAS, True, "formulacion", "matematico", 800,
  "En un plano cartesiano con unidades en centímetros se dibuja un círculo con centro en $(0,0)$. El punto $(9,12)$ está sobre la circunferencia del círculo. ¿Cuál es el área del círculo?",
  "$225\\pi\\ \\text{cm}^2$", ["$144\\pi\\ \\text{cm}^2$", "$81\\pi\\ \\text{cm}^2$", "$441\\pi\\ \\text{cm}^2$"])

# 2 · rombo
d1, d2 = 10, 24
lado = sqrt((d1 / 2) ** 2 + (d2 / 2) ** 2)
assert lado == 13 and 4 * lado == 52
f = fig("geometria_12_01.png", "plano", xlim=[-14, 16], ylim=[-8.5, 7], caption="Figura", primitives=[
    poly([(12, 0), (0, 5), (-12, 0), (0, -5)]),
    seg((-12, 0), (12, 0)), seg((0, 5), (0, -5)),
    dim((-12, -5), (12, -5), (0, -2), "24 cm"),
    dim((12, 5), (12, -5), (2, 0), "10 cm"),
])
q(PITAGORAS, False, "formulacion", "laboral", 850,
  "Una fábrica de cerámica hace baldosas en forma de rombo como la de la figura. Sus diagonales miden 10 cm y 24 cm. ¿Cuál es el perímetro de una baldosa?",
  "52 cm", ["26 cm", "68 cm", "34 cm"], f)

# 3 · sombras de dos edificios
h1, s1, h2 = 15, 6, 35
s2 = h2 * s1 / h1
assert s2 == 14
x2 = 20  # el segundo edificio empieza en x = 20
f = fig("geometria_12_02.png", "plano", xlim=[-3, 45], ylim=[-5, 38], primitives=[
    seg((-2, 0), (44, 0)),
    poly([(6, 0), (0, 0), (6, 15)], "claro"),
    poly([(6, 0), (11, 0), (11, 15), (6, 15)], "gris"),
    poly([(x2 + 14, 0), (x2, 0), (x2 + 14, 35)], "claro"),
    poly([(x2 + 14, 0), (x2 + 19, 0), (x2 + 19, 35), (x2 + 14, 35)], "gris"),
    dim((0, 0), (6, 0), (0, -2.2), "6 m"),
    dim((x2, 0), (x2 + 14, 0), (0, -2.2), "?"),
    dim((11, 0), (11, 15), (2, 0), "15 m"),
    dim((x2 + 19, 0), (x2 + 19, 35), (2, 0), "35 m"),
])
q("congruencia y semejanza", False, "formulacion", "comunitario", 850,
  "A la misma hora de la mañana se midieron las sombras de dos edificios, como muestra la figura. El edificio de 15 m proyecta una sombra de 6 m. ¿Cuánto mide la sombra del edificio de 35 m?",
  "14 m", ["26 m", "12,5 m", "16 m"], f)

# 4 · cilindro y su plantilla (procedimiento con un error)
# El procedimiento suma un solo círculo; la plantilla tiene dos.
for dd, aa in [(2, 5), (3, 7)]:
    paso4 = pi * (dd / 2) ** 2 + pi * dd * aa
    assert isclose(paso4, pi * dd * (dd / 4 + aa))
    correcto = 2 * pi * (dd / 2) ** 2 + pi * dd * aa
    assert not isclose(paso4, correcto)
cil = [
    {"type": "ellipse", "center": [0, 5], "width": 4, "height": 1.2},
    seg((-2, 0), (-2, 5)), seg((2, 0), (2, 5)),
    {"type": "ellipse", "center": [0, 0], "width": 4, "height": 1.2, "from": 180, "to": 360},
    {"type": "ellipse", "center": [0, 0], "width": 4, "height": 1.2, "from": 0, "to": 180, "dashed": True},
    dim((-2, 5.6), (2, 5.6), (0, 0.6), "$d$"),
    dim((-2, 0), (-2, 5), (-0.9, 0), "$a$"),
]
net = [
    circ((7.5, 7.0), 2), seg((5.5, 7.0), (9.5, 7.0)), txt((7.5, 7.35), "$d$", ha="center", va="bottom"),
    poly([(5.5, 0), (15.5, 0), (15.5, 5), (5.5, 5)]),
    circ((13.5, -2.0), 2), seg((11.5, -2.0), (15.5, -2.0)), txt((13.5, -1.65), "$d$", ha="center", va="bottom"),
    dim((5.5, 0), (5.5, 5), (-0.6, 0), "$a$"),
]
caja = [txt((17.5, 3.5), "$A_c$ = área de un círculo\n$A_r$ = área del rectángulo\n$A_T$ = área total",
            ha="left", va="center", box=True)]
f = fig("geometria_12_03.png", "plano", xlim=[-4, 26], ylim=[-4.5, 9.5], primitives=cil + net + caja)
q("sólidos y sus medidas", True, "argumentacion", "laboral", 1000,
  "La figura muestra una lata cilíndrica de diámetro $d$ y altura $a$, y su plantilla: dos círculos y un rectángulo. Para calcular el material de la lata se siguió este procedimiento. Paso 1: $A_c=\\pi\\left(\\dfrac{d}{2}\\right)^2$. Paso 2: $A_r=\\pi\\, d\\, a$. Paso 3: $A_T=A_c+A_r$. Paso 4: $A_T=\\pi\\left(\\dfrac{d}{2}\\right)^2+\\pi\\, d\\, a=\\pi\\, d\\left(\\dfrac{d}{4}+a\\right)$. ¿Qué se puede afirmar del procedimiento?",
  "Es incorrecto, porque la plantilla tiene dos círculos y el procedimiento suma el área de uno solo.",
  ["Es correcto, porque suma el área de los círculos con el área del rectángulo.",
   "Es incorrecto, porque el área de cada círculo es $\\pi d^2$.",
   "Es correcto, porque el radio de cada círculo es $\\dfrac{d}{2}$."], f)

# 5 · tangente en un triángulo rectángulo de hipotenusa 2
W = 1.0
base = sqrt(4 - W ** 2)
A, B, C = (0, 0), (base, 0), (base, W)
assert isclose(sqrt(base ** 2 + W ** 2), 2)
# α está en C, entre el cateto vertical (W, adyacente) y la hipotenusa; el opuesto es la base.
assert isclose(base / W, sqrt(4 - W ** 2) / W)
ang_hyp = degrees(atan2(A[1] - C[1], A[0] - C[0]))  # dirección de C hacia A
f = fig("geometria_12_04.png", "plano", xlim=[-0.3, 2.3], ylim=[-0.25, 1.25], primitives=[
    poly([A, B, C]),
    {"type": "arc", "center": P(*C), "r": 0.18, "from": R(ang_hyp), "to": 270},
    txt((C[0] - 0.1, C[1] - 0.28), "$\\alpha$", ha="center", va="center"),
    txt((base / 2 - 0.08, W / 2 + 0.1), "2", ha="center", va="center"),
    dim(B, C, (0.15, 0), "$W$"),
])
q(PITAGORAS, False, "formulacion", "matematico", 1000,
  "En el triángulo rectángulo de la figura la hipotenusa mide 2 y el cateto vertical mide $W$. ¿Qué expresión es igual a la tangente del ángulo $\\alpha$?",
  "$\\dfrac{\\sqrt{4-W^2}}{W}$", ["$\\dfrac{W}{\\sqrt{4-W^2}}$", "$\\dfrac{2}{W}$", "$\\dfrac{\\sqrt{4+W^2}}{W}$"], f)

# 6 · rectángulo con un semicírculo recortado
# perímetro de la zona sombreada: base x + dos lados 2x + medio círculo de diámetro x
for x in (1, 3):
    per = x + 2 * (2 * x) + pi * x / 2
    assert isclose(per, x * (5 + pi / 2))
f = fig("geometria_12_05.png", "plano", xlim=[-1.5, 2.5], ylim=[-0.3, 2.5], caption="Figura", primitives=[
    poly([(0, 0), (1, 0), (1, 2), (0, 2)], "gris"),
    {"type": "sector", "center": [0.5, 2], "r": 0.5, "from": 180, "to": 360, "fill": "blanco"},
    dim((0, 2), (1, 2), (0, 0.18), "$x$"),
    dim((0, 0), (0, 2), (-0.22, 0), "$2x$"),
])
q(PLANAS, True, "formulacion", "matematico", 950,
  "La figura sombreada se obtuvo al recortar un semicírculo de un rectángulo de base $x$ y altura $2x$. El diámetro del semicírculo es el lado de arriba del rectángulo. ¿Cuál es el perímetro de la figura sombreada?",
  "$x\\left(5+\\dfrac{\\pi}{2}\\right)$",
  ["$x\\left(6+\\dfrac{\\pi}{2}\\right)$", "$x\\left(5+\\pi\\right)$", "$x\\left(3+\\dfrac{\\pi}{2}\\right)$"], f)

# 7 · anillo en el plano cartesiano
r_in, r_out = 1, 3
f = fig("geometria_12_06.png", "plano", xlim=[-4, 4], ylim=[-4, 4], caption="Figura",
        axes={"step": 1, "grid": True, "x_label": "x (cm)", "y_label": "y (cm)"},
        primitives=[circ((0, 0), r_out, "gris"), circ((0, 0), r_in, "blanco")])
# Condición 1 bien (r = 1); condición 2 usa 3 sin elevar al cuadrado.
assert r_in ** 2 == 1 and r_out ** 2 == 9
q(CARTESIANAS, True, "argumentacion", "matematico", 1050,
  "Un estudiante dibujó el anillo sombreado de la figura. Los puntos $(x,y)$ de un círculo de radio $r$ con centro en $(0,0)$ cumplen $x^2+y^2\\le r^2$. El estudiante dice que los puntos del anillo cumplen dos condiciones. Condición 1: $x^2+y^2\\ge 1$. Condición 2: $x^2+y^2\\le 3$. Su afirmación es incorrecta. ¿Por qué?",
  "En la condición 2 falta elevar al cuadrado el radio del círculo grande.",
  ["En la condición 1 el radio del círculo pequeño debería ser el doble.",
   "En la condición 2 el radio del círculo grande debería ser la mitad.",
   "En la condición 1 se usó el diámetro del círculo pequeño y no su radio."], f)

# 8 · cometa hexagonal recortada de un molde circular
lado_h = 30
assert lado_h ** 2 == 900 and isclose((lado_h * sqrt(3) / 2) ** 2, 675)  # 675: círculo inscrito; 225: radio a/2
hexa = lambda cx, s: [(cx + s * cos(radians(60 * k)), s * sin(radians(60 * k))) for k in range(6)]
H1, H2 = hexa(0, 3), hexa(8.5, 3)
ap = 3 * sqrt(3) / 2
f1 = [poly(H1)] + [seg((0, 0), v) for v in H1] + [
    pt((0, 0)),
    seg((0, 0), (0, -ap), dashed=True), txt((0.25, -ap / 2), "$h$", ha="left", va="center"),
    {"type": "arc", "center": P(*H1[3]), "r": 0.45, "from": -60, "to": 60},
    txt((H1[3][0] + 0.6, 0.12), "120°", ha="left", va="bottom"),
    {"type": "arc", "center": P(*H1[4]), "r": 0.45, "from": 0, "to": 60},
    txt((H1[4][0] + 0.55, H1[4][1] + 0.2), "60°", ha="left", va="center"),
    dim(H1[4], H1[5], (0, -0.55), "$a$"),
    txt((0, -3.9), "Figura 1", ha="center", va="top", bold=True),
]
f2 = [circ((8.5, 0), 3), poly(H2), pt((8.5, 0))] + [seg((8.5, 0), v, dashed=True) for v in H2] + [
    txt((8.5, -3.9), "Figura 2", ha="center", va="top", bold=True)]
f = fig("geometria_12_07.png", "plano", xlim=[-3.8, 12.3], ylim=[-4.6, 3.4], primitives=f1 + f2)
q("polígonos y pirámides", False, "formulacion", "personal", 1000,
  "Un niño quiere construir una cometa con forma de hexágono regular de lado $a=30$ cm, como el de la Figura 1. El material solo se vende en láminas circulares, así que debe recortar la cometa de un círculo, como en la Figura 2. ¿Cuál es el área del círculo más pequeño del que puede recortar la cometa?",
  "$900\\pi\\ \\text{cm}^2$", ["$675\\pi\\ \\text{cm}^2$", "$225\\pi\\ \\text{cm}^2$", "$3600\\pi\\ \\text{cm}^2$"], f)

# 9 · desplazamientos en una viga (Tales)
izq, der, a1, a2 = 4, 13, 24, 12
pp = izq + (der - izq) * a1 / (a1 + a2)
assert pp == 10
f = fig("geometria_12_08.png", "plano", xlim=[-5, 41], ylim=[-15, 4.5], caption="Figura", primitives=[
    poly([(0, 0), (36, 0), (36, -13), (0, -4)]),
    seg((24, 0), (24, -10)), pt((24, 0)), pt((24, -10)),
    txt((23.3, -0.6), "$P$", ha="right", va="top"), txt((23.3, -10.6), "$P'$", ha="right", va="top"),
    dim((0, 0), (24, 0), (0, 1.8), "24 cm"), dim((24, 0), (36, 0), (0, 1.8), "12 cm"),
    dim((0, 0), (0, -4), (-1.8, 0), "4 cm"), dim((36, 0), (36, -13), (1.8, 0), "13 cm"),
])
q(PITAGORAS, False, "formulacion", "laboral", 1050,
  "Una ingeniera dibujó el esquema de la figura para estudiar cómo se desplaza una viga. El borde de abajo es un segmento recto. ¿Cuál es la distancia entre los puntos $P$ y $P'$?",
  "10 cm", ["8,5 cm", "9 cm", "13 cm"], f)

# 10 · recorrido del pirata, sin figura
norte, oeste, sur, este = 9, 3, 3, 11
dy, dx = norte - sur, este - oeste
assert (dx, dy) == (8, 6) and sqrt(dx ** 2 + dy ** 2) == 10
q(CARTESIANAS, True, "formulacion", "personal", 900,
  "Un mapa del tesoro dice: camine 9 metros al norte, luego 3 metros al occidente, luego 3 metros al sur y por último 11 metros al oriente. Al terminar, ¿a qué distancia en línea recta está el buscador de su punto de partida?",
  "10 m", ["14 m", "12 m", "26 m"])

# 11 · construcción con regla y compás de una paralela
Q, Pp = (0.0, 0.0), (-1.6, 1.2)
QP = sqrt((Pp[0] - Q[0]) ** 2 + (Pp[1] - Q[1]) ** 2)
assert isclose(QP, 2)
Rr, Rq = (Q[0] - QP, 0.0), (Q[0] + QP, 0.0)  # R y R' en la recta m (y = 0)
RP = sqrt((Pp[0] - Rr[0]) ** 2 + (Pp[1] - Rr[1]) ** 2)


def cortes(c1, r1, c2, r2):
    dx_, dy_ = c2[0] - c1[0], c2[1] - c1[1]
    d = sqrt(dx_ ** 2 + dy_ ** 2)
    a = (r1 ** 2 - r2 ** 2 + d ** 2) / (2 * d)
    h = sqrt(r1 ** 2 - a ** 2)
    mx, my = c1[0] + a * dx_ / d, c1[1] + a * dy_ / d
    return (mx - h * dy_ / d, my + h * dx_ / d), (mx + h * dy_ / d, my - h * dx_ / d)


CAJA = (-4.0, 4.0, -2.7, 3.9)  # las rectas se cortan a este rectángulo, dentro de cada gráfica


def recta(a, b):
    """Los extremos de la recta por a y b dentro de CAJA (sale como un segmento)."""
    x0, x1, y0, y1 = CAJA
    dx_, dy_ = b[0] - a[0], b[1] - a[1]
    ts = []
    for lo, hi, p, d in ((x0, x1, a[0], dx_), (y0, y1, a[1], dy_)):
        if abs(d) > 1e-12:
            ts += [(lo - p) / d, (hi - p) / d]
    pts = [(a[0] + t * dx_, a[1] + t * dy_) for t in ts]
    pts = sorted({(R(x), R(y)) for x, y in pts if x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9})
    assert len(pts) == 2
    return pts


def recta_n(a, b, nombre="$n$"):
    p0, p1 = recta(a, b)
    e = p0 if abs(p0[1]) > abs(p1[1]) + 0.01 else p1  # el nombre va en el extremo más lejos de m
    ha = "left" if e is p0 else "right"
    return [seg(p0, p1), txt((e[0] + (0.1 if e is p0 else -0.1), e[1] + 0.12), nombre, ha=ha, va="bottom")]


S, T = cortes(Pp, QP, Q, RP)
S, T = (S, T) if S[1] > T[1] else (T, S)
assert isclose(S[1], Pp[1]) and isclose(S[0] - Pp[0], Q[0] - Rr[0])  # PS paralelo a m y PS = RQ
J1, J2 = cortes(Q, QP, Pp, QP)
J = J1 if J1[0] > J2[0] else J2  # corte de j y k a la derecha
assert not isclose(J[1], Pp[1])


def base_panel():
    m0, m1 = recta((-1, 0), (1, 0))
    return [seg(m0, m1), txt((3.9, -0.15), "$m$", ha="right", va="top"),
            seg(Q, Pp), pt(Q), pt(Pp), pt(Rr), pt(Rq),
            txt((Q[0] + 0.12, Q[1] - 0.15), "$Q$", ha="left", va="top"),
            txt((Pp[0] - 0.12, Pp[1] + 0.1), "$P$", ha="right", va="bottom"),
            txt((Rr[0] - 0.12, Rr[1] - 0.12), "$R$", ha="right", va="top"),
            txt((Rq[0] + 0.12, Rq[1] + 0.1), "$R'$", ha="left", va="bottom"),
            circ(Q, QP), txt((Q[0] + 1.5, Q[1] - 1.5), "$j$", ha="left", va="top"),
            circ(Pp, QP), txt((Pp[0] - 1.45, Pp[1] + 1.45), "$k$", ha="right", va="bottom")]


def con_l(centro):
    return [circ(centro, RP), txt((centro[0] + 0.5, centro[1] - RP - 0.05), "$l$", ha="left", va="top")]


def marca(p, s, abajo=False):
    return [pt(p), txt((p[0] + 0.12, p[1] + (-0.15 if abajo else 0.12)), s, ha="left", va="top" if abajo else "bottom")]


# Gráfica 1: l con centro en P en vez de Q; k y l son concéntricas y no se cortan, y n pasa por P y R'
assert RP < QP
G1 = base_panel() + [circ(Pp, RP), txt((Pp[0] + 0.35, Pp[1] + RP + 0.02), "$l$", ha="left", va="bottom")]
G1 += recta_n(Pp, Rq)
# Gráfica 2: sin la circunferencia l; n pasa por P y por un corte de j y k
G2 = base_panel() + marca(J, "$T$") + recta_n(Pp, J)
# Gráfica 3: la construcción correcta
G3 = base_panel() + con_l(Q) + marca(S, "$S$") + marca(T, "$T$", abajo=True) + recta_n(Pp, S)
# Gráfica 4: todo bien, pero n pasa por P y T
G4 = base_panel() + con_l(Q) + marca(S, "$S$") + marca(T, "$T$", abajo=True) + recta_n(Pp, T)
pend = lambda a, b: (b[1] - a[1]) / (b[0] - a[0])
assert isclose(pend(Pp, S), 0, abs_tol=1e-12)
assert all(abs(pend(Pp, X)) > 0.2 for X in (Rq, J, T))  # en las otras tres n no es paralela a m
lim = dict(xlim=[-4.2, 4.2], ylim=[-2.9, 4.1])
f = fig("geometria_12_09.png", "plano_panels", columns=2, panels=[
    {"label": f"Gráfica {i}", **lim, "primitives": g} for i, g in enumerate((G1, G2, G3, G4), 1)])
q("paralelismo y perpendicularidad", True, "interpretacion", "matematico", 1100,
  "Para trazar con regla y compás una recta paralela a la recta $m$ que pase por el punto $P$ se siguen estos pasos. 1) Se marca un punto $Q$ en la recta $m$. 2) Se traza el segmento $QP$. 3) Se traza la circunferencia $j$ con centro en $Q$ y radio $QP$, que corta a $m$ en $R$ y $R'$. 4) Se traza la circunferencia $k$ con centro en $P$ y radio $QP$. 5) Se traza la circunferencia $l$ con centro en $Q$ y radio $RP$, que corta a $k$ en $S$ y $T$. 6) Se traza la recta $n$ que pasa por $P$ y $S$. ¿En cuál de las gráficas la construcción está hecha como dicen los pasos?",
  "Gráfica 3", ["Gráfica 1", "Gráfica 2", "Gráfica 4"], f)

out = {"lote": 2, "archivo_banco": "items/source/saber11/geometria_12.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote2.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
