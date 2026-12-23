"""Lote 1 del encargo 27: 14 preguntas adaptadas de un simulacro local de matemáticas (datos y
redacción cambiados), con la especificación exacta de cada figura. Cada respuesta se comprueba."""
import json
from fractions import Fraction as F
from statistics import mean, median, mode
from math import comb

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
items, figures = [], {}

def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name

def q(topic, sub, comp, ctx, d, content, correct, wrong, figure=None, generico=None):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(topic=topic, subtopic=sub, competencia=comp, contexto=ctx, difficulty=d,
              content=content, options=opts, correct_option=correct, fuente=FUENTE)
    if figure: it["image"] = figure
    items.append(it)

E = "Estadística"
# 1 · conteo, sin figura
n = 2 * 4 * 2
assert n == 16
q(E, "conteos con principios de suma y multiplicación", "formulacion", "matematico", 800,
  "Con los dígitos 1, 3, 5 y 7, y pudiendo repetirlos, se forman números de tres cifras que empiezan por 5 o por 7 y terminan en 1 o en 3. ¿Cuántos números distintos se pueden formar?",
  "16", ["8", "12", "24"])

# Tabla de notas (preguntas 2 y 3)
g10, g11 = [5, 2, 4, 1, 5], [3, 5, 2, 3, 4]
rows = [[str(i + 1), "10.°" if i % 2 == 0 else "11.°", None] for i in range(10)]
notes = []
a, b = iter(g10), iter(g11)
for r in rows:
    r[2] = str(next(a) if r[1] == "10.°" else next(b))
    notes.append(int(r[2]))
t1 = fig("estadistica_12_01.png", "table", title="Tabla", header=["Estudiante", "Grado", "Nota"], rows=rows)
allg = g10 + g11
assert sorted(notes) == sorted(allg)
mu, me, mo = mean(allg), median(allg), mode(allg)
assert (mu, me, mo) == (3.4, 3.5, 5)
q(E, "promedio y rango", "interpretacion", "comunitario", 850,
  "La tabla muestra las notas de una prueba de matemáticas de diez estudiantes de grados 10.° y 11.°. Respecto a todas las notas, ¿qué afirmación es correcta?",
  "La moda es mayor que la mediana.", ["La mediana y la moda son iguales.", "El promedio es mayor que la mediana.", "El promedio y la moda son iguales."], t1)
p10 = lambda f: F(sum(1 for x in g10 if f(x)), len(g10))
p11 = lambda f: F(sum(1 for x in g11 if f(x)), len(g11))
assert p10(lambda x: x == 5) == p11(lambda x: x == 3)
assert p10(lambda x: x == 1) != p11(lambda x: x == 3)
assert p10(lambda x: x > 3) != p11(lambda x: x > 3)
assert p10(lambda x: x == 5) != p11(lambda x: x == 5)
q(E, "probabilidad", "interpretacion", "comunitario", 950,
  "Dos eventos son equiprobables si tienen la misma probabilidad. Con las notas de la tabla, ¿qué pareja de eventos es equiprobable?",
  "Elegir al azar un estudiante de 10.° con nota 5 y elegir al azar un estudiante de 11.° con nota 3.",
  ["Elegir al azar un estudiante de 10.° con nota 1 y elegir al azar un estudiante de 11.° con nota 3.",
   "Elegir al azar un estudiante de 10.° con nota mayor que 3 y elegir al azar un estudiante de 11.° con nota mayor que 3.",
   "Elegir al azar un estudiante de 10.° con nota 5 y elegir al azar un estudiante de 11.° con nota 5."], t1)

# Tabla de la fábrica (5, 6 y 7)
data = {2019: (240, 450, 210), 2020: (310, 520, 170), 2021: (280, 400, 260), 2022: (350, 300, 450)}
tot = {y: sum(v) for y, v in data.items()}
assert tot == {2019: 900, 2020: 1000, 2021: 940, 2022: 1100}
col = [sum(v[i] for v in data.values()) for i in range(3)]
assert col == [1180, 1670, 1090] and sum(col) == sum(tot.values()) == 3940
rows = [[str(y), *map(str, v), str(tot[y])] for y, v in data.items()] + [["Total por prenda", *map(str, col), str(sum(col))]]
t2 = fig("estadistica_12_02.png", "table", title="Tabla", header=["Año", "Pantalones", "Camisas", "Chaquetas", "Total por año"], rows=rows, bold_first_column=True)
intro = "Una fábrica de ropa registró cuántas prendas de cada tipo vendió en cuatro años, como muestra la tabla. "
assert 47_000_000 // 940 == 50_000 and 47_000_000 // 400 == 117_500
q(E, "promedio y rango", "formulacion", "laboral", 800,
  intro + "En 2021 la fábrica recibió 47.000.000 pesos por sus ventas. ¿Cuál fue el precio promedio de una prenda vendida ese año?",
  "50.000 pesos", ["47.000 pesos", "117.500 pesos", "40.000 pesos"], t2)
