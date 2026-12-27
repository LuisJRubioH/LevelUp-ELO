"""Lote 4 del encargo 29: 9 figuras de recta real, intervalos, valor absoluto y conjuntos
numéricos (Precálculo y cálculo 11.°, unidad 1). El texto no cambia; la figura dibuja solo lo que
el enunciado da (los intervalos de partida, los puntos, la tabla de signos), nunca el resultado."""
from comun_planeador import (dim, ellipse, escribir, fila, line, poly, pt, punta, seg, txt, pregunta)

CORT = "items/source/mapa_10_11/nuevos/pasos_cortos_pc_01.json"
R1 = "items/source/mapa_10_11/nuevos/reales_01.json"
R2 = "items/source/mapa_10_11/nuevos/reales_02.json"
figs, filas = [], []
BAND = 0.16


def fig(name, ident, fuente, xlim, ylim, prims):
    figs.append({"file": name, "kind": "plano", "xlim": xlim, "ylim": ylim, "primitives": prims})
    filas.append(fila(ident, fuente, name))


def recta(a, b, y=0.0, marcas=(), rotulos=None, flechas=(True, True), unidad=None):
    """Una recta numérica de a a b en la altura y, con marcas en `marcas` y sus rótulos (los mismos
    números si no se dan; "" deja la marca sin número). Flechas en los extremos; donde un intervalo
    llega al infinito, la flecha la pone el intervalo y no la recta."""
    rotulos = rotulos if rotulos is not None else [str(m).replace("-", "−") for m in marcas]
    out = [seg((a, y), (b, y))]
    out += [seg((a - 0.35, y), (a, y)), seg((b, y), (b + 0.35, y))]
    if flechas[1]:
        out.append(punta((b + 0.35, y), (1, 0), 0.3))
    if flechas[0]:
        out.append(punta((a - 0.35, y), (-1, 0), 0.3))
    for m, r in zip(marcas, rotulos):
        out.append(seg((m, y - 0.12), (m, y + 0.12)))
        if r:
            out.append(txt((m, y - 0.42), f"${r}$" if r[0] not in "$" else r, size=14))
    if unidad:
        out.append(txt((b + 0.6, y - 0.42), unidad, ha="left", size=14))
    return out


def tramo(x0, x1, y, abierto0, abierto1, a_menos_inf=False, a_mas_inf=False, lim=(0, 0)):
    """Un intervalo dibujado como banda gris sobre la recta, con sus extremos lleno o vacío. Un
    extremo infinito llega hasta el borde (`lim`) con una punta de flecha."""
    a = lim[0] if a_menos_inf else x0
    b = lim[1] if a_mas_inf else x1
    out = [poly([(a, y + 0.06), (b, y + 0.06), (b, y + 0.06 + BAND), (a, y + 0.06 + BAND)], "gris")]
    if a_menos_inf:
        out.append(punta((a - 0.35, y + 0.06 + BAND / 2), (-1, 0), 0.35, 0.7))
    else:
        out.append(pt((x0, y), open=abierto0))
    if a_mas_inf:
        out.append(punta((b + 0.35, y + 0.06 + BAND / 2), (1, 0), 0.35, 0.7))
    else:
        out.append(pt((x1, y), open=abierto1))
    return out


Z = lambda a, b: list(range(a, b + 1))

# 1 · PC11-099358417a: A = (−∞, 3] y B = (−1, 5), en dos rectas
q = pregunta("PC11-099358417a")
assert "A=(-\\infty,3]" in q["content"] and "B=(-1,5)" in q["content"]
fig("p1_reales_01.png", "PC11-099358417a", CORT, [-5.8, 8.2], [-3.4, 1.0], [
    *recta(-4.5, 7, 0, Z(-4, 6), flechas=(False, True)), *tramo(None, 3, 0, False, False, a_menos_inf=True, lim=(-4.5, 7)),
    txt((-5.4, 0.1), "$A$", size=17),
    *recta(-4.5, 7, -2.2, Z(-4, 6)), *tramo(-1, 5, -2.2, True, True), txt((-5.4, -2.1), "$B$", size=17)])

# 2 · PC11-58dd18a96a: el medicamento se conserva en [2, 8] °C (la nevera no se dibuja)
q = pregunta("PC11-58dd18a96a")
assert "entre $2$ °C y $8$ °C" in q["content"]
fig("p1_reales_02.png", "PC11-58dd18a96a", CORT, [-1.4, 12.6], [-1.6, 1.4], [
    *recta(-0.5, 10.5, 0, Z(0, 10), unidad="°C"), *tramo(2, 8, 0, False, False),
    txt((5, 0.75), "el medicamento se conserva", size=14)])

# 3 · PC11-eb4d139d69: eje en centímetros, tramo de −200 (lleno) a 500 (abierto)
q = pregunta("PC11-eb4d139d69")
assert "$-200$ cm, con punto lleno" in q["content"] and "$500$ cm, con punto abierto" in q["content"]
fig("p1_reales_03.png", "PC11-eb4d139d69", R1, [-4.6, 8.4], [-1.4, 1.0], [
    *recta(-3.6, 6.6, 0, Z(-3, 6), [str(100 * k).replace("-", "−") for k in Z(-3, 6)], unidad="cm"),
    *tramo(-2, 5, 0, False, True)])

