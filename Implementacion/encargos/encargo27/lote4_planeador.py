"""Lote 4 del encargo 27: 12 preguntas de estadística adaptadas de dos simulacros locales de
matemáticas (datos y redacción cambiados), con la especificación exacta de cada figura. Cada
respuesta se comprueba aquí."""
import json
from fractions import Fraction as F
from pathlib import Path

FUENTE = "Adaptada de un simulacro local de matemáticas, con datos y redacción cambiados"
items, figures = [], {}
TABLAS, PROB, PROMEDIO = "representación de datos en tablas y gráficas", "probabilidad", "promedio y rango"
CONJ = "conjuntos: unión, intersección y contenencia"


def fig(name, kind, **data):
    figures[name] = {"file": name, "kind": kind, **data}
    return name


def q(sub, comp, ctx, d, content, correct, wrong, figure=None):
    opts = [correct, *wrong]
    assert len(opts) == 4 and len(set(opts)) == 4
    it = dict(grade=11, topic="Estadística", subtopic=sub, generico=True, competencia=comp, contexto=ctx,
              difficulty=d, content=content, options=opts, correct_option=correct, fuente=FUENTE)
    if figure:
        it["image"] = figure
    items.append(it)


miles = lambda n: f"{n:,}".replace(",", ".")

# 1 · frecuencias acumuladas
cats = ["Deficiente", "Insuficiente", "Aceptable", "Sobresaliente", "Excelente"]
acum = [6, 16, 28, 36, 40]
freq = [acum[0]] + [b - a for a, b in zip(acum, acum[1:])]
assert freq == [6, 10, 12, 8, 4] and acum[-1] == 40
assert freq[2] == 12                      # correcta
assert freq[3] + freq[4] <= 40 / 2        # no es la mayoría
assert freq[2] + freq[3] + freq[4] == 24 != 28
assert F(freq[3], 40) < F(1, 4)
f1 = fig("estadistica_13_01.png", "table", title="Tabla", header=["Desempeño", "Frecuencia acumulada"],
         rows=[[c, str(a)] for c, a in zip(cats, acum)])
q(TABLAS, "interpretacion", "comunitario", 900,
  "La tabla muestra la frecuencia acumulada del desempeño de los 40 estudiantes de un curso en un examen, ordenado de menor a mayor. ¿Qué afirmación es correcta?",
  "12 estudiantes tuvieron un desempeño aceptable.",
  ["La mayoría de los estudiantes tuvo un desempeño sobresaliente o excelente.",
   "28 estudiantes tuvieron un desempeño aceptable o mejor.",
   "Más de la cuarta parte de los estudiantes tuvo un desempeño sobresaliente."], f1)

# 2 y 3 · hijos de los empleados
hijos = [("Sin hijos", 12), ("1 o 2", 20), ("3 o 4", 14), ("5 o más", 4)]
tot = sum(n for _, n in hijos)
assert tot == 50
f2 = fig("estadistica_13_02.png", "table", title="Tabla", header=["Número de hijos", "Número de empleados"],
         rows=[[h, str(n)] for h, n in hijos])
intro2 = "Una empresa preguntó a cada uno de sus 50 empleados cuántos hijos tiene. La tabla muestra los resultados. "
q(TABLAS, "argumentacion", "laboral", 950,
  intro2 + "¿Cuál de estos datos NO se puede calcular con la tabla?",
  "El número de empleados que tienen exactamente 2 hijos.",
  ["El porcentaje de empleados que tienen hijos.", "El número de empleados que tienen 3 hijos o más.",
   "El porcentaje de empleados que tienen más de 4 hijos."], f2)
assert F(14 + 4, tot) * 100 == 36
q(TABLAS, "formulacion", "laboral", 850,
  intro2 + "¿Qué porcentaje de los empleados tiene 3 hijos o más?",
  "36 %", ["28 %", "18 %", "8 %"], f2)

