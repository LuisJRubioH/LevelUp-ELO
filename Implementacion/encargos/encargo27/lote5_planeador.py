"""Lote 5 del encargo 27: 9 preguntas de álgebra y cálculo (escalas, sucesiones y gráficas de
funciones) adaptadas de un simulacro local y de un cuadernillo de admisión universitaria (datos y
redacción cambiados), con la especificación exacta de cada figura. Cada respuesta y cada punto de
las curvas se calcula y se comprueba aquí."""
import json
from fractions import Fraction as F
from math import isclose
from pathlib import Path

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
FUENTE_U = "Adaptada de un cuadernillo de admisión universitaria, con datos y redacción cambiados"
items, figures = [], {}
GEN = {"fracciones, razones, decimales y porcentajes": True, "funciones y sus gráficas": False,
       "sucesiones y límites": False}
PORC, FUNC, SUC = "fracciones, razones, decimales y porcentajes", "funciones y sus gráficas", "sucesiones y límites"


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, comp, ctx, d, content, correct, wrong, figure=None, fuente=FUENTE):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Álgebra y cálculo", subtopic=sub, generico=GEN[sub], competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=fuente)
    if figure:
        it["image"] = figure
    items.append(it)


R = lambda v: round(v, 3)
txt = lambda a, s, **k: {"type": "text", "at": [R(a[0]), R(a[1])], "text": s, **k}
pt = lambda a: {"type": "point", "at": [R(a[0]), R(a[1])]}


def curva(f, x0, x1, ylim, pasos=160):
    """Puntos de y = f(x) entre x0 y x1 que caen dentro de ylim, en un solo tramo."""
    xs = [x0 + (x1 - x0) * k / pasos for k in range(pasos + 1)]
    pts = [[R(x), R(f(x))] for x in xs if ylim[0] <= f(x) <= ylim[1]]
    paso = (x1 - x0) / pasos
    assert all(isclose(b[0] - a[0], paso, abs_tol=2e-3) for a, b in zip(pts, pts[1:])), "la curva sale y vuelve a entrar"
    return {"type": "polyline", "points": pts}


