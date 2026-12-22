"""Draw the pixel-art course banners of frontend/public/banners/ (QA 2026-12-09 #9).

Same style as the hand-made ones: a 1536×672 sky on a 12 px grid, pixel stars and sparkles,
three layers of pixel mountains, the title in Press Start 2P (one font pixel = 12 px) and a
formula in a translucent box (matplotlib mathtext). Press Start 2P squashes its accented
capitals into the 8 px cell, so an accented capital is drawn as the plain letter with the
accent above it, the way the original «Álgebra» banner did.

    python scripts/make_course_banners.py --font PressStart2P.ttf [--only algebra ...]

The font: Press Start 2P (SIL OFL), e.g. the TTF from Google Fonts. The random layout is
seeded by the banner's name, so a run redraws the same picture.

Since 2026-12-22 the school and contest courses use the illustrated WebP banners of encargos 22 and 23
(`CourseBanner.tsx`); this script is kept only to redraw a PNG banner for a course without one.
"""

from __future__ import annotations

import argparse
import io
import random
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, CELL = 1536, 672, 12
OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "banners"


@dataclass
class Banner:
    file: str
    lines: list[str]
    formula: str
    sky: str
    stars: str
    mountains: tuple[str, str, str]  # back, middle, front
    seed: str = ""
    extra: dict = field(default_factory=dict)


BANNERS = [
    Banner(
        "aritmetica.png",
        ["Aritmética", "+ - × ÷"],
        r"$a^m\cdot a^n=a^{m+n}$",
        sky="#132b13",
        stars="#eef0a0",
        mountains=("#90a955", "#4f772d", "#31572c"),
    ),
    Banner(
        "algebra.png",
        ["Álgebra", "ax^2+bx+c"],
        r"$x=\dfrac{-b\pm\sqrt{b^2-4ac}}{2a}$",
        sky="#03045e",
        stars="#bfeaf5",
        mountains=("#00b4d8", "#0077b6", "#023e8a"),
    ),
    Banner(
        "precalculo.png",
        ["Precálculo", "y cálculo"],
        r"$\lim_{h\to 0}\dfrac{f(x+h)-f(x)}{h}$",
        sky="#1d0f3f",
        stars="#e9d8fd",
        mountains=("#b388eb", "#8338ec", "#5a189a"),
    ),
    Banner(
        "saber11.png",
        ["Saber 11", "Matemáticas"],
        r"$y=mx+b$",
        sky="#0b2239",
        stars="#ffe8a3",
        mountains=("#ffb703", "#fb8500", "#c2410c"),
    ),
    Banner(
        "evaluar_para_avanzar_8.png",
        ["Evaluar para", "Avanzar 8"],
        r"$\dfrac{a}{b}+\dfrac{c}{d}=\dfrac{ad+bc}{bd}$",
        sky="#2a0f2e",
        stars="#ffd6e8",
        mountains=("#f78fb3", "#d6336c", "#8f1d4a"),
    ),
    Banner(
        "olimpiada.png",
        ["Olimpiada", "de Matemáticas"],
        r"$\sum_{k=1}^{n}k=\dfrac{n(n+1)}{2}$",
        sky="#16132b",
        stars="#ffe066",
        mountains=("#ffd23f", "#e0a800", "#9c6b00"),
    ),
    Banner(
        "estadistica_10.png",
        ["Estadística", "grado 10"],
        r"$\bar{x}=\dfrac{\sum x_i}{n}$",
        sky="#06262b",
        stars="#c7f9f1",
        mountains=("#5eead4", "#14b8a6", "#0f766e"),
    ),
    Banner(
        "estadistica_11.png",
        ["Estadística", "grado 11"],
        r"$P(A\mid B)=\dfrac{P(A\cap B)}{P(B)}$",
        sky="#2b1a06",
        stars="#fde9c7",
        mountains=("#fbbf24", "#d97706", "#92400e"),
    ),
]

# Accented capitals the font squashes: drawn as base letter + accent mark.
_ACCENTS = {"́": "acute", "̃": "tilde", "̈": "diaeresis"}


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _cells(n: float) -> int:
    return int(round(n / CELL)) * CELL


_TITLE_ZONE = (230, 120, 1310, 410)  # x0, y0, x1, y1: no stars behind the title


def _free(x: int, y: int, margin: int = 0) -> bool:
    x0, y0, x1, y1 = _TITLE_ZONE
    return not (x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin)


def draw_sky(img: Image.Image, b: Banner, rnd: random.Random) -> None:
    d = ImageDraw.Draw(img)
    star = _hex(b.stars)
    dim = tuple(int(s * 0.55 + k * 0.45) for s, k in zip(star, _hex(b.sky)))
    for _ in range(26):  # single-pixel stars
        x, y = rnd.randrange(0, W, CELL), rnd.randrange(0, 420, CELL)
        if not _free(x, y):
            continue
        d.rectangle([x, y, x + CELL - 1, y + CELL - 1], fill=star if rnd.random() < 0.6 else dim)
    for _ in range(5):  # four-point sparkles
        x, y = rnd.randrange(CELL, W - 2 * CELL, CELL), rnd.randrange(0, 380, CELL)
        if not _free(x, y, 2 * CELL):
            continue
        big = rnd.random() < 0.4
        s = CELL * (2 if big else 1)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            d.rectangle([x + dx * s, y + dy * s, x + dx * s + s - 1, y + dy * s + s - 1], fill=star)


