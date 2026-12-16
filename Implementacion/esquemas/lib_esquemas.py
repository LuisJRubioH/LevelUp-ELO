"""Pequeña biblioteca para dibujar los esquemas de las lecciones de entrada como SVG.

Cada esquema es una función de `esquemas_lecciones.py` que devuelve un `Lienzo`; el SVG se guarda en
esta carpeta con el nombre `<leccion>-esquema-<tema>.svg` y `scripts/render_esquemas.js` lo pasa a
WebP en `frontend/public/leccion/<carpeta>/` (spec 008 FR-111). Coordenadas en píxeles del SVG, con
`y` hacia abajo; los ángulos de `arco` y `marca_angulo` en grados, contra reloj desde el eje x.
Tamaño de letra de 22 a 26 px: el esquema se ve a unos 290 px de ancho en el celular.
"""

import math
from html import escape

BG = "#14141d"
INK = "#e6e8ef"
DIM = "#8a90a2"
TEAL = "#2dd4bf"
VIO = "#a78bfa"
SUN = "#fbbf24"
ROSE = "#fb7185"
EARTH = "#1f3b57"
GRID = "#262636"
FONT = "Inter, Poppins, Arial, sans-serif"
F = 23  # tamaño de letra base


class Lienzo:
    def __init__(self, w: int, h: int):
        self.w, self.h, self.parts = w, h, []

    def svg(self) -> str:
        body = "".join(self.parts)
        return (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='{self.w}' height='{self.h}' "
            f"viewBox='0 0 {self.w} {self.h}'><rect width='{self.w}' height='{self.h}' rx='18' "
            f"fill='{BG}'/>{body}</svg>"
        )

    def raw(self, s: str):
        self.parts.append(s)

    def texto(self, x, y, s, color=INK, size=F, anchor="start", weight=500, italic=False):
        style = " font-style='italic'" if italic else ""
        self.raw(
            f"<text x='{x:.1f}' y='{y:.1f}' fill='{color}' font-size='{size}' font-weight='{weight}' "
            f"text-anchor='{anchor}' font-family='{FONT}'{style}>{escape(s)}</text>"
        )

    def linea(self, x1, y1, x2, y2, color=INK, w=3, dash=None, cap="round", opacity=1):
        d = f" stroke-dasharray='{dash}'" if dash else ""
        o = f" opacity='{opacity}'" if opacity != 1 else ""
        self.raw(
            f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{color}' "
            f"stroke-width='{w}' stroke-linecap='{cap}'{d}{o}/>"
        )

    def flecha(self, x1, y1, x2, y2, color=INK, w=3, head=12):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.linea(x1, y1, bx, by, color, w)
        p1 = (x2 + 0, y2 + 0)
        p2 = (bx + head * 0.55 * math.sin(a), by - head * 0.55 * math.cos(a))
        p3 = (bx - head * 0.55 * math.sin(a), by + head * 0.55 * math.cos(a))
        self.poligono([p1, p2, p3], fill=color, stroke="none")

    def poligono(self, pts, fill="none", stroke=INK, w=3, opacity=1, dash=None):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f" stroke-dasharray='{dash}'" if dash else ""
        o = f" fill-opacity='{opacity}'" if opacity != 1 else ""
        self.raw(
            f"<polygon points='{s}' fill='{fill}' stroke='{stroke}' stroke-width='{w}' "
            f"stroke-linejoin='round'{o}{d}/>"
        )

    def polilinea(self, pts, color=INK, w=3, dash=None):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f" stroke-dasharray='{dash}'" if dash else ""
        self.raw(
            f"<polyline points='{s}' fill='none' stroke='{color}' stroke-width='{w}' "
            f"stroke-linejoin='round' stroke-linecap='round'{d}/>"
        )

    def circulo(self, cx, cy, r, fill="none", stroke=INK, w=3, dash=None, opacity=1):
        d = f" stroke-dasharray='{dash}'" if dash else ""
        o = f" fill-opacity='{opacity}'" if opacity != 1 else ""
        self.raw(
            f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{fill}' stroke='{stroke}' "
            f"stroke-width='{w}'{d}{o}/>"
        )

    def punto(self, x, y, color=INK, r=6):
        self.circulo(x, y, r, fill=color, stroke="none")

    def rect(self, x, y, w, h, fill="none", stroke=INK, sw=3, rx=0, opacity=1):
        o = f" fill-opacity='{opacity}'" if opacity != 1 else ""
        self.raw(
            f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{rx}' "
            f"fill='{fill}' stroke='{stroke}' stroke-width='{sw}'{o}/>"
        )

    def arco(self, cx, cy, r, a0, a1, color=TEAL, w=4):
        """Arco de a0 a a1 grados (contra reloj, y hacia arriba en pantalla)."""
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy - r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
        large = 1 if (a1 - a0) % 360 > 180 else 0
        self.raw(
            f"<path d='M{x0:.1f},{y0:.1f} A{r:.1f},{r:.1f} 0 {large} 0 {x1:.1f},{y1:.1f}' "
            f"fill='none' stroke='{color}' stroke-width='{w}' stroke-linecap='round'/>"
        )

    def marca_angulo(self, vx, vy, a0, a1, r=34, label=None, color=TEAL, lr=None, size=F):
        self.arco(vx, vy, r, a0, a1, color)
        if label:
            m = math.radians((a0 + a1) / 2)
            lr = lr or r + 22
            self.texto(vx + lr * math.cos(m), vy - lr * math.sin(m) + size * 0.35, label, color,
                       size, "middle", 700)

    def angulo_recto(self, vx, vy, a0, s=18, color=DIM):
        """Cuadradito de ángulo recto entre las direcciones a0 y a0+90."""
        u = (math.cos(math.radians(a0)), -math.sin(math.radians(a0)))
        v = (math.cos(math.radians(a0 + 90)), -math.sin(math.radians(a0 + 90)))
        p1 = (vx + s * u[0], vy + s * u[1])
        p2 = (vx + s * (u[0] + v[0]), vy + s * (u[1] + v[1]))
        p3 = (vx + s * v[0], vy + s * v[1])
        self.polilinea([p1, p2, p3], color, 2.5)

    def nota(self, s, color=DIM, size=F - 5):
        self.texto(20, self.h - 16, s, color, size, italic=True)


