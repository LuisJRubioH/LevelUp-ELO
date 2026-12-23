"""Lote 6 del encargo 27: 7 preguntas de álgebra y cálculo (parábolas, funciones crecientes, regiones
del plano, funciones por tramos y una función escalonada) adaptadas de un cuadernillo de admisión
universitaria y de una prueba de competencias genéricas (datos y redacción cambiados), con la
especificación exacta de cada figura. Cada respuesta y cada punto se calcula y se comprueba aquí."""
import json
from math import isclose, ceil, sqrt
from pathlib import Path

FUENTE_U = "Adaptada de un cuadernillo de admisión universitaria, con datos y redacción cambiados"
FUENTE_T = "Adaptada de una prueba de competencias genéricas, con datos y redacción cambiados"
items, figures = [], {}
FUNC, LIN = "funciones y sus gráficas", "relaciones lineales y razones de cambio"
GEN = {FUNC: False, LIN: True}


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, comp, ctx, d, content, correct, wrong, figure=None, fuente=FUENTE_U):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Álgebra y cálculo", subtopic=sub, generico=GEN[sub], competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=fuente)
    if figure:
        it["image"] = figure
    items.append(it)


R = lambda v: round(v, 3)
P = lambda x, y: [R(x), R(y)]
txt = lambda a, s, **k: {"type": "text", "at": P(*a), "text": s, **k}
pt = lambda a, abierto=False: {"type": "point", "at": P(*a), **({"open": True} if abierto else {})}
seg = lambda a, b, **k: {"type": "segment", "from": P(*a), "to": P(*b), **k}


def curva(f, x0, x1, ylim, pasos=160):
    xs = [x0 + (x1 - x0) * k / pasos for k in range(pasos + 1)]
    pts = [P(x, f(x)) for x in xs if ylim[0] <= f(x) <= ylim[1]]
    paso = (x1 - x0) / pasos
    assert all(isclose(b[0] - a[0], paso, abs_tol=2e-3) for a, b in zip(pts, pts[1:])), "la curva sale y vuelve a entrar"
    return {"type": "polyline", "points": pts}


# 1 · dos parábolas, sin figura
P1 = lambda x: x * x + 4 * x + 6
Q1 = lambda x: x * x - 2 * x + 2
assert all(P1(x) == (x + 2) ** 2 + 2 for x in range(-5, 6)) and all(Q1(x) == (x - 1) ** 2 + 1 for x in range(-5, 6))
# vértices (−2, 2) y (1, 1): P está a la izquierda (II) y más arriba (IV); no coinciden (I)
q(FUNC, "argumentacion", "matematico", 1100,
  "Sea $P$ la gráfica de $y=x^2+4x+6$ y sea $Q$ la gráfica de $y=x^2-2x+2$, dibujadas en el mismo plano. Considera estas afirmaciones. I: $P$ y $Q$ coinciden. II: $P$ está a la izquierda de $Q$. III: $P$ está a la derecha de $Q$. IV: $P$ está más arriba que $Q$. V: $P$ está más abajo que $Q$. ¿Cuáles son verdaderas?",
  "II y IV", ["Solo I", "II y V", "III y IV"], fuente=FUENTE_U)

# 2 · función creciente
X, Y = [-3, 3], [-3, 3]
ejes0 = {"step": 1, "grid": False, "numbers": False, "x_label": "$x$", "y_label": "$y$"}
crec = lambda x: 0.1 * x ** 3 + 0.4 * x
assert all(crec(a) < crec(b) for a, b in zip([k / 10 for k in range(-30, 30)], [k / 10 for k in range(-29, 31)]))
graf = {1: lambda x: 0.6 * x * x - 1.5, 2: lambda x: 1.5 - 0.8 * x, 3: crec, 4: lambda x: 1.2}
assert graf[1](-1) > graf[1](0) and graf[2](0) > graf[2](1) and graf[4](0) == graf[4](1)
f2 = fig("algebra_calculo_14_01.png", "plano_panels", columns=2, panels=[
    {"label": f"Gráfica {k}", "xlim": X, "ylim": Y, "axes": ejes0, "primitives": [curva(f, -2.8, 2.8, [-2.8, 2.8])]}
    for k, f in graf.items()])
q(FUNC, "interpretacion", "matematico", 900,
  "Una función $f$ es creciente si $f(x_1)<f(x_2)$ siempre que $x_1<x_2$. ¿Cuál de las gráficas representa una función creciente?",
  "Gráfica 3", ["Gráfica 1", "Gráfica 2", "Gráfica 4"], f2)