assert max(tot.values()) - min(tot.values()) == 200
q(E, "promedio y rango", "interpretacion", "laboral", 700,
  intro + "¿Cuál es el rango del total de prendas vendidas por año en esos cuatro años?",
  "200 prendas", ["3940 prendas", "100 prendas", "160 prendas"], t2)
larga = 390
assert (520 - larga) * 100 // 520 == 25 and F(520 - larga, 520) == F(1, 4)
q(E, "probabilidad", "argumentacion", "laboral", 950,
  intro + "Las camisas son de manga larga o de manga corta, y en 2020 se vendieron 390 de manga larga. Un empleado sigue estos pasos: 1) toma el total de camisas vendidas en 2020; 2) le resta las de manga larga; 3) divide ese resultado entre el total del paso 1; 4) multiplica por 100. ¿Qué resultado obtiene?",
  "25 %", ["75 %", "13 %", "39 %"], t2)

# 8 · cuatro gráficas de edades
ages = [15, 16, 17, 18]
panels = {"Gráfica 1": [2, 3, 1, 1], "Gráfica 2": [1, 1, 3, 2], "Gráfica 3": [4, 1, 1, 1], "Gráfica 4": [1, 2, 2, 2]}
def med(counts):
    xs = [a for a, c in zip(ages, counts) for _ in range(c)]
    return median(xs)
meds = {k: med(v) for k, v in panels.items()}
assert meds == {"Gráfica 1": 16, "Gráfica 2": 17, "Gráfica 3": 15, "Gráfica 4": 17}
f8 = fig("estadistica_12_03.png", "bar_panels", x_label="Edad (años)", y_label="Número de estudiantes", y_max=5,
         categories=[str(a) for a in ages], panels=[{"label": k, "values": v} for k, v in panels.items()])
q(E, "representación de datos en tablas y gráficas", "interpretacion", "comunitario", 900,
  "Una profesora registró las edades de sus estudiantes en un diagrama de barras y encontró que la mediana de las edades es 16 años. ¿Cuál de las gráficas puede ser la que construyó?",
  "Gráfica 1", ["Gráfica 2", "Gráfica 3", "Gráfica 4"], f8)

# 9 · tabla sexo y edad
st = [("H", 16), ("M", 17), ("H", 16), ("M", 16), ("H", 18), ("H", 17)]
men = [a for s, a in st if s == "H"]
assert len(men) == 4 and men.count(16) == 2 and F(men.count(16), len(men)) == F(1, 2)
assert any(s == "M" and a == 16 for s, a in st)
t9 = fig("estadistica_12_04.png", "table", title="Tabla", header=["Estudiante", *map(str, range(1, 7))],
         rows=[["Sexo", *[s for s, _ in st]], ["Edad (años)", *[str(a) for _, a in st]]])
q(E, "probabilidad", "argumentacion", "comunitario", 950,
  "La tabla muestra el sexo (H: hombre, M: mujer) y la edad de los seis estudiantes de un curso. El profesor dice que la probabilidad de elegir, entre los hombres, a uno de 16 años es $\\dfrac{2}{6}$, porque hay 2 hombres de 16 años en un curso de 6 estudiantes. El razonamiento del profesor es incorrecto porque",
  "usa a todos los estudiantes del curso, cuando solo debe contar a los hombres.",
  ["le falta contar a una estudiante de 16 años.", "todos los estudiantes de 16 años son hombres.", "solo debe contar a los estudiantes de 16 años."], t9)

# 10 · dado, sin figura
die = [1, 1, 1, 2, 2, 3]
from collections import Counter
s = Counter(a + b for a in die for b in die)
assert s[3] == 3 * s[5] and s[2] != 2 * s[5] and s[4] != 2 * s[5] and 2 * s[6] != s[5]
q(E, "probabilidad", "argumentacion", "personal", 1000,
  "Un dado tiene tres caras con el número 1, dos caras con el 2 y una cara con el 3. En un juego, cada participante elige un número entre 2 y 6, se lanza el dado dos veces y gana quien eligió la suma de los dos resultados. ¿Qué afirmación es correcta?",
  "La probabilidad de ganar eligiendo el 3 es el triple de la de ganar eligiendo el 5.",
  ["La probabilidad de ganar eligiendo el 2 es el doble de la de ganar eligiendo el 5.",
   "La probabilidad de ganar eligiendo el 4 es el doble de la de ganar eligiendo el 5.",
   "La probabilidad de ganar eligiendo el 6 es la mitad de la de ganar eligiendo el 5."])

# 11 · combinaciones, sin figura
assert comb(6, 4) * comb(4, 2) == 90
q(E, "combinaciones y permutaciones", "formulacion", "personal", 950,
  "Laura separó 6 camisetas y 4 pantalones en una tienda, pero solo le alcanza para comprar 4 camisetas y 2 pantalones. ¿De cuántas maneras distintas puede escoger su compra?",
  "90", ["21", "360", "24"], generico=False)

