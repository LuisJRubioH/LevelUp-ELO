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
    DIM, EARTH, F, GRID, INK, ROSE, SUN, TEAL, VIO, Ejes, Lienzo,
)

OUT = Path(__file__).resolve().parent
ESQUEMAS = {}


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


def main(argv):
    names = [n for n in ESQUEMAS if not argv or any(n.startswith(a) for a in argv)]
    for name in names:
        (OUT / f"{name}.svg").write_text(ESQUEMAS[name]().svg(), "utf-8")
        print(name)


if __name__ == "__main__":
    main(sys.argv[1:])
