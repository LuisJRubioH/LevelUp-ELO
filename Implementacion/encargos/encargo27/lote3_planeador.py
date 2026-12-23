"""Lote 3 del encargo 27: 9 preguntas de álgebra y cálculo adaptadas de un simulacro local de
matemáticas (datos y redacción cambiados), con la especificación exacta de cada figura. Cada
respuesta y cada punto de las curvas se calcula y se comprueba aquí."""
import json
from fractions import Fraction as F
from math import sqrt, isclose
from pathlib import Path

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
items, figures = [], {}
GEN = {"relaciones lineales y razones de cambio": True, "fracciones, razones, decimales y porcentajes": True,
       "funciones y sus gráficas": False}


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, comp, ctx, d, content, correct, wrong, figure=None):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Álgebra y cálculo", subtopic=sub, generico=GEN[sub], competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=FUENTE)
    if figure:
        it["image"] = figure
    items.append(it)


R = lambda v: round(v, 3)


def curva(f, x0, x1, ylim, pasos=120):
    """Puntos de y = f(x) entre x0 y x1, solo los que caen dentro de ylim (un solo tramo)."""
    pts = [(x0 + (x1 - x0) * k / pasos, None) for k in range(pasos + 1)]
    pts = [[R(x), R(f(x))] for x, _ in pts if ylim[0] <= f(x) <= ylim[1]]
    xs = [p[0] for p in pts]
    paso = (x1 - x0) / pasos
    assert all(isclose(b - a, paso, abs_tol=2e-3) for a, b in zip(xs, xs[1:])), "la curva sale y vuelve a entrar"
    return {"type": "polyline", "points": pts}


txt = lambda a, s, **k: {"type": "text", "at": [R(a[0]), R(a[1])], "text": s, **k}
LINEALES, PORCENTAJES = "relaciones lineales y razones de cambio", "fracciones, razones, decimales y porcentajes"

# 1 · ventanas de una torre, sin figura
for x in range(13):
    assert 6 * x + 3 * (12 - x) == 3 * x + 36
q(LINEALES, "formulacion", "comunitario", 850,
  "Una torre tiene 12 apartamentos de dos tipos. Cada apartamento de tipo A tiene 6 ventanas y cada uno de tipo B tiene 3. Si $x$ apartamentos son de tipo A, ¿qué expresión da el número total $v$ de ventanas de la torre?",
  "$v=3x+36$", ["$v=9x+36$", "$v=6x+36$", "$v=3x+12$"])

# 2 · examen con puntos en contra, sin figura
c = 25
assert 4 * c - 2 * (40 - c) == 70
assert [4 * k - 2 * (40 - k) for k in (20, 30, 35)] == [40, 100, 130]
q(LINEALES, "formulacion", "personal", 900,
  "Un examen de admisión tiene 40 preguntas. Cada respuesta correcta suma 4 puntos y cada respuesta incorrecta o sin contestar resta 2 puntos. Si una aspirante obtuvo 70 puntos, ¿cuántas preguntas respondió bien?",
  "25", ["20", "30", "35"])

# 3 · gráficas de una recta y una parábola
f_ok, g_ok = (lambda x: 2 * x - 1), (lambda x: x * x - 1)
assert [x for x in range(-5, 6) if f_ok(x) == g_ok(x)] == [0, 2]
X, Y = [-4, 4], [-4, 6]
ejes = {"step": 1, "grid": True, "label_every": 2, "x_label": "$x$", "y_label": "$y$"}
casos = {  # gráfica: (recta, parábola); la correcta es la 2
    1: (f_ok, lambda x: -x * x - 1),
    2: (f_ok, g_ok),
    3: (f_ok, lambda x: x * x + 1),
    4: (lambda x: -2 * x - 1, g_ok),
}
panels = []
for n, (fr, fp) in casos.items():
    panels.append({"label": f"Gráfica {n}", "xlim": X, "ylim": Y, "axes": ejes,
                   "primitives": [curva(fp, X[0], X[1], Y), curva(fr, X[0], X[1], Y)]})
assert casos[2] == (f_ok, g_ok) and all(casos[k] != (f_ok, g_ok) for k in (1, 3, 4))
f3 = fig("algebra_calculo_12_01.png", "plano_panels", columns=2, panels=panels)
q("funciones y sus gráficas", "interpretacion", "matematico", 950,
  "¿En cuál de las gráficas están representadas las funciones $f(x)=2x-1$ y $g(x)=x^2-1$?",
  "Gráfica 2", ["Gráfica 1", "Gráfica 3", "Gráfica 4"], f3)

# 4 · casa de cambio
mon = {"Dólar estadounidense": (3900, 4050), "Peso mexicano": (210, 225), "Euro": (4200, 4400), "Real brasileño": (700, 740)}
gan = {k: F(v - c_, c_) for k, (c_, v) in mon.items()}
assert max(gan, key=gan.get) == "Peso mexicano"
assert max(mon, key=lambda k: mon[k][1] - mon[k][0]) == "Euro"  # la mayor ganancia en pesos, no relativa
miles = lambda n: f"{n:,}".replace(",", ".")
f4 = fig("algebra_calculo_12_02.png", "table", title="Tabla",
         header=["Moneda", "La casa compra a (pesos)", "La casa vende a (pesos)"],
         rows=[[k, miles(c_), miles(v)] for k, (c_, v) in mon.items()], bold_first_column=False)
