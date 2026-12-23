"""Lote 7 del encargo 27: 8 preguntas de geometría adaptadas de un cuadernillo de admisión
universitaria y de un simulacro local (datos y redacción cambiados), con la especificación exacta de
cada figura. Cada respuesta y cada coordenada se comprueba aquí. Solo usa los tipos `plano` de los
lotes 2, 5 y 6: no hay nada nuevo que programar."""
import json
from fractions import Fraction as F
from math import sqrt, isclose, atan2, degrees, cos, sin, radians
from pathlib import Path

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
FUENTE_U = "Adaptada de un cuadernillo de admisión universitaria, con datos y redacción cambiados"
items, figures = [], {}
GEN = {"congruencia y semejanza": False, "polígonos y pirámides": False, "coordenadas cartesianas": True,
       "sólidos y sus medidas": True, "transformaciones en el plano": False}


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, comp, ctx, d, content, correct, wrong, figure=None, fuente=FUENTE_U):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Geometría", subtopic=sub, generico=GEN[sub], competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=fuente)
    if figure:
        it["image"] = figure
    items.append(it)


R = lambda v: round(v, 3)
P = lambda x, y: [R(x), R(y)]
txt = lambda a, s, **k: {"type": "text", "at": P(*a), "text": s, **k}
pt = lambda a: {"type": "point", "at": P(*a)}
seg = lambda a, b, **k: {"type": "segment", "from": P(*a), "to": P(*b), **k}
poly = lambda pts, fill="none", **k: {"type": "polygon", "points": [P(*p) for p in pts], "fill": fill, **k}
ang = lambda a, b: degrees(atan2(b[1] - a[1], b[0] - a[0])) % 360
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def angulo(v, a, b):
    """Medida del ángulo en v entre los rayos v→a y v→b."""
    d = abs(ang(v, a) - ang(v, b)) % 360
    return min(d, 360 - d)


def marca(v, a, b, r, etiqueta, rt):
    """Arco del ángulo en v entre v→a y v→b, y su número en la bisectriz."""
    t1, t2 = ang(v, a), ang(v, b)
    if (t2 - t1) % 360 > 180:
        t1, t2 = t2, t1
    mid = radians(t1 + ((t2 - t1) % 360) / 2)
    return [{"type": "arc", "center": P(*v), "r": r, "from": R(t1), "to": R(t1 + (t2 - t1) % 360)},
            txt((v[0] + rt * cos(mid), v[1] + rt * sin(mid)), etiqueta, ha="center", va="center", size=13)]


# 1 · paralelogramo con una diagonal
A, D, B, C = (0, 0), (7, 0), (2, 3.5), (9, 3.5)
Fp, E = lerp(A, C, 0.3), lerp(A, C, 0.7)
dist = lambda p, q_: sqrt((p[0] - q_[0]) ** 2 + (p[1] - q_[1]) ** 2)
assert isclose(dist(B, Fp), dist(E, D)) and isclose(dist(A, E), dist(C, Fp))
a1, a2 = angulo(Fp, B, A), angulo(E, D, C)           # ∠1 en F (entre FB y FA), ∠2 en E (entre ED y EC)
a3, a4 = angulo(A, B, C), angulo(C, D, A)            # ∠3 en A (BA con AC), ∠4 en C (DC con CA)
a5, a6 = angulo(C, B, A), angulo(A, D, C)            # ∠5 en C (BC con CA), ∠6 en A (DA con AC)
assert isclose(a1, a2) and isclose(a3, a4)
assert not isclose(a1, a5) and not isclose(a4, a2) and not isclose(a3, a5)
f1 = fig("geometria_13_01.png", "plano", xlim=[-1.2, 10.4], ylim=[-1.0, 4.6], caption="Figura", primitives=[
    poly([A, D, C, B]), seg(A, C), seg(B, Fp), seg(D, E),
    *marca(Fp, B, A, 0.45, "1", 0.75), *marca(E, D, C, 0.45, "2", 0.75),
    *marca(A, B, C, 0.7, "3", 1.0), *marca(C, D, A, 0.7, "4", 1.0),
    *marca(C, B, A, 1.1, "5", 1.4), *marca(A, D, C, 1.1, "6", 1.45),
    txt((A[0] - 0.15, A[1] - 0.15), "$A$", ha="right", va="top"), txt((B[0] - 0.1, B[1] + 0.12), "$B$", ha="right", va="bottom"),
    txt((C[0] + 0.12, C[1] + 0.1), "$C$", ha="left", va="bottom"), txt((D[0] + 0.12, D[1] - 0.15), "$D$", ha="left", va="top"),
    txt((Fp[0] + 0.15, Fp[1] - 0.2), "$F$", ha="left", va="top"), txt((E[0] - 0.1, E[1] + 0.2), "$E$", ha="right", va="bottom"),
])
q("congruencia y semejanza", "argumentacion", "matematico", 1150,
  "En la figura, $F$ y $E$ están sobre el segmento $AC$, $BF\\cong ED$, $AE\\cong CF$ y $\\angle 1\\cong\\angle 2$. ¿Qué se puede afirmar con certeza?",
  "$\\angle 3\\cong\\angle 4$", ["$\\angle 1\\cong\\angle 5$", "$\\angle 4\\cong\\angle 2$", "$\\angle 3\\cong\\angle 5$"], f1)