def draw_mountains(img: Image.Image, b: Banner, rnd: random.Random) -> None:
    d = ImageDraw.Draw(img)
    import math

    layers = [(b.mountains[0], 500, 80), (b.mountains[1], 560, 55), (b.mountains[2], 615, 35)]
    for color, base, amp in layers:
        f1, f2 = rnd.uniform(0.004, 0.007), rnd.uniform(0.011, 0.018)
        p1, p2 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        for x in range(0, W, CELL):
            y = base - amp * (0.7 * math.sin(x * f1 + p1) + 0.3 * math.sin(x * f2 + p2))
            d.rectangle([x, _cells(y), x + CELL - 1, H], fill=_hex(color))
    star = _hex(b.stars)
    for _ in range(7):  # sparkles over the hills
        x, y = rnd.randrange(CELL, W - 2 * CELL, CELL), rnd.randrange(480, 640, CELL)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (0, 0)):
            d.rectangle(
                [x + dx * CELL, y + dy * CELL, x + dx * CELL + CELL - 1, y + dy * CELL + CELL - 1],
                fill=star if (dx, dy) != (0, 0) else _hex(b.mountains[1]),
            )


def _glyph_width(font: ImageFont.FreeTypeFont, ch: str) -> int:
    return int(font.getlength(ch))


def draw_line(img: Image.Image, font: ImageFont.FreeTypeFont, text: str, cy: int) -> None:
    """One title line, centred on cy, accented capitals as base letter + mark."""
    d = ImageDraw.Draw(img)
    d.fontmode = "1"  # no antialiasing: crisp pixels
    size = font.size
    sup_font = ImageFont.truetype(font.path, size // 2)
    # "^2" draws the 2 as a superscript: half size, raised.
    parts: list[tuple[str, bool]] = []
    i = 0
    while i < len(text):
        if text[i] == "^" and i + 1 < len(text):
            parts.append((text[i + 1], True))
            i += 2
        else:
            parts.append((text[i], False))
            i += 1
    total = sum(_glyph_width(sup_font if sup else font, ch) for ch, sup in parts)
    x = (W - total) // 2
    for ch, sup in parts:
        if sup:
            d.text((x, cy - size // 2 - size // 8), ch, font=sup_font, fill="white")
            x += _glyph_width(sup_font, ch)
            continue
        decomposed = unicodedata.normalize("NFD", ch)
        base, marks = decomposed[0], decomposed[1:]
        if ch.isupper() and marks:
            d.text((x, cy - size // 2), base, font=font, fill="white")
            px = size // 8  # one font pixel
            gx = x + px * 3
            top = cy - size // 2 - px * 2
            for m in marks:
                kind = _ACCENTS.get(m)
                if kind == "acute":
                    d.rectangle([gx + px, top, gx + px * 3 - 1, top + px - 1], fill="white")
                    d.rectangle([gx, top + px, gx + px * 2 - 1, top + 2 * px - 1], fill="white")
                elif kind == "tilde":
                    d.rectangle([gx - px, top + px, gx + px - 1, top + 2 * px - 1], fill="white")
                    d.rectangle([gx + px, top, gx + px * 3 - 1, top + px - 1], fill="white")
                elif kind == "diaeresis":
                    d.rectangle([gx - px, top, gx - 1, top + px - 1], fill="white")
                    d.rectangle([gx + px * 2, top, gx + px * 3 - 1, top + px - 1], fill="white")
        else:
            d.text((x, cy - size // 2), ch, font=font, fill="white")
        x += _glyph_width(font, ch)


def render_formula(tex: str, height_px: int = 104) -> Image.Image:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Upright sans letters, as in the hand-made banners.
    matplotlib.rcParams["mathtext.fontset"] = "custom"
    matplotlib.rcParams["mathtext.rm"] = "DejaVu Sans"
    matplotlib.rcParams["mathtext.it"] = "DejaVu Sans"
    matplotlib.rcParams["mathtext.bf"] = "DejaVu Sans:bold"
    fig = plt.figure(figsize=(0.01, 0.01), dpi=200)
    fig.text(0, 0, tex, fontsize=24, color="white")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGBA")
    max_h = 140 if "frac" in tex else height_px  # a fraction stands taller
    scale = max_h / im.height
    if im.width * scale > 900:
        scale = 900 / im.width
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)


def draw_formula(img: Image.Image, tex: str, cy: int) -> None:
    f = render_formula(tex)
    pad_x, pad_y = 44, 26
    bw, bh = f.width + 2 * pad_x, f.height + 2 * pad_y
    box = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    cy = max(cy, 418 + bh // 2)  # never over the title's second line
    x0, y0 = (W - bw) // 2, cy - bh // 2
    bd.rounded_rectangle(
        [x0, y0, x0 + bw, y0 + bh],
        radius=34,
        fill=(0, 0, 0, 150),
        outline=(255, 255, 255, 40),
        width=2,
    )
    box.alpha_composite(f, (x0 + pad_x, y0 + pad_y))
    img.alpha_composite(box)


def make(b: Banner, font_path: Path) -> Image.Image:
    rnd = random.Random(b.seed or b.file)
    img = Image.new("RGBA", (W, H), _hex(b.sky) + (255,))
    draw_sky(img, b, rnd)
    draw_mountains(img, b, rnd)
    title = ImageFont.truetype(str(font_path), 96)
    sub = ImageFont.truetype(str(font_path), 72)
    draw_line(img, title, b.lines[0], 215)
    draw_line(img, sub if len(b.lines[1]) > 9 else title, b.lines[1], 345)
    draw_formula(img, b.formula, 500)
    return img.convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--font", type=Path, required=True, help="Press Start 2P TTF")
    ap.add_argument("--only", nargs="*", help="banner files (without .png) to draw")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    for b in BANNERS:
        if args.only and b.file.removesuffix(".png") not in args.only:
            continue
        path = args.out / b.file
        make(b, args.font).save(path, optimize=True)
        print(f"{path.name}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