# 12 · diagrama de caja con un error
times = [3, 6, 11, 9, 8, 10, 9, 6, 10]
xs = sorted(times)
assert xs == [3, 6, 6, 8, 9, 9, 10, 10, 11] and median(xs) == 9
assert median(xs[:4]) == 6 and median(xs[5:]) == 10
f12 = fig("estadistica_12_05.png", "boxplot", y_max=12, low=3, q1=6, q2=8, q3=10, high=11,
          labels={"low": "Li", "q1": "Q1", "q2": "Q2", "q3": "Q3", "high": "Ls"})
q(E, "varianza, percentiles, mediana y correlación", "argumentacion", "comunitario", 1050,
  "En una carrera de observación se registraron estos tiempos, en horas: 3, 6, 11, 9, 8, 10, 9, 6, 10. Con ellos se dibujó el diagrama de caja de la figura, donde Li y Ls son el menor y el mayor dato, Q1 es el percentil 25, Q2 el percentil 50 y Q3 el percentil 75. El diagrama tiene un error. ¿Cuál?",
  "Q2 debe ser la mediana de los datos, que es 9.",
  ["La distancia de Li a Q1 debe ser igual a la distancia de Q3 a Ls.", "Q1 debe estar en el punto medio entre Li y Q2.", "Q2 debe estar en el punto medio entre Li y Ls."], f12, generico=False)

# Diagrama de Venn de la natación (13 y 14)
v = {"50": 5, "100": 4, "200": 3, "50y100": 2, "50y200": 1, "100y200": 3, "todas": 2}
total = sum(v.values())
assert total == 20
venn = dict(sets=["50 metros", "100 metros", "200 metros"],
            regions={"a": 5, "b": 4, "c": 3, "ab": 2, "ac": 1, "bc": 3, "abc": 2})
f13 = fig("estadistica_12_06.png", "venn3", **venn)
mas = 2 + 1 + 3 + 2
assert F(mas, total) == F(2, 5)
intro_v = "Un torneo de natación tiene tres pruebas de estilo libre: 50, 100 y 200 metros. La figura muestra cuántas personas inscritas hay en cada prueba y en cada combinación de pruebas. "
q(E, "probabilidad", "formulacion", "comunitario", 900,
  intro_v + "¿Qué expresión da la probabilidad de que una persona inscrita, elegida al azar, participe en más de una prueba?",
  "$\\dfrac{2+1+3+2}{5+4+3+2+1+3+2}$",
  ["$\\dfrac{2}{5+4+3+2+1+3+2}$", "$\\dfrac{2+1+3+2}{5+4+3}$", "$\\dfrac{2+1+3}{5+4+3+2+1+3+2}$"], f13)
per = {"50": 5 + 2 + 1 + 2, "100": 4 + 2 + 3 + 2, "200": 3 + 1 + 3 + 2}
assert per == {"50": 10, "100": 11, "200": 9}
f14 = fig("estadistica_12_07.png", "venn3_and_bar_panels", venn=venn, x_label="Prueba", y_label="Personas inscritas", y_max=12,
          categories=["50 m", "100 m", "200 m"],
          panels=[{"label": "Gráfica 1", "values": [10, 11, 9]}, {"label": "Gráfica 2", "values": [5, 4, 3]},
                  {"label": "Gráfica 3", "values": [8, 9, 7]}, {"label": "Gráfica 4", "values": [11, 10, 9]}])
q(E, "representación de datos en tablas y gráficas", "interpretacion", "comunitario", 950,
  intro_v + "¿Cuál de las gráficas de barras muestra bien el número de personas inscritas en cada prueba?",
  "Gráfica 1", ["Gráfica 2", "Gráfica 3", "Gráfica 4"], f14)

# 15 · probabilidad, sin figura
assert F(3, 10) * F(6, 10) == F(18, 100)
q(E, "probabilidad", "formulacion", "personal", 900,
  "Cada huevo de chocolate trae una caja: el 30 % de las cajas son rojas y las demás son azules. Sin importar el color, cada caja tiene un 40 % de probabilidad de traer premio. ¿Cuál es la probabilidad de que un huevo traiga una caja roja sin premio?",
  "0,18", ["0,12", "0,42", "0,9"])

GEN = {"conteos con principios de suma y multiplicación": True, "promedio y rango": True, "probabilidad": True,
       "representación de datos en tablas y gráficas": True, "combinaciones y permutaciones": False,
       "varianza, percentiles, mediana y correlación": False}
for it in items:
    it["generico"] = GEN[it["subtopic"]]
    it["grade"] = 11
out = {"lote": 1, "archivo_banco": "items/source/saber11/estadistica_12.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(__import__("pathlib").Path(__file__).with_name("lote1.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