class Ejes:
    """Un sistema de ejes dentro del rectángulo (x0, y0, w, h) del lienzo."""

    def __init__(self, lz: Lienzo, box, xr, yr):
        self.lz, (self.x0, self.y0, self.w, self.h), self.xr, self.yr = lz, box, xr, yr

    def px(self, x, y):
        X = self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w
        Y = self.y0 + self.h - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h
        return X, Y

    def dibujar(self, color=DIM, xlabel=None, ylabel=None):
        ax0, ay = self.px(self.xr[0], 0) if self.yr[0] <= 0 <= self.yr[1] else self.px(self.xr[0], self.yr[0])
        ax1, _ = self.px(self.xr[1], 0 if self.yr[0] <= 0 <= self.yr[1] else self.yr[0])
        self.lz.flecha(ax0, ay, ax1 + 10, ay, color, 2.5, 10)
        bx, by0 = self.px(0, self.yr[0]) if self.xr[0] <= 0 <= self.xr[1] else self.px(self.xr[0], self.yr[0])
        _, by1 = self.px(0, self.yr[1])
        self.lz.flecha(bx, by0, bx, by1 - 10, color, 2.5, 10)
        if xlabel:
            self.lz.texto(ax1 + 6, ay + 30, xlabel, color, F - 3, "end")
        if ylabel:
            self.lz.texto(bx + 12, by1 + 4, ylabel, color, F - 3)

    def curva(self, f, a, b, color=TEAL, w=4, n=200, dash=None):
        pts = []
        for i in range(n + 1):
            x = a + (b - a) * i / n
            y = f(x)
            if y is None or not (self.yr[0] - 5 <= y <= self.yr[1] + 5):
                if len(pts) > 1:
                    self.lz.polilinea(pts, color, w, dash)
                pts = []
                continue
            pts.append(self.px(x, y))
        if len(pts) > 1:
            self.lz.polilinea(pts, color, w, dash)