q(PORCENTAJES, "argumentacion", "laboral", 1000,
  "La tabla muestra a qué precio compra y a qué precio vende una casa de cambio cada unidad de cuatro monedas. Para saber con qué moneda gana más por cada peso que invierte, el gerente sigue estos pasos. 1) Resta el precio de compra del precio de venta. 2) Divide ese resultado entre el precio de compra. 3) Escoge la moneda con el mayor resultado del paso 2. ¿Qué moneda escoge?",
  "Peso mexicano", ["Euro", "Dólar estadounidense", "Real brasileño"], f4)

# 5 · batalla naval, sin figura
assert 2 * 2 + 1 == -2 + 7 == 5
q(LINEALES, "argumentacion", "personal", 950,
  "En un juego de batalla naval con coordenadas, una jugadora da dos pistas sobre dónde está su barco: el punto está en la recta $y=2x+1$ y también en la recta $y=-x+7$. Su rival dice que con esas pistas no se puede saber dónde está el barco. ¿Qué se puede decir de esa afirmación?",
  "Es incorrecta, porque al igualar las dos ecuaciones se encuentra el único punto en que se cortan las rectas, $(2,5)$.",
  ["Es correcta, porque una recta tiene infinitos puntos y haría falta conocer una de las coordenadas.",
   "Es correcta, porque las dos rectas son paralelas y no se cortan.",
   "Es incorrecta, porque basta igualar cada ecuación a cero para encontrar el punto."])

# 6 · bosque que pierde área, sin figura
area = 80 * F(85, 100) ** 4
assert area == F(80 * 85 ** 4, 100 ** 4)
q(PORCENTAJES, "formulacion", "comunitario", 950,
  "Un bosque de 80 hectáreas pierde cada mes el 15 % del área que tiene al comenzar ese mes. ¿Qué expresión da el área del bosque, en hectáreas, al cabo de 4 meses?",
  "$80\\times\\left(\\dfrac{85}{100}\\right)^4$",
  ["$80\\times\\left(\\dfrac{15}{100}\\right)^4$", "$80-80\\times\\left(\\dfrac{85}{100}\\right)^3$",
   "$80-4\\times\\left(\\dfrac{15}{100}\\right)$"])

# 7 · parábola en el plano
Xp, Yp = [-1, 7], [-1, 6]
par = lambda x: (x - 3) ** 2
assert par(3) == 0 and par(1) == par(5) == 4
f7 = fig("algebra_calculo_12_03.png", "plano", xlim=Xp, ylim=Yp, caption="Figura",
         axes={"step": 1, "grid": True, "label_every": 1, "x_label": "$x$", "y_label": "$y$"},
         primitives=[curva(par, Xp[0], Xp[1], [Yp[0], 5.6])])
q("funciones y sus gráficas", "interpretacion", "matematico", 850,
  "¿Qué ecuación corresponde a la parábola de la figura?",
  "$y=(x-3)^2$", ["$y=(x+3)^2$", "$y=x^2-3$", "$y=x^2+3$"], f7)

# 8 y 9 · préstamo con abono fijo a capital
prestamo, abono, tasa, meses = 5_000_000, 1_000_000, F(3, 100), 5
saldo, filas, cuotas, intereses = prestamo, [], [], []
for m in range(1, meses + 1):
    i_ = int(saldo * tasa)
    cuota = i_ + abono
    saldo -= abono
    cuotas.append(cuota); intereses.append(i_)
    filas.append([str(m), miles(i_), miles(abono), miles(cuota), miles(saldo)] if m <= 2 else [str(m), "", "", "", ""])
assert cuotas == [1_150_000, 1_120_000, 1_090_000, 1_060_000, 1_030_000] and saldo == 0
f8 = fig("algebra_calculo_12_04.png", "table", title="Tabla",
         header=["Mes", "Interés (pesos)", "Abono a capital (pesos)", "Cuota (pesos)", "Saldo (pesos)"],
         rows=filas, bold_first_column=True)
intro = ("Andrea pidió un préstamo de 5.000.000 pesos para pagar un semestre de universidad. Cada mes abona "
         "1.000.000 pesos a la deuda y paga además un interés del 3 % sobre lo que debe al comenzar ese mes; "
         "la cuota del mes es el interés más el abono. La tabla muestra los dos primeros meses. ")
q(PORCENTAJES, "formulacion", "personal", 950,
  intro + "¿Cuánto paga Andrea de cuota en el mes 4?",
  "1.060.000 pesos", ["1.090.000 pesos", "1.030.000 pesos", "1.000.000 pesos"], f8)
total_int = sum(intereses)
assert total_int == 450_000 and (prestamo + total_int) / meses == 1_090_000
q(PORCENTAJES, "formulacion", "personal", 1050,
  intro + "Andrea pide cambiar el plan por uno de 5 cuotas iguales en el que pague, en total, los mismos intereses que en el plan original. ¿De cuánto sería cada cuota?",
  "1.090.000 pesos", ["1.060.000 pesos", "1.150.000 pesos", "1.000.000 pesos"], f8)

out = {"lote": 3, "archivo_banco": "items/source/saber11/algebra_calculo_12.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote3.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