# 1 · escala gráfica
marcas_cm = [0, 300, 600, 1200]
assert [m // 100 for m in marcas_cm] == [0, 3, 6, 12]
assert [m * 10 for m in marcas_cm] == [0, 3000, 6000, 12000]          # en milímetros
assert [F(m, 100_000) for m in marcas_cm][-1] == F(3, 250)            # 1200 cm = 0,012 km
barra = []
for k, (a, b) in enumerate([(0, 3), (3, 6), (6, 12)]):                # tres tramos, como la escala
    arriba, abajo = ("blanco", "negro") if k % 2 == 0 else ("negro", "blanco")
    barra += [{"type": "polygon", "points": [[a, 0.4], [b, 0.4], [b, 0.8], [a, 0.8]], "fill": arriba},
              {"type": "polygon", "points": [[a, 0.0], [b, 0.0], [b, 0.4], [a, 0.4]], "fill": abajo}]
barra += [txt((x, 1.05), str(m), ha="center", va="bottom") for x, m in zip([0, 3, 6, 12], marcas_cm)]
barra += [txt((12.3, 0.2), "centímetros", ha="left", va="center")]
f1 = fig("algebra_calculo_13_01.png", "plano", xlim=[-0.8, 16.5], ylim=[-0.6, 1.9], primitives=barra)
q(PORC, "interpretacion", "comunitario", 900,
  "La figura muestra la escala gráfica de un mapa, con sus marcas en centímetros. ¿Cuál de estas escalas, con las marcas en el mismo lugar, es equivalente a la de la figura?",
  "Marcas 0; 3; 6 y 12, en metros", ["Marcas 0; 30; 60 y 120, en metros", "Marcas 0; 300; 600 y 1 200, en milímetros",
                                      "Marcas 0; 0,3; 0,6 y 1,2, en kilómetros"], f1)

# 2 · números triangulares
T = lambda n: n * (n + 1) // 2
assert [T(n) for n in range(1, 10)] == [1, 3, 6, 10, 15, 21, 28, 36, 45]
assert min(n for n in range(1, 20) if T(n) > 30) == 8
circ = []
r = 0.5
for paso, x0 in ((1, 0.0), (2, 3.0), (3, 7.0)):
    for fila in range(paso):                  # fila 0 abajo, con `paso` círculos
        n = paso - fila
        for j in range(n):
            cx = x0 + j * 2 * r + fila * r
            cy = r + fila * 2 * r * 0.88
            circ.append({"type": "circle", "center": [R(cx), R(cy)], "r": r, "fill": "gris"})
    ancho = paso * 2 * r
    circ.append(txt((x0 - r + ancho / 2, -0.45), f"Paso {paso}", ha="center", va="top", bold=True))
f2 = fig("algebra_calculo_13_02.png", "plano", xlim=[-1.0, 10.6], ylim=[-1.3, 3.4], primitives=circ)
q(SUC, "formulacion", "matematico", 950,
  "La figura muestra los tres primeros pasos de una secuencia de triángulos hechos con círculos: en cada paso se agrega abajo una fila con un círculo más que la fila de abajo del paso anterior. Si la secuencia sigue, ¿en qué paso se forma por primera vez un triángulo con más de 30 círculos?",
  "Paso 8", ["Paso 7", "Paso 6", "Paso 9"], f2)

# 3 · descuento, sin figura
precio = 2_000_000
final = precio * 85 // 100
assert final == 1_700_000
assert F(100 - 15, 100) * precio == final and precio - F(15, 100) * precio == final
assert F(85, 100) / 100 * precio != final
q(PORC, "argumentacion", "personal", 900,
  "En temporada de ofertas, una tienda rebaja un 15 % el precio de todos sus productos. Un televisor costaba 2.000.000 pesos. ¿Cuál de estas expresiones NO da el precio del televisor con el descuento?",
  "$\\dfrac{0{,}85}{100}\\times 2.000.000$",
  ["$\\left(\\dfrac{100-15}{100}\\right)\\times 2.000.000$", "$2.000.000-0{,}15\\times 2.000.000$",
   "$2.000.000-\\dfrac{15}{100}\\times 2.000.000$"])

# 4 · escala de un mapa, sin figura
assert F(60, 12) == 5
q(PORC, "formulacion", "comunitario", 800,
  "En un mapa, dos pueblos están a 12 centímetros de distancia. En la realidad están a 60 kilómetros. ¿Cuántos kilómetros representa cada centímetro del mapa?",
  "5", ["$\\dfrac{1}{5}$", "48", "72"])

# 5 · gráfica de y = |4 − x²| + 1
X, Y = [-3.5, 3.5], [-1, 7]
ejes = {"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"}
fok = lambda x: abs(4 - x * x) + 1
assert fok(0) == 5 and fok(2) == fok(-2) == 1 and min(fok(x / 10) for x in range(-35, 36)) == 1
casos = {
    1: lambda x: abs(4 - x * x),            # le falta el +1
    2: lambda x: 5 - x * x,                 # sin el valor absoluto
    3: fok,
    4: lambda x: abs(1 - x * x) + 4,        # cambia los números de lugar
}
paneles = [{"label": f"Gráfica {k}", "xlim": X, "ylim": Y, "axes": ejes,
            "primitives": [curva(f, X[0], X[1], [Y[0], 6.6]) if k != 2 else curva(f, -2.4, 2.4, [Y[0], 6.6])]}
           for k, f in casos.items()]
f5 = fig("algebra_calculo_13_03.png", "plano_panels", columns=2, panels=paneles)
q(FUNC, "interpretacion", "matematico", 1050,
  "¿Cuál de las gráficas corresponde a la función $y=\\left|4-x^2\\right|+1$?",
  "Gráfica 3", ["Gráfica 1", "Gráfica 2", "Gráfica 4"], f5, fuente=FUENTE_U)

# 6 · exponencial
Xe, Ye = [-3, 4], [-1, 5]
fe = lambda x: 2 ** (x - 1)
assert (fe(1), fe(2), fe(3)) == (1, 2, 4)
assert 2 ** 1 - 1 != 2 and 2 ** 1 != 1                          # y = 2^x − 1 y y = 2^x no pasan por (1, 1) y (2, 2)
assert (0 - 1) ** 2 + 1 != fe(0)                                  # y = (x − 1)² + 1 no pasa por (0, 1/2)
f6 = fig("algebra_calculo_13_04.png", "plano", xlim=Xe, ylim=Ye, caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[curva(fe, Xe[0], 3.3, [-0.5, 4.8]), pt((1, 1)), pt((2, 2)), pt((3, 4)),
                     txt((0.85, 1.15), "$(1,1)$", ha="right", va="bottom"),
                     txt((1.85, 2.15), "$(2,2)$", ha="right", va="bottom"),
                     txt((2.85, 4.15), "$(3,4)$", ha="right", va="bottom")])
q(FUNC, "interpretacion", "matematico", 1000,
  "¿Qué ecuación corresponde a la gráfica de la figura?",
  "$y=2^{x-1}$", ["$y=2^{x}-1$", "$y=2^{x}$", "$y=(x-1)^2+1$"], f6, fuente=FUENTE_U)

# 7 · función impar
fo = lambda x: x ** 3 - 4 * x
assert all(isclose(fo(-x), -fo(x)) for x in (0.5, 1, 1.7, 2.3))
assert not isclose(fo(-1), fo(1))
Xo, Yo = [-3.5, 3.5], [-5, 5]
f7 = fig("algebra_calculo_13_05.png", "plano", xlim=Xo, ylim=Yo, caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[curva(fo, -2.45, 2.45, [-4.8, 4.8])])
q(FUNC, "argumentacion", "matematico", 1100,
  "La figura muestra la gráfica de una función $f$. ¿Qué igualdad se cumple para todo $x$?",
  "$f(-x)=-f(x)$", ["$f(-x)=f(x)$", "$f(-x)=f(x)+1$", "$f(-x)=-f(x)+1$"], f7, fuente=FUENTE_U)

# 8 · parábola con raíces 1 y 4
a, b = -5, 4
fp = lambda x: x * x + a * x + b
assert fp(1) == fp(4) == 0 and fp(0) == 4
Xp, Yp = [-1, 6], [-3, 5]
f8 = fig("algebra_calculo_13_06.png", "plano", xlim=Xp, ylim=Yp, caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[curva(fp, -0.2, 5.2, [-3, 4.8]), pt((1, 0)), pt((4, 0)), pt((0, 4))])
q(FUNC, "formulacion", "matematico", 1050,
  "La figura muestra la gráfica de una función cuadrática $y=x^2+ax+b$. Los puntos marcados son donde la curva corta los ejes. ¿Cuáles son los valores de $a$ y de $b$, en ese orden?",
  "$-5$ y $4$", ["$5$ y $4$", "$-5$ y $-4$", "$5$ y $-4$"], f8, fuente=FUENTE_U)

# 9 · rectángulos de área fija
area = 3 * 8
fa = lambda l: area / l
assert fa(12) == 2
Xa, Ya = [-1, 16], [-1, 14]
f9 = fig("algebra_calculo_13_07.png", "plano", xlim=Xa, ylim=Ya, caption="Figura",
         axes={"step": 1, "grid": False, "numbers": False, "x_label": "$l$", "y_label": "$a$"},
         primitives=[curva(fa, 1.8, 15.5, [0, 13.5]), pt((3, 8)), txt((3.4, 8.3), "$(3,8)$", ha="left", va="bottom")])
q(FUNC, "formulacion", "matematico", 1000,
  "La gráfica muestra la relación entre el ancho $a$ y el largo $l$ de todos los rectángulos que tienen la misma área. ¿Cuál es el ancho del rectángulo que tiene 12 de largo?",
  "2", ["6", "12", "24"], f9, fuente=FUENTE_U)

out = {"lote": 5, "archivo_banco": "items/source/saber11/algebra_calculo_13.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote5.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
