"""Los esquemas de las lecciones de entrada (spec 008 FR-111), dibujados con lib_esquemas.

    python Implementacion/esquemas/esquemas_lecciones.py            # escribe todos los SVG
    python Implementacion/esquemas/esquemas_lecciones.py t10-r0     # solo los de una lección

Luego `node scripts/render_esquemas.js <carpeta> <nombres...>` los pasa a WebP. Cada esquema acompaña
una parada y no da la respuesta de ningún «Calcula». Los dos de T10.A0 se dibujaron a mano antes que
esta biblioteca y no se generan aquí.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_esquemas import (  # noqa: E402
    BG, DIM, EARTH, F, GRID, INK, ROSE, SUN, TEAL, VIO, Ejes, Lienzo,
)

OUT = Path(__file__).resolve().parent
ESQUEMAS = {}
BGLINE = BG


def esquema(name):
    def deco(fn):
        ESQUEMAS[name] = fn
        return fn
    return deco


def rad(d):
    return math.radians(d)


# ───────────────────────── T10.R0 · Medir lo que no se alcanza ─────────────────────────

@esquema("t10-r0-esquema-sombras")
def _():
    lz = Lienzo(640, 400)
    g = 330
    lz.linea(20, g, 620, g, DIM, 2)
    # rayos paralelos
    for x0 in (60, 330):
        lz.linea(x0, 40, x0 + 260 * 1.5 / 1, 40 + 260, SUN, 2, opacity=.35)
    # bastón
    bx, bh = 70, 60
    lz.linea(bx, g, bx, g - bh, VIO, 7)
    lz.linea(bx, g - bh, bx + bh * 1.5, g, SUN, 3)
    lz.linea(bx, g, bx + bh * 1.5, g, "#05050a", 9)
    lz.texto(bx - 10, g - bh / 2 + 8, "1 m", VIO, F, "end", 700)
    lz.texto(bx + bh * 0.75, g + 34, "1,5 m", INK, F, "middle")
    lz.texto(bx + 10, g - bh - 16, "bastón", DIM, F - 3)
    # árbol
    tx, th = 300, 180
    lz.linea(tx, g, tx, g - th, "#5b8f5a", 9)
    lz.circulo(tx, g - th - 10, 34, fill="#2f6b3f", stroke="none")
    lz.linea(tx, g - th, tx + th * 1.5, g, SUN, 3)
    lz.linea(tx, g, tx + th * 1.5, g, "#05050a", 9)
    lz.texto(tx - 14, g - th / 2 + 8, "?", ROSE, F + 6, "end", 800)
    lz.texto(tx + th * 0.75, g + 34, "9 m", INK, F, "middle")
    lz.marca_angulo(bx + bh * 1.5, g, 180 - math.degrees(math.atan(1 / 1.5)), 180, 30, None)
    lz.marca_angulo(tx + th * 1.5, g, 180 - math.degrees(math.atan(1 / 1.5)), 180, 38, None)
    lz.texto(620, 36, "mismos rayos, misma forma", SUN, F - 3, "end", 600)
    return lz


@esquema("t10-r0-esquema-lados")
def _():
    lz = Lienzo(600, 380)
    A, B, C = (90, 300), (470, 300), (470, 80)
    lz.poligono([A, B, C], fill=EARTH, stroke=INK, w=3)
    lz.angulo_recto(B[0], B[1], 90, 22)
    a = math.degrees(math.atan2(B[1] - C[1], B[0] - A[0]))
    lz.marca_angulo(A[0], A[1], 0, a, 60, "α", TEAL, 82)
    lz.texto((A[0] + B[0]) / 2, B[1] + 38, "adyacente", SUN, F, "middle", 700)
    lz.texto(B[0] + 16, (B[1] + C[1]) / 2 + 8, "opuesto", VIO, F, "start", 700)
    lz.texto((A[0] + C[0]) / 2 - 18, (A[1] + C[1]) / 2 - 14, "hipotenusa", INK, F, "end", 700)
    lz.nota("Opuesto y adyacente se nombran mirando desde α.")
    return lz


@esquema("t10-r0-esquema-elevacion")
def _():
    lz = Lienzo(640, 420)
    g = 350
    lz.linea(20, g, 620, g, DIM, 2)
    px, eye = 120, 50
    # persona
    lz.circulo(px, g - eye - 6, 12, fill=INK, stroke="none")
    lz.linea(px, g - eye + 6, px, g - 18, INK, 5)
    lz.linea(px, g - 18, px - 10, g, INK, 5)
    lz.linea(px, g - 18, px + 10, g, INK, 5)
    # edificio
    ex, top = 470, 70
    lz.rect(ex, top, 110, g - top, fill="#24324a", stroke="#3b4d6b")
    for r in range(5):
        for c in range(3):
            lz.rect(ex + 14 + c * 32, top + 20 + r * 50, 18, 26, fill="#3b4d6b", stroke="none")
    ey = g - eye
    lz.linea(px, ey, ex, ey, DIM, 2.5, dash="7 6")
    lz.linea(px, ey, ex, top, SUN, 3.5)
    lz.angulo_recto(ex, ey, 90, 18)
    lz.marca_angulo(px, ey, 0, math.degrees(math.atan2(ey - top, ex - px)), 70, "35°", TEAL, 96)
    lz.texto((px + ex) / 2, ey + 32, "30 m", INK, F, "middle", 700)
    lz.texto(ex - 12, (ey + top) / 2, "opuesto", VIO, F, "end", 700)
    lz.linea(ex - 8, ey, ex - 8, g, VIO, 2, dash="4 4")
    lz.linea(px - 26, ey, px - 26, g, DIM, 2)
    lz.linea(px - 34, ey, px - 18, ey, DIM, 2)
    lz.texto(px - 34, (ey + g) / 2 + 8, "1,6 m", DIM, F - 3, "end")
    lz.texto(ex + 55, top - 16, "azotea", DIM, F - 3, "middle")
    return lz


# ───────────────────────── T10.O0 · Cuando no hay ángulo recto ─────────────────────────

@esquema("t10-o0-esquema-rio")
def _():
    lz = Lienzo(640, 460)
    # río
    lz.rect(0, 200, 640, 110, fill="#1b3a5c", stroke="none")
    for x in range(30, 640, 90):
        lz.polilinea([(x, 255), (x + 15, 250), (x + 30, 255), (x + 45, 250)], "#3d6a96", 2)
    A, B = (200, 390), (420, 390)
    # C a partir de los ángulos 60° y 75°
    c = B[0] - A[0]
    AC = c * math.sin(rad(75)) / math.sin(rad(45))
    C = (A[0] + AC * math.cos(rad(60)), A[1] - AC * math.sin(rad(60)))
    lz.poligono([A, B, C], fill="none", stroke=INK, w=3)
    lz.linea(C[0], C[1], C[0], A[1], VIO, 2.5, dash="7 6")
    lz.angulo_recto(C[0], A[1], 0, 16)
    lz.texto(C[0] + 10, (C[1] + A[1]) / 2 + 30, "h", VIO, F + 2, "start", 700)
    lz.marca_angulo(A[0], A[1], 0, 60, 46, "60°", TEAL, 72)
    lz.marca_angulo(B[0], B[1], 105, 180, 46, "75°", TEAL, 72)
    lz.circulo(C[0], C[1] - 22, 22, fill="#2f6b3f", stroke="none")
    lz.linea(C[0], C[1], C[0], C[1] - 8, "#5b8f5a", 6)
    for p, s, dx, dy in ((A, "A", -16, 30), (B, "B", 16, 30), (C, "C", 30, 4)):
        lz.punto(*p)
        lz.texto(p[0] + dx, p[1] + dy, s, INK, F + 1, "middle", 800)
    lz.texto((A[0] + B[0]) / 2, A[1] + 36, "100 m", SUN, F, "middle", 700)
    lz.texto(620, 186, "otra orilla", DIM, F - 4, "end")
    lz.texto(620, 340, "tu orilla", DIM, F - 4, "end")
    return lz


@esquema("t10-o0-esquema-ambiguo")
def _():
    lz = Lienzo(640, 400)
    s = 34  # px por unidad
    A = (70, 330)
    Cp = (A[0] + 8 * s * math.cos(rad(40)), A[1] - 8 * s * math.sin(rad(40)))
    lz.linea(A[0], A[1], 620, A[1], DIM, 2.5)
    lz.linea(A[0], A[1], Cp[0], Cp[1], INK, 3.5)
    lz.circulo(Cp[0], Cp[1], 6 * s, stroke=DIM, w=2, dash="6 7")
    # cortes con la recta y = A[1]
    dy = A[1] - Cp[1]
    dx = math.sqrt((6 * s) ** 2 - dy ** 2)
    B1, B2 = (Cp[0] - dx, A[1]), (Cp[0] + dx, A[1])
    lz.linea(Cp[0], Cp[1], B1[0], B1[1], VIO, 3.5)
    lz.linea(Cp[0], Cp[1], B2[0], B2[1], ROSE, 3.5)
    lz.marca_angulo(A[0], A[1], 0, 40, 50, "40°", TEAL, 76)
    lz.texto((A[0] + Cp[0]) / 2 - 14, (A[1] + Cp[1]) / 2 - 10, "b = 8", INK, F, "end", 700)
    lz.texto((Cp[0] + B1[0]) / 2 - 34, (Cp[1] + B1[1]) / 2 + 14, "6", VIO, F, "middle", 700)
    lz.texto((Cp[0] + B2[0]) / 2 + 20, (Cp[1] + B2[1]) / 2, "6", ROSE, F, "middle", 700)
    for p, sname, col in ((A, "A", INK), (Cp, "C", INK), (B1, "B₁", VIO), (B2, "B₂", ROSE)):
        lz.punto(*p, col)
    lz.texto(A[0] - 6, A[1] + 32, "A", INK, F, "middle", 800)
    lz.texto(Cp[0], Cp[1] - 18, "C", INK, F, "middle", 800)
    lz.texto(B1[0], B1[1] + 32, "B₁", VIO, F, "middle", 800)
    lz.texto(B2[0], B2[1] + 32, "B₂", ROSE, F, "middle", 800)
    lz.texto(620, 40, "el lado de 6 cabe de dos maneras", DIM, F - 3, "end")
    return lz


# ───────────────────────── T10.F0 · La rueda que se vuelve onda ─────────────────────────

@esquema("t10-f0-esquema-circulo")
def _():
    lz = Lienzo(600, 470)
    cx, cy, R = 320, 250, 160
    lz.linea(60, cy, 560, cy, DIM, 2)
    lz.linea(cx, 60, cx, 430, DIM, 2)
    lz.circulo(cx, cy, R, stroke=INK, w=3)
    for d, col, w in ((30, DIM, 2.5), (150, SUN, 4)):
        px, py = cx + R * math.cos(rad(d)), cy - R * math.sin(rad(d))
        lz.linea(cx, cy, px, py, col, w)
        lz.linea(px, py, px, cy, col if d == 150 else DIM, 2.5, dash="6 6")
        lz.punto(px, py, col, 7)
    P = (cx + R * math.cos(rad(150)), cy - R * math.sin(rad(150)))
    lz.linea(cx, cy + 4, P[0], cy + 4, TEAL, 6)
    lz.texto((cx + P[0]) / 2, cy + 36, "cos θ", TEAL, F, "middle", 700)
    lz.texto(P[0] + 12, cy - 16, "sen θ", VIO, F - 1, "start", 700)
    lz.linea(P[0], P[1], P[0], cy, VIO, 5)
    lz.marca_angulo(cx, cy, 0, 150, 46, None, TEAL)
    lz.texto(cx + 30, cy - 60, "θ", TEAL, F + 2, "middle", 700)
    lz.texto(P[0] - 20, P[1] - 22, "P = (cos θ, sen θ)", SUN, F - 1, "end" if False else "middle", 700)
    lz.texto(cx + R * math.cos(rad(30)) + 10, cy - R * math.sin(rad(30)) - 12, "30°", DIM, F - 3)
    lz.texto(cx + R + 8, cy - 10, "1", DIM, F - 3)
    lz.nota("Radio 1: las coordenadas de P son el coseno y el seno.")
    return lz


@esquema("t10-f0-esquema-noria")
def _():
    lz = Lienzo(760, 420)
    g = 360
    # noria a la izquierda (escala 12 px por m)
    k = 12
    cx, cy, R = 120, g - 12 * k, 10 * k
    lz.linea(20, g, 230, g, DIM, 2)
    lz.circulo(cx, cy, R, stroke=INK, w=3)
    for d in range(0, 360, 45):
        lz.linea(cx, cy, cx + R * math.cos(rad(d)), cy - R * math.sin(rad(d)), DIM, 1.5)
    lz.linea(cx - 40, g, cx, cy, DIM, 3)
    lz.linea(cx + 40, g, cx, cy, DIM, 3)
    c = (cx + R * math.cos(rad(40)), cy - R * math.sin(rad(40)))
    lz.rect(c[0] - 9, c[1] - 9, 18, 18, fill=SUN, stroke="none", rx=3)
    lz.linea(c[0] + 12, c[1], 250, c[1], SUN, 2, dash="5 5")
    # onda a la derecha
    ax = Ejes(lz, (270, g - 22 * k, 330, 22 * k), (0, 360), (0, 22))
    x0, yb = ax.px(0, 0)
    lz.linea(x0, yb, x0 + 340, yb, DIM, 2)
    lz.linea(x0, yb, x0, g - 24 * k, DIM, 2)
    _, ym = ax.px(0, 12)
    xe, _ = ax.px(360, 0)
    lz.linea(x0, ym, xe + 20, ym, TEAL, 2, dash="8 6")
    ax.curva(lambda t: 12 + 10 * math.sin(rad(t)), 0, 360, SUN, 4)
    lz.texto(xe + 28, ym + 8, "línea media", TEAL, F - 4, "start", 700)
    _, yt = ax.px(0, 22)
    lz.linea(x0, yt, xe + 40, yt, DIM, 1.5, dash="3 5")
    lz.linea(xe + 40, ym, xe + 40, yt, VIO, 3)
    lz.texto(xe + 50, (ym + yt) / 2 + 8, "amplitud", VIO, F - 4, "start", 700)
    xp = xe
    lz.linea(x0, yb + 26, xp, yb + 26, INK, 2)
    lz.linea(x0, yb + 18, x0, yb + 34, INK, 2)
    lz.linea(xp, yb + 18, xp, yb + 34, INK, 2)
    lz.texto((x0 + xp) / 2, yb + 54, "periodo: una vuelta", INK, F - 3, "middle", 700)
    lz.texto(x0 - 8, yt + 6, "h", DIM, F - 3, "end")
    lz.texto(cx, 30, "la cabina sube y baja…", DIM, F - 4, "middle")
    lz.texto(435, 30, "…y su altura dibuja una onda", DIM, F - 4, "middle")
    return lz


# ───────────────────────── T10.I0 · Igualdades que valen siempre ─────────────────────────

@esquema("t10-i0-esquema-pitagoras")
def _():
    lz = Lienzo(560, 440)
    cx, cy, R = 230, 250, 170
    lz.linea(30, cy, 450, cy, DIM, 2)
    lz.linea(cx, 50, cx, 430, DIM, 2)
    lz.circulo(cx, cy, R, stroke=DIM, w=2.5)
    d = 50
    P = (cx + R * math.cos(rad(d)), cy - R * math.sin(rad(d)))
    lz.poligono([(cx, cy), (P[0], cy), P], fill=EARTH, stroke="none")
    lz.linea(cx, cy, P[0], P[1], INK, 4)
    lz.linea(cx, cy, P[0], cy, TEAL, 5)
    lz.linea(P[0], cy, P[0], P[1], VIO, 5)
    lz.angulo_recto(P[0], cy, 90, 16)
    lz.marca_angulo(cx, cy, 0, d, 40, "x", TEAL, 60)
    lz.punto(*P, SUN, 7)
    lz.texto((cx + P[0]) / 2, cy + 34, "cos x", TEAL, F, "middle", 700)
    lz.texto(P[0] + 12, (cy + P[1]) / 2 + 8, "sen x", VIO, F, "start", 700)
    lz.texto((cx + P[0]) / 2 - 16, (cy + P[1]) / 2 - 8, "1", INK, F + 2, "end", 800)
    lz.texto(540, 70, "cos²x + sen²x = 1", SUN, F, "end", 700)
    lz.texto(540, 102, "para cualquier x", DIM, F - 4, "end")
    return lz


@esquema("t10-i0-esquema-dos-soluciones")
def _():
    lz = Lienzo(560, 440)
    cx, cy, R = 280, 260, 160
    lz.linea(60, cy, 500, cy, DIM, 2)
    lz.linea(cx, 60, cx, 440, DIM, 2)
    lz.circulo(cx, cy, R, stroke=DIM, w=2.5)
    yh = cy - R / 2
    lz.linea(70, yh, 490, yh, SUN, 3, dash="9 7")
    lz.texto(490, yh - 12, "altura ½", SUN, F - 2, "end", 700)
    for d, col in ((30, TEAL), (150, VIO)):
        P = (cx + R * math.cos(rad(d)), cy - R * math.sin(rad(d)))
        lz.linea(cx, cy, P[0], P[1], col, 4)
        lz.punto(*P, col, 8)
    lz.marca_angulo(cx, cy, 0, 30, 54, "30°", TEAL, 80)
    lz.marca_angulo(cx, cy, 0, 150, 34, None, VIO)
    lz.texto(cx - 18, cy - 46, "150°", VIO, F - 1, "end", 700)
    lz.texto(cx, 40, "sen x = ½ en dos puntos de cada vuelta", DIM, F - 3, "middle")
    return lz


# ───────────────────────── T10.G0 · Curvas que son ecuaciones ─────────────────────────

def cuadricula(lz, ax, xr, yr):
    for x in range(xr[0], xr[1] + 1):
        a, b = ax.px(x, yr[0]), ax.px(x, yr[1])
        lz.linea(a[0], a[1], b[0], b[1], GRID, 1.5)
    for y in range(yr[0], yr[1] + 1):
        a, b = ax.px(xr[0], y), ax.px(xr[1], y)
        lz.linea(a[0], a[1], b[0], b[1], GRID, 1.5)


@esquema("t10-g0-esquema-distancia")
def _():
    lz = Lienzo(520, 460)
    ax = Ejes(lz, (50, 30, 420, 380), (0, 9), (0, 11))
    cuadricula(lz, ax, (0, 9), (0, 11))
    ax.dibujar()
    A, B, Cq = ax.px(1, 2), ax.px(7, 10), ax.px(7, 2)
    lz.linea(*A, *Cq, TEAL, 4)
    lz.linea(*Cq, *B, VIO, 4)
    lz.linea(*A, *B, SUN, 5)
    lz.angulo_recto(Cq[0], Cq[1], 90, 16)
    lz.texto((A[0] + Cq[0]) / 2, A[1] + 32, "6", TEAL, F + 2, "middle", 800)
    lz.texto(Cq[0] + 14, (Cq[1] + B[1]) / 2 + 8, "8", VIO, F + 2, "start", 800)
    lz.texto((A[0] + B[0]) / 2 - 16, (A[1] + B[1]) / 2 - 6, "d", SUN, F + 4, "end", 800)
    for p, t in ((A, "A(1, 2)"), (B, "B(7, 10)")):
        lz.punto(*p, INK, 7)
    lz.texto(A[0] - 8, A[1] + 32, "A(1, 2)", INK, F - 2, "middle", 700)
    lz.texto(B[0] - 12, B[1] - 6, "B(7, 10)", INK, F - 2, "end", 700)
    return lz


@esquema("t10-g0-esquema-parabola")
def _():
    lz = Lienzo(560, 440)
    ax = Ejes(lz, (40, 30, 480, 360), (-7, 7), (-3, 8))
    ax.dibujar()
    a, b = ax.px(-7, -2), ax.px(7, -2)
    lz.linea(a[0], a[1], b[0], b[1], ROSE, 3)
    lz.texto(b[0], b[1] + 30, "directriz", ROSE, F - 2, "end", 700)
    ax.curva(lambda x: x * x / 8, -7, 7, TEAL, 4)
    Fp, P, Pd = ax.px(0, 2), ax.px(4, 2), ax.px(4, -2)
    lz.linea(*Fp, *P, SUN, 3.5)
    lz.linea(*P, *Pd, SUN, 3.5, dash="7 6")
    lz.punto(*Fp, SUN, 8)
    lz.punto(*P, INK, 7)
    lz.texto(Fp[0] - 12, Fp[1] - 12, "foco", SUN, F - 2, "end", 700)
    lz.texto((Fp[0] + P[0]) / 2, Fp[1] - 12, "4", SUN, F, "middle", 800)
    lz.texto(P[0] + 12, (P[1] + Pd[1]) / 2 + 8, "4", SUN, F, "start", 800)
    lz.texto(P[0] + 26, P[1] + 30, "(4, 2)", INK, F - 3, "start", 700)
    lz.texto(ax.px(6.6, 0)[0], ax.px(0, 6.9)[1], "x² = 8y", TEAL, F, "end", 700)
    return lz


@esquema("t10-g0-esquema-elipse")
def _():
    lz = Lienzo(600, 380)
    cx, cy, k = 300, 190, 48
    a, b = 5 * k, 3 * k
    lz.raw(f"<ellipse cx='{cx}' cy='{cy}' rx='{a}' ry='{b}' fill='none' stroke='{TEAL}' stroke-width='4'/>")
    F1, F2 = (cx - 4 * k, cy), (cx + 4 * k, cy)
    t = rad(60)
    P = (cx + a * math.cos(t), cy - b * math.sin(t))
    lz.linea(*F1, *P, SUN, 3.5)
    lz.linea(*F2, *P, SUN, 3.5)
    for f in (F1, F2):
        lz.rect(f[0] - 5, f[1] - 14, 10, 28, fill="#8b5a2b", stroke="none", rx=2)
    lz.punto(*P, INK, 8)
    lz.linea(F1[0], cy + 40, F2[0], cy + 40, DIM, 2)
    lz.linea(F1[0], cy + 32, F1[0], cy + 48, DIM, 2)
    lz.linea(F2[0], cy + 32, F2[0], cy + 48, DIM, 2)
    lz.texto(cx, cy + 72, "8 m entre estacas", DIM, F - 3, "middle")
    lz.texto(P[0] + 14, P[1] - 12, "palo", INK, F - 2, "start", 700)
    lz.texto(20, 34, "la cuerda tensa mide siempre 10 m", SUN, F - 3, "start", 700)
    return lz


# ───────────────────────── C11.F0 · Máquinas de entrada y salida ─────────────────────────

def maquina(lz, x, y, w, h, regla, color=VIO):
    lz.rect(x, y, w, h, fill="#221d3a", stroke=color, sw=3, rx=14)
    lz.texto(x + w / 2, y + h / 2 + 8, regla, INK, F - 1, "middle", 700)


@esquema("c11-f0-esquema-maquina")
def _():
    lz = Lienzo(640, 470)
    # la máquina del taxi
    maquina(lz, 200, 40, 240, 90, "4 000 + 1 000·x")
    lz.flecha(70, 85, 192, 85, TEAL, 4, 14)
    lz.flecha(448, 85, 570, 85, SUN, 4, 14)
    lz.texto(70, 66, "km", TEAL, F, "start", 700)
    lz.texto(570, 66, "pesos", SUN, F, "end", 700)
    lz.texto(320, 160, "una entrada, una sola salida", DIM, F - 3, "middle")
    # dos diagramas de flechas
    def lista(x, ys, textos, color):
        for yy, t in zip(ys, textos):
            lz.rect(x - 58, yy - 22, 116, 40, fill="#1d1d2a", stroke=color, sw=2, rx=10)
            lz.texto(x, yy + 7, t, INK, F - 3, "middle", 600)
    ys = (240, 300, 360)
    # sí es función
    lista(70, ys, ("Ana", "Luis", "Eva"), TEAL)
    lista(240, (255, 345), ("1,60 m", "1,72 m"), SUN)
    for a, b in ((240, 255), (300, 345), (360, 255)):
        lz.flecha(130, a, 180, b, INK, 2.5, 10)
    lz.texto(155, 425, "sí es función", TEAL, F - 2, "middle", 700)
    # no es función
    lista(400, (255, 345), ("1,60 m", "1,72 m"), SUN)
    lista(570, ys, ("Ana", "Luis", "Eva"), TEAL)
    for a, b in ((255, 240), (345, 300), (255, 360)):
        lz.flecha(460, a, 510, b, ROSE if a == 255 else INK, 2.5, 10)
    lz.texto(485, 425, "no es función", ROSE, F - 2, "middle", 700)
    lz.texto(485, 455, "1,60 m tiene dos salidas", DIM, F - 5, "middle")
    lz.linea(320, 210, 320, 440, GRID, 2)
    return lz


@esquema("c11-f0-esquema-familias")
def _():
    lz = Lienzo(660, 400)
    datos = (("A", (3, 5, 7, 9, 11), "+2 cada vez", TEAL),
             ("B", (0, 1, 4, 9, 16), "+1, +3, +5, +7", VIO),
             ("C", (3, 6, 12, 24, 48), "×2 cada vez", SUN))
    for i, (nombre, ys, nota, col) in enumerate(datos):
        x0 = 30 + i * 210
        top = max(ys)
        ax = Ejes(lz, (x0 + 10, 70, 170, 230), (0, 4.4), (0, top * 1.08))
        ax.dibujar()
        pts = [ax.px(x, y) for x, y in enumerate(ys)]
        lz.polilinea(pts, col, 2.5, dash="5 6")
        for p in pts:
            lz.punto(*p, col, 7)
        lz.texto(x0 + 95, 46, nombre, col, F + 2, "middle", 800)
        lz.texto(x0 + 95, 340, nota, col, F - 4, "middle", 700)
    lz.texto(330, 384, "x = 0, 1, 2, 3, 4", DIM, F - 5, "middle")
    return lz


@esquema("c11-f0-esquema-mover")
def _():
    lz = Lienzo(560, 420)
    ax = Ejes(lz, (40, 30, 480, 340), (-3, 8.5), (-1, 9))
    cuadricula(lz, ax, (-3, 8), (-1, 9))
    ax.dibujar()
    ax.curva(lambda x: x * x, -3, 3, DIM, 3.5, dash="8 7")
    ax.curva(lambda x: (x - 3) ** 2 + 1, 0, 6, TEAL, 4.5)
    O, V = ax.px(0, 0), ax.px(3, 1)
    lz.flecha(O[0] + 8, O[1] - 3, V[0] - 10, V[1] + 3, SUN, 3.5, 14)
    lz.punto(*O, DIM, 7)
    lz.punto(*V, TEAL, 8)
    lz.texto(*ax.px(-2.7, 8.3), "x²", DIM, F, "start", 700)
    lz.texto(*ax.px(8.3, 6), "(x − 3)² + 1", TEAL, F - 1, "end", 700)
    lz.texto(V[0] + 22, V[1] + 10, "(3, 1)", TEAL, F - 3, "start", 700)
    lz.texto(O[0] - 12, O[1] + 34, "(0, 0)", DIM, F - 3, "end", 700)
    return lz


@esquema("c11-f0-esquema-cadena")
def _():
    lz = Lienzo(660, 330)
    y = 90
    for x, t, col in ((50, "K", INK), (330, "C", TEAL), (610, "F", SUN)):
        lz.circulo(x, y, 34, fill="#1d1d2a", stroke=col, w=3)
        lz.texto(x, y + 9, t, col, F + 3, "middle", 800)
    maquina(lz, 110, y - 32, 160, 64, "− 273,15", TEAL)
    maquina(lz, 390, y - 32, 160, 64, "× 1,8 + 32", SUN)
    lz.flecha(86, y, 106, y, INK, 3, 10)
    lz.flecha(274, y, 294, y, INK, 3, 10)
    lz.flecha(366, y, 386, y, INK, 3, 10)
    lz.flecha(554, y, 574, y, INK, 3, 10)
    lz.texto(330, 30, "componer: la salida de una entra en la otra", DIM, F - 4, "middle")
    # la inversa
    y2 = 240
    lz.circulo(330, y2, 34, fill="#1d1d2a", stroke=TEAL, w=3)
    lz.texto(330, y2 + 9, "C", TEAL, F + 3, "middle", 800)
    lz.circulo(610, y2, 34, fill="#1d1d2a", stroke=SUN, w=3)
    lz.texto(610, y2 + 9, "F", SUN, F + 3, "middle", 800)
    maquina(lz, 390, y2 - 32, 160, 64, "− 32, ÷ 1,8", ROSE)
    lz.flecha(574, y2, 554, y2, INK, 3, 10)
    lz.flecha(386, y2, 366, y2, INK, 3, 10)
    lz.texto(260, y2 - 8, "la inversa", ROSE, F - 1, "end", 700)
    lz.texto(260, y2 + 22, "deshace al revés", DIM, F - 4, "end")
    return lz


# ───────────────────────── C11.L0 · Exploración de lo infinitesimal ─────────────────────────

@esquema("c11-l0-esquema-chocolate")
def _():
    lz = Lienzo(560, 420)
    x, y, w, h = 70, 40, 420, 320
    cols = ["#6b4226", "#7f5030", "#93603a", "#a77044", "#bb804e", "#cf9058", "#e0a062"]
    for i in range(10):
        c = cols[min(i, len(cols) - 1)]
        if i % 2 == 0:
            lz.rect(x, y, w / 2, h, fill=c, stroke=BGLINE, sw=3)
            if i == 0:
                lz.texto(x + w / 4, y + h / 2 + 10, "½", INK, F + 10, "middle", 800)
            x += w / 2
            w /= 2
        else:
            lz.rect(x, y, w, h / 2, fill=c, stroke=BGLINE, sw=3)
            if i == 1:
                lz.texto(x + w / 2, y + h / 4 + 10, "¼", INK, F + 6, "middle", 800)
            y += h / 2
            h /= 2
    lz.rect(70, 40, 420, 320, fill="none", stroke=INK, sw=3, rx=4)
    lz.rect(x, y, w, h, fill="none", stroke=SUN, sw=2)
    lz.texto(490, 395, "lo que queda nunca es cero", SUN, F - 3, "end", 700)
    return lz


@esquema("c11-l0-esquema-poligonos")
def _():
    lz = Lienzo(660, 330)
    R = 90
    for i, n in enumerate((6, 12, 24)):
        cx, cy = 115 + i * 215, 150
        pts = [(cx + R * math.cos(2 * math.pi * k / n + math.pi / 2),
                cy - R * math.sin(2 * math.pi * k / n + math.pi / 2)) for k in range(n)]
        lz.circulo(cx, cy, R, fill=ROSE, stroke="none", opacity=.55)
        lz.poligono(pts, fill=EARTH, stroke=TEAL, w=2.5)
        for p in (pts if n < 24 else []):
            lz.linea(cx, cy, p[0], p[1], DIM, 1.2)
        lz.circulo(cx, cy, R, stroke=INK, w=2.5)
        lz.texto(cx, cy + R + 44, f"{n} lados", INK, F - 1, "middle", 700)
    lz.texto(330, 34, "lo rojo se achica, pero no desaparece", ROSE, F - 3, "middle", 700)
    return lz


@esquema("c11-l0-esquema-secantes")
def _():
    lz = Lienzo(560, 460)
    ax = Ejes(lz, (40, 30, 470, 380), (-0.4, 2.3), (-0.4, 4.6))
    ax.dibujar()
    ax.curva(lambda x: x * x, -0.4, 2.15, INK, 4)
    P = ax.px(1, 1)
    for h, col in ((1, ROSE), (0.5, SUN), (0.2, VIO)):
        m = 2 + h
        ax.curva(lambda x: 1 + m * (x - 1), 0.2, 2.2, col, 2.5)
        Q = ax.px(1 + h, (1 + h) ** 2)
        lz.punto(*Q, col, 7)
    ax.curva(lambda x: 1 + 2 * (x - 1), 0.25, 2.2, TEAL, 3, dash="9 7")
    lz.punto(*P, INK, 8)
    lz.texto(P[0] + 16, P[1] + 24, "P", INK, F, "start", 800)
    Q1 = ax.px(2, 4)
    lz.texto(Q1[0] - 14, Q1[1] - 4, "Q", ROSE, F, "end", 800)
    lz.texto(530, 440, "tangente", TEAL, F - 2, "end", 700)
    lz.texto(130, 60, "Q se acerca a P:", DIM, F - 3)
    lz.texto(130, 90, "h = 1; 0,5; 0,2…", DIM, F - 3)
    a, b = ax.px(1, 0), ax.px(2, 0)
    lz.linea(a[0], a[1] + 22, b[0], b[1] + 22, ROSE, 2)
    lz.texto((a[0] + b[0]) / 2, a[1] + 50, "h", ROSE, F, "middle", 800)
    return lz


# ───────────────────────── C11.R0 · Repaso de expresiones algebraicas ─────────────────────────

@esquema("c11-r0-esquema-semejantes")
def _():
    lz = Lienzo(640, 360)
    S, T = 78, 26
    for i in range(3):
        lz.rect(40 + i * (S + 12), 90, S, S, fill="#1f4f4a", stroke=TEAL, sw=2.5, rx=4)
        lz.texto(40 + i * (S + 12) + S / 2, 90 + S / 2 + 8, "x²", INK, F - 2, "middle", 700)
    for i in range(4):
        lz.rect(370 + i * (T + 12), 90, T, S, fill="#3a2f63", stroke=VIO, sw=2.5, rx=4)
    lz.texto(370 + 2 * (T + 12) - 6, 90 + S + 36, "x  x  x  x", VIO, F - 4, "middle", 700)
    lz.texto(40 + 1.5 * S + 12, 60, "3x²", TEAL, F + 2, "middle", 800)
    lz.texto(370 + 2 * (T + 12) - 6, 60, "4x", VIO, F + 2, "middle", 800)
    lz.texto(325, 140, "+", INK, F + 10, "middle", 700)
    lz.texto(320, 260, "Formas distintas: no se juntan en una sola.", INK, F - 3, "middle", 600)
    lz.texto(320, 296, "3x² + 4x se queda así.", SUN, F - 1, "middle", 700)
    return lz


@esquema("c11-r0-esquema-binomio")
def _():
    lz = Lienzo(520, 460)
    x0, y0, a, b = 90, 60, 230, 110
    lz.rect(x0, y0, a, a, fill="#1f4f4a", stroke=INK, sw=2.5)
    lz.rect(x0 + a, y0, b, a, fill="#3a2f63", stroke=INK, sw=2.5)
    lz.rect(x0, y0 + a, a, b, fill="#3a2f63", stroke=INK, sw=2.5)
    lz.rect(x0 + a, y0 + a, b, b, fill="#4a3a12", stroke=INK, sw=2.5)
    lz.texto(x0 + a / 2, y0 + a / 2 + 10, "a²", INK, F + 6, "middle", 800)
    lz.texto(x0 + a + b / 2, y0 + a / 2 + 8, "ab", VIO, F + 2, "middle", 800)
    lz.texto(x0 + a / 2, y0 + a + b / 2 + 8, "ab", VIO, F + 2, "middle", 800)
    lz.texto(x0 + a + b / 2, y0 + a + b / 2 + 8, "b²", SUN, F + 2, "middle", 800)
    lz.texto(x0 + a / 2, y0 - 16, "a", TEAL, F, "middle", 700)
    lz.texto(x0 + a + b / 2, y0 - 16, "b", SUN, F, "middle", 700)
    lz.texto(x0 - 16, y0 + a / 2 + 8, "a", TEAL, F, "end", 700)
    lz.texto(x0 - 16, y0 + a + b / 2 + 8, "b", SUN, F, "end", 700)
    lz.texto(260, 440, "(a + b)² tiene cuatro pedazos, no dos", DIM, F - 3, "middle")
    return lz


@esquema("c11-r0-esquema-diferencia")
def _():
    lz = Lienzo(720, 380)
    a, b = 190, 70
    x0, y0 = 40, 80
    A, B = "#1f4f4a", "#3a2f63"
    lz.rect(x0, y0, a - b, a, fill=A, stroke=INK, sw=2.5)
    lz.rect(x0 + a - b, y0, b, a - b, fill=B, stroke=INK, sw=2.5)
    lz.rect(x0 + a - b, y0 + a - b, b, b, fill=BG, stroke=ROSE, sw=2.5, opacity=1)
    lz.texto(x0 + a - b / 2, y0 + a - b / 2 + 8, "b²", ROSE, F, "middle", 800)
    lz.texto(x0 + a / 2, y0 - 16, "a", TEAL, F, "middle", 700)
    lz.texto(x0 + a / 2, y0 + a + 44, "a² − b²", INK, F, "middle", 700)
    lz.flecha(260, y0 + a / 2, 320, y0 + a / 2, SUN, 3.5, 14)
    # la pieza grande se acuesta y la tira se pone al lado: (a + b) × (a − b)
    rx, ry = 350, y0 + b
    lz.rect(rx, ry, a, a - b, fill=A, stroke=INK, sw=2.5)
    lz.rect(rx + a, ry, b, a - b, fill=B, stroke=INK, sw=2.5)
    lz.rect(rx, ry, a + b, a - b, fill="none", stroke=SUN, sw=3.5)
    lz.texto(rx + (a + b) / 2, ry - 16, "a + b", SUN, F, "middle", 700)
    lz.texto(rx + a + b + 12, ry + (a - b) / 2 + 8, "a − b", SUN, F - 2, "start", 700)
    lz.texto(rx + (a + b) / 2, y0 + a + 44, "(a + b)(a − b)", INK, F, "middle", 700)
    lz.texto(360, 34, "se acuesta la pieza verde y la morada va al lado", DIM, F - 4, "middle")
    return lz


# ───────────────────────── C11.D0 · La velocidad de un instante ─────────────────────────

@esquema("c11-d0-esquema-caida")
def _():
    lz = Lienzo(560, 470)
    k, top = 7, 80
    lz.rect(40, top - 44, 220, 24, fill="#3b4d6b", stroke="none")
    lz.texto(150, top - 54, "puente", DIM, F - 4, "middle")
    lz.linea(90, top, 90, top + 45 * k + 10, DIM, 2)
    for m in range(0, 50, 10):
        y = top + m * k
        lz.linea(82, y, 98, y, DIM, 2)
        lz.texto(74, y + 7, f"{m}", DIM, F - 5, "end")
    lz.texto(74, top + 45 * k + 40, "m", DIM, F - 5, "end")
    for t, col in ((0, DIM), (1, TEAL), (2, SUN), (3, ROSE)):
        y = top + 5 * t * t * k
        lz.circulo(200, y, 13, fill=col, stroke="none", opacity=.9)
        lz.linea(120, y, 182, y, col, 1.5, dash="4 5")
        lz.texto(230, y + 8, f"t = {t} s", col, F - 2, "start", 700)
        lz.texto(340, y + 8, f"{5 * t * t} m", INK, F - 2, "start", 600)
    lz.texto(530, 455, "cada segundo cae más que el anterior", DIM, F - 4, "end")
    return lz


@esquema("c11-d0-esquema-lupa")
def _():
    lz = Lienzo(680, 440)
    ax = Ejes(lz, (40, 30, 330, 370), (-0.3, 4.4), (-1, 17))
    ax.dibujar()
    ax.curva(lambda x: x * x, -0.3, 4.1, INK, 4)
    ax.curva(lambda x: 6 * x - 9, 1.6, 4.3, TEAL, 3, dash="9 7")
    P = ax.px(3, 9)
    lz.punto(*P, SUN, 7)
    lz.circulo(*P, 34, stroke=SUN, w=3)
    lz.texto(P[0] - 40, P[1] - 6, "(3, 9)", SUN, F - 3, "end", 700)
    # lupa
    cx, cy, R = 545, 200, 120
    lz.linea(P[0] + 30, P[1] - 14, cx - R + 6, cy - 50, SUN, 2, dash="5 6")
    lz.linea(P[0] + 30, P[1] + 14, cx - R + 6, cy + 50, SUN, 2, dash="5 6")
    lz.raw(f"<defs><clipPath id='lupa'><circle cx='{cx}' cy='{cy}' r='{R}'/></clipPath></defs>")
    lz.circulo(cx, cy, R, fill="#1a1a28", stroke="none")
    lz.raw("<g clip-path='url(#lupa)'>")
    z = Ejes(lz, (cx - R, cy - R, 2 * R, 2 * R), (2.8, 3.2), (7.8, 10.2))
    z.curva(lambda x: x * x, 2.7, 3.3, INK, 5)
    z.curva(lambda x: 6 * x - 9, 2.7, 3.3, TEAL, 3, dash="9 7")
    lz.punto(*z.px(3, 9), SUN, 8)
    lz.raw("</g>")
    lz.circulo(cx, cy, R, stroke=SUN, w=4)
    lz.texto(cx, cy + R + 36, "de cerca, casi iguales", DIM, F - 4, "middle")
    lz.texto(*ax.px(3.7, 15.5), "x²", INK, F, "end", 700)
    lz.texto(60, 420, "tangente", TEAL, F - 3, "start", 700)
    return lz


# ───────────────────────── C11.P0 · Lo que la pendiente dice de la forma ─────────────────────────

@esquema("c11-p0-esquema-caja")
def _():
    lz = Lienzo(680, 420)
    s, x0, y0 = 300, 40, 60
    u = s / 18
    c = 3.4 * u
    lz.rect(x0, y0, s, s, fill="#6b4c2e", stroke=INK, sw=2.5)
    for dx, dy in ((0, 0), (s - c, 0), (0, s - c), (s - c, s - c)):
        lz.rect(x0 + dx, y0 + dy, c, c, fill=BG, stroke=ROSE, sw=2.5)
    for v in (c, s - c):
        lz.linea(x0 + v, y0 + c, x0 + v, y0 + s - c, SUN, 2, dash="6 6")
        lz.linea(x0 + c, y0 + v, x0 + s - c, y0 + v, SUN, 2, dash="6 6")
    lz.texto(x0 + s / 2, y0 - 16, "18 cm", INK, F - 2, "middle", 700)
    lz.texto(x0 + c / 2, y0 + c / 2 + 8, "x", ROSE, F, "middle", 800)
    lz.texto(x0 + s / 2, y0 + s / 2 + 8, "18 − 2x", INK, F - 2, "middle", 700)
    lz.texto(x0 + s / 2, y0 + s + 34, "se dobla por las líneas", SUN, F - 4, "middle")
    # caja
    bx, by, w, h, d = 430, 210, 170, 70, 70
    o = (d * 0.7, -d * 0.5)
    front = [(bx, by), (bx + w, by), (bx + w, by + h), (bx, by + h)]
    lz.poligono([(bx, by), (bx + o[0], by + o[1]), (bx + w + o[0], by + o[1]), (bx + w, by)],
                fill="#3e2c1a", stroke=INK, w=2.5)
    lz.poligono([(bx + w, by), (bx + w + o[0], by + o[1]), (bx + w + o[0], by + h + o[1]),
                 (bx + w, by + h)], fill="#5a3f25", stroke=INK, w=2.5)
    lz.poligono(front, fill="#6b4c2e", stroke=INK, w=2.5)
    lz.texto(bx - 12, by + h / 2 + 8, "x", ROSE, F, "end", 800)
    lz.texto(bx + w / 2, by + h + 34, "18 − 2x", INK, F - 2, "middle", 700)
    lz.texto(bx + w / 2 + 30, by - 70, "caja sin tapa", DIM, F - 4, "middle")
    return lz


@esquema("c11-p0-esquema-volumen")
def _():
    lz = Lienzo(600, 420)
    ax = Ejes(lz, (60, 30, 480, 320), (0, 9.4), (0, 500))
    ax.dibujar(xlabel="x")
    V = lambda x: x * (18 - 2 * x) ** 2  # noqa: E731
    dV = lambda x: 12 * (x - 3) * (x - 9)  # noqa: E731
    ax.curva(V, 0, 9, INK, 4)
    for x0, col, txt, dy in ((1.2, TEAL, "V′ > 0", 40), (3, SUN, "V′ = 0", -24), (6, ROSE, "V′ < 0", -30)):
        m = dV(x0)
        a, b = ax.px(x0 - 0.7, V(x0) - 0.7 * m), ax.px(x0 + 0.7, V(x0) + 0.7 * m)
        lz.linea(*a, *b, col, 4)
        p = ax.px(x0, V(x0))
        lz.punto(*p, col, 7)
        lz.texto(p[0] + (30 if x0 != 3 else 0), p[1] + dy, txt, col, F - 1, "start" if x0 != 3 else "middle", 800)
    for t, x in (("sube", 1.5), ("baja", 6.6)):
        lz.texto(ax.px(x, 0)[0], ax.px(0, 0)[1] - 16, t, DIM, F - 3, "middle")
    lz.texto(ax.px(0, 0)[0] - 10, ax.px(0, 480)[1] + 6, "V", DIM, F - 3, "end")
    lz.texto(*ax.px(9, 0), "", DIM)
    lz.texto(ax.px(9, 0)[0], ax.px(0, 0)[1] + 30, "9", DIM, F - 4, "middle")
    lz.texto(ax.px(0, 0)[0], ax.px(0, 0)[1] + 30, "0", DIM, F - 4, "middle")
    return lz


@esquema("c11-p0-esquema-concavidad")
def _():
    lz = Lienzo(660, 400)
    for i, (f, df, col, nombre, forma) in enumerate((
        (lambda x: x * x, lambda x: 2 * x, TEAL, "acelera", "vaso"),
        (lambda x: 4 - (2 - x) ** 2, lambda x: 2 * (2 - x), VIO, "frena", "cúpula"),
    )):
        x0 = 30 + i * 320
        ax = Ejes(lz, (x0 + 20, 60, 250, 230), (0, 2.2), (0, 4.4))
        ax.dibujar()
        ax.curva(f, 0, 2, col, 4.5)
        for t in (0.5, 1.5):
            m = df(t)
            a, b = ax.px(t - 0.35, f(t) - 0.35 * m), ax.px(t + 0.35, f(t) + 0.35 * m)
            lz.linea(*a, *b, SUN, 3)
            lz.punto(*ax.px(t, f(t)), SUN, 6)
        lz.texto(x0 + 145, 40, nombre, col, F, "middle", 800)
        lz.texto(x0 + 145, 330, forma, col, F - 1, "middle", 700)
        lz.texto(x0 + 145, 362, "la pendiente " + ("aumenta" if i == 0 else "disminuye"), DIM, F - 4, "middle")
    return lz



def main(argv):
    names = [n for n in ESQUEMAS if not argv or any(n.startswith(a) for a in argv)]
    for name in names:
        (OUT / f"{name}.svg").write_text(ESQUEMAS[name]().svg(), "utf-8")
        print(name)


if __name__ == "__main__":
    main(sys.argv[1:])