# 2 · hexágono en triángulos, sin figura
assert 6 * 60 == 360
q("polígonos y pirámides", "formulacion", "matematico", 850,
  "Si en un hexágono regular se trazan las tres diagonales que pasan por su centro, ¿cuántos triángulos equiláteros quedan formados?",
  "6", ["3", "4", "12"])

# 3 · ángulo interno del octágono, sin figura
assert F(180 * (8 - 2), 8) == 135
q("polígonos y pirámides", "formulacion", "matematico", 900,
  "¿Cuánto mide cada uno de los ángulos internos de un octágono regular?",
  "135°", ["120°", "108°", "145°"])

# 4 · octaedro, sin figura
q("polígonos y pirámides", "interpretacion", "matematico", 950,
  "Un octaedro regular se puede armar pegando, por sus bases, dos pirámides iguales. ¿Qué forma tiene la base de cada pirámide y qué forma tienen sus caras laterales?",
  "Base cuadrada y caras de triángulos equiláteros",
  ["Base triangular y caras de triángulos isósceles", "Base cuadrada y caras de triángulos rectángulos",
   "Base triangular y caras de triángulos rectángulos"])

# 5 · triángulo equilátero en el plano
Ae, Be = (-2, 0), (2, 0)
Ce = (0, 2 * sqrt(3))
assert isclose(dist(Ae, Be), dist(Ae, Ce)) and isclose(dist(Be, Ce), 4)
f5 = fig("geometria_13_02.png", "plano", xlim=[-3.5, 3.5], ylim=[-1.0, 4.4], caption="Figura",
         axes={"step": 1, "grid": False, "numbers": False, "x_label": "$x$", "y_label": "$y$"},
         primitives=[poly([Ae, Be, Ce]), pt(Ae), pt(Be), pt(Ce),
                     txt((Ae[0], Ae[1] - 0.2), "$A$", ha="center", va="top"), txt((Be[0], Be[1] - 0.2), "$B$", ha="center", va="top"),
                     txt((Ce[0] + 0.2, Ce[1] + 0.05), "$C$", ha="left", va="bottom"),
                     txt((Ae[0] - 0.15, Ae[1] + 0.2), "$(-2,0)$", ha="right", va="bottom")])
q("coordenadas cartesianas", "formulacion", "matematico", 1000,
  "El triángulo $ABC$ de la figura es equilátero, $A=(-2,0)$, $B$ está sobre el eje $x$ y $C$ sobre el eje $y$. ¿Cuáles son las coordenadas de $C$?",
  "$(0,\\,2\\sqrt{3})$", ["$(0,\\,2)$", "$(0,\\,\\sqrt{3})$", "$(2\\sqrt{3},\\,0)$"], f5)