# 3 · región del plano
Xr, Yr = [-3, 3], [-1.5, 4.5]
ejes1 = {"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"}
regiones = {
    1: ([(-2, 0), (0, 0), (0, 2)], lambda x: x + 2),                 # se queda en x ≤ 0
    2: ([(-2, 0), (1, 0), (1, 3)], lambda x: x + 2),                 # la correcta
    3: ([(-2, 0), (1, 0), (1, 2), (0, 2)], lambda x: x + 2),         # le corta el techo en y = 2
    4: ([(-2, 0), (1, 0), (1, 1), (-2, 4)], lambda x: -x + 2),       # debajo de y = −x + 2
}
ok = regiones[2][0]
assert all(-2 <= x <= 1 and 0 <= y <= x + 2 for x, y in ok) and (1, 3) in ok
def recta_en(f, ylim=(-1.4, 4.4), x0=-2.9, x1=2.9, pasos=580):
    xs = [x0 + (x1 - x0) * k / pasos for k in range(pasos + 1)]
    dentro = [x for x in xs if ylim[0] <= f(x) <= ylim[1]]
    return seg((dentro[0], f(dentro[0])), (dentro[-1], f(dentro[-1])))


paneles = [{"label": f"Gráfica {k}", "xlim": Xr, "ylim": Yr, "axes": ejes1,
            "primitives": [{"type": "polygon", "points": [P(*p) for p in poly], "fill": "claro"}, recta_en(linea)]}
           for k, (poly, linea) in regiones.items()]
f3 = fig("algebra_calculo_14_02.png", "plano_panels", columns=2, panels=paneles)
q(LIN, "interpretacion", "matematico", 1000,
  "¿En cuál de las gráficas la parte sombreada es el conjunto $S=\\{(x,y):\\ -2\\le x\\le 1,\\ 0\\le y\\le x+2\\}$?",
  "Gráfica 2", ["Gráfica 1", "Gráfica 3", "Gráfica 4"], f3)

# 4 · dos funciones en el mismo plano
f = lambda x: x * x - 4
g = lambda x: -x * x + 2 * x + 3
assert f(2) == 0 and g(3) == 0                                       # I verdadera
assert not f(0) > g(0)                                               # II falsa
assert all(g(x / 10) > f(x / 10) for x in range(-10, 21))           # III verdadera en [−1, 2]
assert f(-2) == f(2) == 0 and g(-1) == g(3) == 0                     # IV falsa: cada una corta dos veces
assert not f(1) > g(1)                                               # V falsa
Xf, Yf = [-5, 6], [-5, 6]
f4 = fig("algebra_calculo_14_03.png", "plano", xlim=Xf, ylim=Yf, caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[curva(f, -3.2, 3.2, [-4.8, 5.8]), curva(g, -1.8, 3.8, [-4.8, 5.8]),
                     txt((-3.05, 5.2), "$f$", ha="right", va="center", size=16),
                     txt((1.0, 4.35), "$g$", ha="center", va="bottom", size=16)])
q(FUNC, "interpretacion", "matematico", 1100,
  "La figura muestra las gráficas de dos funciones, $f$ y $g$. Considera estas afirmaciones. I: $f(2)=g(3)=0$. II: $f(0)>g(0)$. III: $g(x)>f(x)$ para todo $x$ del intervalo $[-1,2]$. IV: $f$ y $g$ cortan el eje $x$ en un solo punto cada una. V: $f(1)>g(1)$. ¿Cuáles son verdaderas?",
  "I y III", ["Solo I", "II y IV", "III y V"], f4)

# 5 · función por tramos
Xt, Yt = [-1, 4], [-1.6, 3]
ejes2 = {"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"}
tramo = lambda x: 2 - x if 0 <= x <= 2 else 1
assert tramo(0) == 2 and tramo(2) == 0 and tramo(2.5) == 1
casos = {
    1: [seg((0, 2), (2, 0)), seg((2, 0), (3, -1)), pt((0, 2)), pt((3, -1), True)],                  # la recta sigue bajando
    2: [seg((0, 0), (2, 2)), seg((2, 1), (3.8, 1)), pt((0, 0)), pt((2, 2)), pt((2, 1), True)],      # recta al revés
    3: [seg((0, 2), (2, 0)), seg((2, 1), (3.8, 1)), pt((0, 2)), pt((2, 0)), pt((2, 1), True)],      # la correcta
    4: [seg((0, 2), (2, 0)), seg((2, 1), (3.8, 1)), pt((0, 2)), pt((2, 0), True), pt((2, 1))],      # abierto y cerrado al revés
}
f5 = fig("algebra_calculo_14_04.png", "plano_panels", columns=2, panels=[
    {"label": f"Gráfica {k}", "xlim": Xt, "ylim": Yt, "axes": ejes2, "primitives": prim} for k, prim in casos.items()])
q(FUNC, "interpretacion", "matematico", 1050,
  "La función $f$ está definida así: $f(x)=2-x$ si $0\\le x\\le 2$, y $f(x)=1$ si $x>2$. En las gráficas, un punto relleno pertenece a la gráfica y un punto vacío no. ¿Cuál gráfica representa bien a $f$?",
  "Gráfica 3", ["Gráfica 1", "Gráfica 2", "Gráfica 4"], f5)