# 4 · PC11-55f15aa7bb: x ≤ −5 y, por separado, x > 2
q = pregunta("PC11-55f15aa7bb")
assert "x\\leq-5" in q["content"] and "x>2" in q["content"]
fig("p1_reales_04.png", "PC11-55f15aa7bb", R1, [-9.6, 6.6], [-1.4, 1.0], [
    *recta(-8.6, 5.6, 0, Z(-8, 5), flechas=(False, False)), *tramo(None, -5, 0, False, False, a_menos_inf=True, lim=(-8.6, 5.6)),
    *tramo(2, None, 0, True, False, a_mas_inf=True, lim=(-8.6, 5.6))])

# 5 · PC11-43e4e9aeda: A = [1, ∞) y B = (−∞, 7), en dos rectas
q = pregunta("PC11-43e4e9aeda")
assert "A=[1,\\infty)" in q["content"] and "B=(-\\infty,7)" in q["content"]
fig("p1_reales_05.png", "PC11-43e4e9aeda", R1, [-3.8, 10.2], [-3.4, 1.0], [
    *recta(-2.5, 9, 0, Z(-2, 8), flechas=(True, False)), *tramo(1, None, 0, False, False, a_mas_inf=True, lim=(-2.5, 9)),
    txt((-3.4, 0.1), "$A$", size=17),
    *recta(-2.5, 9, -2.2, Z(-2, 8), flechas=(False, True)), *tramo(None, 7, -2.2, False, True, a_menos_inf=True, lim=(-2.5, 9)),
    txt((-3.4, -2.1), "$B$", size=17)])

# 6 · PC11-e1d8338172: los puntos 1 y −2 de la recta (las distancias las calcula el estudiante)
q = pregunta("PC11-e1d8338172")
assert "del punto $1$" in q["content"] and "del punto $-2$" in q["content"]
fig("p1_reales_06.png", "PC11-e1d8338172", R2, [-8.6, 7.6], [-1.4, 1.2], [
    *recta(-7.5, 6.5, 0, Z(-7, 6)), pt((1, 0)), pt((-2, 0)),
    txt((1, 0.5), "punto $1$", size=14), txt((-2, 0.5), "punto $-2$", size=14)])

# 7 · PC11-f7b5a10df5: 18 °C y una diferencia de 4 °C hacia cada lado (sin números en los extremos)
q = pregunta("PC11-f7b5a10df5")
assert "$18\\,^\\circ\\mathrm{C}$" in q["content"] and "$4\\,^\\circ\\mathrm{C}$" in q["content"]
fig("p1_reales_07.png", "PC11-f7b5a10df5", R2, [-1.2, 11.2], [-1.4, 1.8], [
    *recta(-0.2, 10.2, 0, [1, 5, 9], ["", "18", ""], unidad="°C"), pt((5, 0)),
    dim((1, 0), (5, 0), (0, 0.85), "$4$ °C"), dim((5, 0), (9, 0), (0, 0.85), "$4$ °C")])

# 8 · PC11-6b06de6101: diagrama de los conjuntos numéricos, Q dentro de R
q = pregunta("PC11-6b06de6101")
assert "diagrama de conjuntos" in q["content"] and "dentro de $\\mathbb{R}$" in q["content"]
fig("p1_reales_08.png", "PC11-6b06de6101", R1, [-0.4, 12.4], [-0.4, 7.4], [
    poly([(0, 0), (12, 0), (12, 7), (0, 7)]), txt((0.5, 6.45), "ℝ", ha="left", size=24),
    ellipse((4.6, 3.4), 8.2, 5.8), txt((1.6, 5.2), "ℚ", ha="left", va="top", size=22),
    ellipse((5.2, 3.0), 5.6, 3.8), txt((3.0, 4.2), "ℤ", ha="left", va="top", size=22),
    ellipse((5.8, 2.7), 2.8, 2.0), txt((5.8, 2.7), "ℕ", size=22),
    txt((10.6, 3.5), "𝕀", size=22), txt((10.6, 2.6), "irracionales", size=12)])

# 9 · PC11-77d83b418b: la tabla de signos de (x+1)/(x−3), como la da el enunciado
q = pregunta("PC11-77d83b418b")
assert "positivo a la izquierda de $-1$" in q["content"] and "derecha de $3$" in q["content"]
fig("p1_reales_09.png", "PC11-77d83b418b", R2, [-5.6, 7.8], [-1.4, 2.4], [
    *recta(-4.5, 6.5, 0, [-1, 3]), seg((-1, -0.1), (-1, 1.3), dashed=True), seg((3, -0.1), (3, 1.3), dashed=True),
    txt((-3.0, 0.75), "$+$", size=22), txt((1.0, 0.75), "$-$", size=22), txt((5.0, 0.75), "$+$", size=22),
    txt((1.0, 1.85), r"signo de $\dfrac{x+1}{x-3}$", size=15)])

escribir(__file__, 4, figs, filas)