# 6 · cono, cilindro y esfera del mismo radio
r = 1
Cv, Dv, Ev = F(1, 3) * 2 * r ** 3, 2 * r ** 3, F(4, 3) * r ** 3        # en unidades de π
assert Cv + Ev == Dv and Cv + Dv != Ev and 2 * Cv != Dv and Dv != 2 * Ev
el = lambda c, w, h, **k: {"type": "ellipse", "center": P(*c), "width": w, "height": h, **k}
f6 = fig("geometria_13_03.png", "plano", xlim=[-2.0, 9.6], ylim=[-1.2, 3.0], primitives=[
    # cono
    seg((-1, 0), (0, 2)), seg((1, 0), (0, 2)), el((0, 0), 2, 0.5, **{"from": 180, "to": 360}),
    el((0, 0), 2, 0.5, **{"from": 0, "to": 180}, dashed=True), seg((0, 0), (1, 0), dashed=True),
    txt((0.5, 0.05), "$r$", ha="center", va="bottom"),
    {"type": "dimension", "from": [-1, 0], "to": [-1, 2], "offset": [-0.35, 0], "text": "$2r$"},
    txt((0, -0.55), "Cono", ha="center", va="top", bold=True),
    # cilindro
    el((4, 2), 2, 0.5), seg((3, 0), (3, 2)), seg((5, 0), (5, 2)), el((4, 0), 2, 0.5, **{"from": 180, "to": 360}),
    el((4, 0), 2, 0.5, **{"from": 0, "to": 180}, dashed=True), seg((4, 0), (5, 0), dashed=True),
    txt((4.5, 0.05), "$r$", ha="center", va="bottom"),
    {"type": "dimension", "from": [3, 0], "to": [3, 2], "offset": [-0.35, 0], "text": "$2r$"},
    txt((4, -0.55), "Cilindro", ha="center", va="top", bold=True),
    # esfera
    {"type": "circle", "center": [8, 1], "r": 1, "fill": "none"}, el((8, 1), 2, 0.5, **{"from": 180, "to": 360}),
    el((8, 1), 2, 0.5, **{"from": 0, "to": 180}, dashed=True), seg((8, 1), (9, 1), dashed=True), pt((8, 1)),
    txt((8.5, 1.05), "$r$", ha="center", va="bottom"), txt((8, -0.55), "Esfera", ha="center", va="top", bold=True),
])
q("sólidos y sus medidas", "argumentacion", "matematico", 1100,
  "Un cono de volumen $C$, un cilindro de volumen $D$ y una esfera de volumen $E$ tienen el mismo radio $r$, y la altura del cono y la del cilindro es igual al diámetro de la esfera, como en la figura. ¿Qué igualdad es correcta?",
  "$C+E=D$", ["$C+D=E$", "$2C=D$", "$D=2E$"], f6)

# 7 · traslación de cuatro puntos
pts7 = {"P": (1, 2), "Q": (3, 4), "R": (5, 1), "S": (2, -1)}
mov = lambda p: (p[0] - 3, p[1] - 2)
nuevos = [mov(p) for p in pts7.values()]
assert nuevos == [(-2, 0), (0, 2), (2, -1), (-1, -3)]
fmt = lambda lst: "; ".join(f"$({x},\\,{y})$" for x, y in lst)
mal1 = [(p[0] + 3, p[1] - 2) for p in pts7.values()]         # a la derecha
mal2 = [(p[0] - 2, p[1] - 3) for p in pts7.values()]         # cambia los dos números
mal3 = [(p[0] - 3, p[1] + 2) for p in pts7.values()]         # hacia arriba
f7 = fig("geometria_13_04.png", "plano", xlim=[-1, 6.5], ylim=[-2, 5.5], caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[x for k, p in pts7.items() for x in (pt(p), txt((p[0] + 0.15, p[1] + 0.12), f"${k}$", ha="left", va="bottom"))])
q("transformaciones en el plano", "formulacion", "matematico", 950,
  "Los puntos $P$, $Q$, $R$ y $S$ de la figura se trasladan 3 unidades a la izquierda y 2 unidades hacia abajo. ¿Cuáles son las coordenadas de los puntos nuevos, en el mismo orden?",
  fmt(nuevos), [fmt(mal1), fmt(mal2), fmt(mal3)], f7)

# 8 · reflexión y traslación de un cuadrado
cuad = [(1, 4), (2, 7), (5, 6), (4, 3)]
lados = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(cuad, cuad[1:] + cuad[:1])]
assert all(dx * dx + dy * dy == 10 for dx, dy in lados) and lados[0][0] * lados[1][0] + lados[0][1] * lados[1][1] == 0
refl = [(x, 2 - y) for x, y in cuad]                          # reflexión respecto a y = 1
final = [(x - 2, y) for x, y in refl]                         # 2 unidades a la izquierda
assert final == [(-1, -2), (0, -5), (3, -4), (2, -1)]
for malo in [(2, -5), (-1, 4), (4, -1)]:
    assert malo not in final
f8 = fig("geometria_13_05.png", "plano", xlim=[-1, 7], ylim=[-1, 8], caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[poly(cuad, "claro"), *[pt(p) for p in cuad]])
q("transformaciones en el plano", "formulacion", "matematico", 1050,
  "El cuadrado de la figura se refleja respecto a la recta $y=1$ y después se traslada 2 unidades a la izquierda. ¿Cuál de estos puntos es un vértice de la figura obtenida?",
  "$(0,\\,-5)$", ["$(2,\\,-5)$", "$(-1,\\,4)$", "$(4,\\,-1)$"], f8, fuente=FUENTE)

out = {"lote": 7, "archivo_banco": "items/source/saber11/geometria_13.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote7.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