# 6 · desigualdad lineal
Xd, Yd = [-4, 4], [-8, 4]
ejes3 = {"step": 2, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"}
caja = (-3.8, 3.8, -7.8, 3.8)


def debajo(m, b, arriba=False):
    """La parte de la caja que queda debajo (o encima) de y = m x + b, recortada a la caja."""
    x0, x1, y0, y1 = caja
    box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    dentro = (lambda p: p[1] >= m * p[0] + b) if arriba else (lambda p: p[1] <= m * p[0] + b)
    out = []
    for i, cur in enumerate(box):
        prev = box[i - 1]
        if dentro(cur) != dentro(prev):          # el borde cruza la recta: agrega el corte
            (xa, ya), (xb, yb) = prev, cur
            fa, fb = ya - (m * xa + b), yb - (m * xb + b)
            t = fa / (fa - fb)
            out.append((xa + t * (xb - xa), ya + t * (yb - ya)))
        if dentro(cur):
            out.append(cur)
    assert len(out) >= 3 and all(y0 - 1e-9 <= y <= y1 + 1e-9 and x0 - 1e-9 <= x <= x1 + 1e-9 for x, y in out)
    return {"type": "polygon", "points": [P(*p) for p in out], "fill": "claro", "edge": False}


def linea(m, b, dashed=True):
    x0, x1, y0, y1 = caja
    xa, xb = max(x0, (y0 - b) / m), min(x1, (y1 - b) / m)
    return seg((xa, m * xa + b), (xb, m * xb + b), dashed=dashed)


# 2x − y > 4  ⇔  y < 2x − 4
assert all((2 * x - y > 4) == (y < 2 * x - 4) for x in range(-4, 5) for y in range(-8, 5))
desig = {1: [debajo(2, -4, arriba=True), linea(2, -4)], 2: [debajo(-2, -4), linea(-2, -4)],
         3: [debajo(2, 4), linea(2, 4)], 4: [debajo(2, -4), linea(2, -4)]}
f6 = fig("algebra_calculo_14_05.png", "plano_panels", columns=2, panels=[
    {"label": f"Gráfica {k}", "xlim": Xd, "ylim": Yd, "axes": ejes3, "primitives": prim} for k, prim in desig.items()])
q(LIN, "interpretacion", "matematico", 1050,
  "¿En cuál de las gráficas la parte sombreada representa todos los puntos $(x,y)$ que cumplen $2x-y>4$? La línea de rayas no hace parte de la región.",
  "Gráfica 4", ["Gráfica 1", "Gráfica 2", "Gráfica 3"], f6)

# 7 · función escalonada (profesores según inscritos)
prof = lambda n: ceil(n / 25)
assert [prof(n) for n in (1, 25, 26, 50, 51, 100)] == [1, 1, 2, 2, 3, 4]
# eje x en unidades de 25 inscritos, eje y en profesores; los números de los ejes son los reales
xt = [[k, str(25 * k)] for k in range(1, 5)]
yt = [[k, str(k)] for k in range(1, 5)]
ejes4 = {"step": 1, "grid": True, "x_ticks": xt, "y_ticks": yt, "x_label": "Inscritos", "y_label": "Profesores"}
esc = []
for k in range(4):                       # de 25k (sin incluir) a 25(k+1) (incluido): k + 1 profesores
    esc += [seg((k, k + 1), (k + 1, k + 1)), pt((k, k + 1), True), pt((k + 1, k + 1))]
recta1 = [seg((0, 0), (4, 4)), pt((0, 0)), pt((4, 4))]
escal2 = []
for k in range(2):                       # grupos de 50: escalones del doble de ancho
    escal2 += [seg((2 * k, k + 1), (2 * k + 2, k + 1)), pt((2 * k, k + 1), True), pt((2 * k + 2, k + 1))]
esc_mal = []
for k in range(4):                       # cerrado a la izquierda y abierto a la derecha
    esc_mal += [seg((k, k + 1), (k + 1, k + 1)), pt((k, k + 1)), pt((k + 1, k + 1), True)]
Xs, Ys = [-0.4, 4.6], [-0.4, 4.6]
f7 = fig("algebra_calculo_14_06.png", "plano_panels", columns=2, panels=[
    {"label": f"Gráfica {k}", "xlim": Xs, "ylim": Ys, "axes": ejes4, "primitives": prim}
    for k, prim in {1: recta1, 2: esc_mal, 3: escal2, 4: esc}.items()])
q(FUNC, "interpretacion", "laboral", 1050,
  "Un colegio arma grupos de teatro de máximo 25 estudiantes y asigna un profesor a cada grupo. En las gráficas, un punto relleno pertenece a la gráfica y un punto vacío no. ¿Cuál gráfica muestra bien cuántos profesores necesita según el número de inscritos, hasta 100?",
  "Gráfica 4", ["Gráfica 1", "Gráfica 2", "Gráfica 3"], f7, fuente=FUENTE_T)

out = {"lote": 6, "archivo_banco": "items/source/saber11/algebra_calculo_14.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote6.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