# 4 · porcentaje acumulado de donantes
donantes, acum_pct = 240, [("A", 30), ("AB", 40), ("B", 55), ("O", 100)]
o = donantes * (100 - 55) // 100
assert o == 108 and o // 2 == 54 and donantes * 55 // 100 // 2 == 66
f3 = fig("estadistica_13_03.png", "table", title="Tabla", header=["Tipo de sangre", "Porcentaje acumulado"],
         rows=[[t, f"{p} %"] for t, p in acum_pct])
q(TABLAS, "formulacion", "comunitario", 1000,
  "En una campaña de donación de sangre participaron 240 personas. La tabla muestra el porcentaje acumulado de donantes según su tipo de sangre. Si la mitad de los donantes del grupo O tiene sangre O−, ¿cuántos donantes tienen sangre O−?",
  "54", ["108", "66", "120"], f3)

# 5 · encuesta de natación, cuatro tablas
mujeres = 800 * 45 // 100
hombres = 800 - mujeres
assert (mujeres, hombres) == (360, 440)
h = {"Espalda": 110, "Mariposa": hombres * 25 // 100, "Pecho": hombres * 30 // 100}
h["Libre"] = hombres - sum(h.values())
m = {"Libre": mujeres // 3, "Mariposa": 40, "Pecho": mujeres // 2}
m["Espalda"] = mujeres - sum(m.values())
assert h == {"Espalda": 110, "Mariposa": 110, "Pecho": 132, "Libre": 88}
assert m == {"Libre": 120, "Mariposa": 40, "Pecho": 180, "Espalda": 20}
est = ["Libre", "Pecho", "Espalda", "Mariposa"]
tabla = lambda hh, mm: [[e, str(hh[e]), str(mm[e])] for e in est]
ok = tabla(h, m)
mal1 = tabla({**h, "Libre": 132, "Pecho": 88}, m)                        # cambia libre y pecho de los hombres
mal2 = tabla(h, {**m, "Libre": 90, "Espalda": 50})                      # usa la cuarta parte, no la tercera
mal3 = tabla({**h, "Mariposa": 40}, {**m, "Mariposa": 110})             # cambia la mariposa de hombres y mujeres
paneles = {1: mal1, 2: mal2, 3: ok, 4: mal3}
assert sum(r == ok for r in paneles.values()) == 1
f4 = fig("estadistica_13_04.png", "table_panels", columns=2, header=["Estilo", "Hombres", "Mujeres"],
         panels=[{"label": f"Tabla {k}", "rows": r} for k, r in paneles.items()])
q(TABLAS, "interpretacion", "personal", 1050,
  "Se preguntó a 800 nadadores cuál de cuatro estilos prefiere y se encontró esto. El 45 % del grupo son mujeres. La tercera parte de las mujeres prefiere el estilo libre. 110 hombres prefieren el estilo espalda. El 25 % de los hombres y 40 mujeres prefieren el estilo mariposa. El 30 % de los hombres y la mitad de las mujeres prefieren el estilo pecho. ¿Cuál de las tablas muestra bien esta información?",
  "Tabla 3", ["Tabla 1", "Tabla 2", "Tabla 4"], f4)

# 6 y 7 · ventas de una refinería
crudo = {1: (78, 600), 2: (86, 650), 3: (90, 500), 4: (82, 700), 5: (72, 640)}
precios = [p for p, _ in crudo.values()]
barriles = [b for _, b in crudo.values()]
real = sum(p * b for p, b in crudo.values())
proc = F(sum(precios), 5) * sum(barriles)
assert real == 251_180 and proc == F(1_260_720, 5) and proc != real
f5 = fig("estadistica_13_05.png", "table", title="Tabla",
         header=["Tipo de crudo", "Precio por barril (dólares)", "Barriles vendidos en marzo"],
         rows=[[str(k), str(p), str(b)] for k, (p, b) in crudo.items()])
intro5 = "La tabla muestra el precio por barril y los barriles vendidos en marzo de los cinco tipos de crudo de una refinería. "
q(PROMEDIO, "argumentacion", "laboral", 1000,
  intro5 + "Para hallar el dinero que recibió la refinería en marzo, un empleado sigue estos pasos. 1) Halla el precio promedio de un barril: suma los cinco precios y divide entre 5. 2) Suma los barriles vendidos de los cinco tipos. 3) Multiplica los resultados de los pasos 1 y 2. ¿Qué se puede afirmar del procedimiento?",
  "Es incorrecto, porque no tiene en cuenta que cada tipo de crudo tiene un precio y unas ventas distintos.",
  ["Es correcto, porque multiplica los barriles vendidos por el precio de cada tipo de crudo.",
   "Es incorrecto, porque los resultados de los pasos 1 y 2 se deben sumar y no multiplicar.",
   "Es correcto, porque tiene en cuenta el total de barriles vendidos de cada tipo de crudo."], f5)
esc1 = [600, 650, 500 + 10, 700]          # error: sumó 10 barriles y no el 10 %
esc2 = [600 + 30, 650 + 30, 500, 700 + 30]
assert 500 * 110 // 100 == 550 != esc1[2]
f6 = fig("estadistica_13_06.png", "bar_panels", x_label="Tipo de crudo", y_label="Barriles", y_max=800, y_step=100,
         show_values=True, categories=["1", "2", "3", "4"],
         panels=[{"label": "Gráfica 1: escenario 1", "values": esc1}, {"label": "Gráfica 2: escenario 2", "values": esc2}])
q(TABLAS, "argumentacion", "laboral", 1050,
  "Una refinería dejará de vender el crudo de tipo 5 y proyecta las ventas de abril con dos escenarios. En el escenario 1, las ventas del tipo 3 aumentan un 10 % y las de los demás tipos no cambian. En el escenario 2, las ventas del tipo 3 no cambian y las de los demás tipos aumentan 30 barriles. En marzo se vendieron 600, 650, 500 y 700 barriles de los tipos 1, 2, 3 y 4. ¿En qué gráfica hay un error y por qué?",
  "En la gráfica 1, porque representa un aumento de 10 barriles y no del 10 %.",
  ["En la gráfica 1, porque no representa el aumento de los tipos 1, 2 y 4.",
   "En la gráfica 2, porque representa un aumento de 30 barriles y no del 30 %.",
   "En la gráfica 2, porque no representa el aumento del tipo 3."], f6)

# 8 · asistencia mínima
asis = {"Matemáticas": (30, 36), "Sociales": (26, 34), "Química": (22, 28), "Inglés": (32, 40)}
pierde = [k for k, (a, t) in asis.items() if F(a, t) < F(80, 100)]
assert pierde == ["Sociales", "Química"] and F(32, 40) == F(80, 100)
f7 = fig("estadistica_13_07.png", "table", title="Tabla", header=["Materia", "Clases a las que asistió"],
         rows=[[k, f"{a} de {t}"] for k, (a, t) in asis.items()])
q(TABLAS, "formulacion", "personal", 950,
  "En un colegio, quien asiste a menos del 80 % de las clases de una materia la pierde. La tabla muestra a cuántas clases de cada materia asistió un estudiante. ¿Qué materias pierde por asistencia?",
  "Sociales y química", ["Únicamente inglés", "Química e inglés", "Únicamente sociales"], f7)

# 9 · producción de papa
t19 = 600
t20 = t19 * 125 // 100
pct = {"Tipo A": (70, 80), "Tipo B": (30, 20)}
a19, a20 = t19 * 70 // 100, t20 * 80 // 100
b19, b20 = t19 * 30 // 100, t20 * 20 // 100
assert (t20, a19, a20, b19, b20) == (750, 420, 600, 180, 150)
assert a20 == t19 and b20 < b19 and a20 - a19 == 180 and b19 - b20 == 30
f8 = fig("estadistica_13_08.png", "table", title="Tabla", header=["Variedad", "2019", "2020"],
         rows=[[k, f"{x} %", f"{y} %"] for k, (x, y) in pct.items()], bold_first_column=True)
q(PROMEDIO, "argumentacion", "laboral", 1000,
  "Un cultivo de papa de dos variedades, A y B, produjo 600 bultos en 2019. En 2020 la producción total aumentó un 25 %. La tabla muestra qué porcentaje de la producción de cada año fue de cada variedad. ¿Qué afirmación es verdadera?",
  "La producción de la variedad A en 2020 fue igual a la producción total de 2019.",
  ["La producción de la variedad B en 2020 fue mayor que en 2019.",
   "La producción de la variedad A aumentó 150 bultos de 2019 a 2020.",
   "La producción de la variedad B disminuyó 10 bultos de 2019 a 2020."], f8)

# 10 y 11 · excursiones a tres páramos
reg = {"a": 6, "b": 1, "c": 3, "ab": 2, "ac": 1, "bc": 4, "abc": 3}
venn = dict(sets=["Páramo 1", "Páramo 2", "Páramo 3"], regions=reg)
p1 = reg["a"] + reg["ab"] + reg["ac"] + reg["abc"]
p2 = reg["b"] + reg["ab"] + reg["bc"] + reg["abc"]
p3 = reg["c"] + reg["ac"] + reg["bc"] + reg["abc"]
assert (p1, p2, p3) == (12, 10, 11) and sum(reg.values()) == 20
f9 = fig("estadistica_13_09.png", "venn3_and_bar_panels", venn=venn, x_label="Páramo", y_label="Personas", y_max=14,
         categories=["Páramo 1", "Páramo 2", "Páramo 3"],
         panels=[{"label": "Gráfica 1", "values": [6, 1, 3]}, {"label": "Gráfica 2", "values": [12, 11, 10]},
                 {"label": "Gráfica 3", "values": [12, 10, 11]}, {"label": "Gráfica 4", "values": [9, 6, 7]}])
assert [9, 6, 7] == [reg["a"] + reg["abc"], reg["b"] + reg["bc"] + 1, reg["c"] + reg["bc"]]
intro9 = "Un curso planea excursiones a tres páramos. La figura muestra cuántos estudiantes se inscribieron a cada páramo y a cada combinación de páramos. "
q(CONJ, "interpretacion", "comunitario", 950,
  intro9 + "¿Cuál de las gráficas de barras muestra bien cuántos estudiantes irán a cada páramo?",
  "Gráfica 3", ["Gráfica 1", "Gráfica 2", "Gráfica 4"], f9)
f10 = fig("estadistica_13_10.png", "venn3", **venn)
solo_dos = reg["b"] + reg["ab"] + reg["bc"]
assert solo_dos == 7 and reg["abc"] == 3
q(CONJ, "formulacion", "comunitario", 1050,
  intro9 + "La entrada a cada páramo cuesta 20.000 pesos. Quien va a los tres páramos tiene un descuento del 20 % en cada entrada, y quien va a uno o a dos páramos tiene un descuento del 10 %. ¿Qué expresión da el dinero, en pesos, que se recoge por las entradas al páramo 2?",
  "$3\\times 20.000\\times 0{,}8+7\\times 20.000\\times 0{,}9$",
  ["$10\\times 20.000\\times 0{,}9$", "$3\\times 20.000\\times 0{,}2+7\\times 20.000\\times 0{,}1$",
   "$3\\times 20.000\\times 0{,}9+7\\times 20.000\\times 0{,}8$"], f10)

# 12 · cobertura de servicios
cob = {"Electricidad": (25, 25), "Acueducto": (60, 45), "Alcantarillado": (20, 35)}
assert 1 - F(35, 100) == F(65, 100)
f11 = fig("estadistica_13_11.png", "table", title="Tabla",
          header=["Servicio", "Estrato 1", "Estrato 2"],
          rows=[[k, f"{a} %", f"{b} %"] for k, (a, b) in cob.items()], bold_first_column=True)
q(TABLAS, "formulacion", "comunitario", 900,
  "La tabla muestra qué porcentaje de los usuarios de los estratos 1 y 2 de un municipio tiene cada servicio público. ¿Qué expresión da la fracción de usuarios del estrato 2 que no tienen alcantarillado?",
  "$1-0{,}35$", ["$1-0{,}20$", "$1-\\dfrac{65}{100}$", "$1-0{,}45$"], f11)

out = {"lote": 4, "archivo_banco": "items/source/saber11/estadistica_13.json", "items": items,
       "figures": list(figures.values())}
json.dump(out, open(Path(__file__).with_name("lote4.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "preguntas,", len(figures), "figuras")
