"""Render the planner's Saber 11 figure specifications, deterministically, with Agg."""

from __future__ import annotations

import argparse
import json
import math
import tempfile
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "items/source/saber11/img"
DPI = 100
FILL = {
    "none": "none",
    "gris": "#a6a6a6",
    "claro": "#d9d9d9",
    "blanco": "#ffffff",
    "negro": "#000000",
}
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 19,
        "axes.unicode_minus": True,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "text.color": "black",
        "axes.labelcolor": "black",
        "mathtext.fontset": "dejavusans",
    }
)


def _table(ax, header, rows, bold_first=False, font=20):
    ax.set_axis_off()
    header = [textwrap.fill(str(value), width=17, break_long_words=False) for value in header]
    entries = [header] + rows
    lengths = [
        max(len(part) for row in entries for part in str(row[i]).splitlines() or [""]) + 5
        for i in range(len(header))
    ]
    widths = [max(6, n) / sum(max(6, n) for n in lengths) for n in lengths]
    tab = ax.table(
        cellText=rows, colLabels=header, colWidths=widths, cellLoc="center", bbox=[0, 0, 1, 1]
    )
    tab.auto_set_font_size(False)
    tab.set_fontsize(font)
    if any("\n" in value for value in header):
        for col in range(len(header)):
            tab[(0, col)].set_height(1.6 * tab[(0, col)].get_height())
    for (row, col), cell in tab.get_celld().items():
        cell.set_edgecolor("black")
        cell.set_linewidth(1)
        cell.set_facecolor("white")
        cell.get_text().set_fontweight(
            "bold" if row == 0 or (col == 0 and bold_first) else "normal"
        )
        cell.PAD = 0.03


def _table_figure(s):
    h = max(3, 0.60 * (len(s["rows"]) + 1) + 1.15)
    fig = plt.figure(figsize=(12, h), dpi=DPI)
    ax = fig.add_axes([0.045, 0.55 / h, 0.91, (h - 0.85) / h])
    _table(ax, s["header"], s["rows"], s.get("bold_first_column", False))
    if s.get("title"):
        fig.text(0.955, 0.16 / h, s["title"], ha="right", va="bottom", weight="bold")
    return fig


def _table_panels(s):
    cols = s["columns"]
    panels = s["panels"]
    rows = math.ceil(len(panels) / cols)
    height = rows * max(2.9, 0.46 * (max(len(p["rows"]) for p in panels) + 1) + 0.7)
    fig = plt.figure(figsize=(12, height), dpi=DPI)
    gs = fig.add_gridspec(
        rows, cols, left=0.035, right=0.965, bottom=0.04, top=0.92, wspace=0.12, hspace=0.35
    )
    for i, p in enumerate(panels):
        ax = fig.add_subplot(gs[i // cols, i % cols])
        ax.set_title(p["label"], fontweight="bold", fontsize=20, pad=12)
        _table(ax, s["header"], p["rows"], font=18)
    return fig


def _bars(fig, grid, spec):
    for index, panel in enumerate(spec["panels"]):
        ax = fig.add_subplot(grid[index // 2, index % 2])
        ax.bar(range(len(spec["categories"])), panel["values"], color="#4d4d4d", width=0.62)
        ax.set_title(panel["label"], fontweight="bold", fontsize=20, pad=10)
        ax.set_xticks(range(len(spec["categories"])), spec["categories"])
        ax.set_ylim(0, spec["y_max"])
        step = spec.get("y_step", 1)
        ax.set_yticks(range(0, spec["y_max"] + 1, step))
        ax.set_xlabel(spec["x_label"], fontsize=15)
        ax.set_ylabel(spec["y_label"], fontsize=15)
        ax.tick_params(labelsize=15)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#d9d9d9", linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)
        if spec.get("show_values"):
            for i, v in enumerate(panel["values"]):
                if v:
                    ax.annotate(
                        str(v),
                        (i, v),
                        xytext=(0, -4 if v == spec["y_max"] else 4),
                        textcoords="offset points",
                        ha="center",
                        va="top" if v == spec["y_max"] else "bottom",
                        fontsize=14,
                        color="white" if v == spec["y_max"] else "black",
                    )


def _venn(ax, s):
    ax.set_aspect("equal")
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-3.3, 2.85)
    ax.axis("off")
    ax.add_patch(patches.Rectangle((-3.35, -3.15), 6.7, 5.85, fill=False, lw=1.6))
    for center in [(-0.85, 0.5), (0.85, 0.5), (0, -0.9)]:
        ax.add_patch(patches.Circle(center, 1.6, fill=False, lw=1.6))
    for label, xy in zip(s["sets"], [(-2.05, 2.30), (2.05, 2.30), (0, -2.85)]):
        ax.text(*xy, label, ha="center", va="center", fontsize=19, fontweight="bold")
    locations = {
        "a": (-1.65, 0.75),
        "b": (1.65, 0.75),
        "c": (0, -1.9),
        "ab": (0, 1.25),
        "ac": (-0.9, -0.65),
        "bc": (0.9, -0.65),
        "abc": (0, -0.15),
    }
    for key, val in s["regions"].items():
        ax.text(*locations[key], str(val), ha="center", va="center", fontsize=22)


def _venn_bars(s):
    r = math.ceil(len(s["panels"]) / 2)
    fig = plt.figure(figsize=(12, 6.2 + 4.7 * r), dpi=DPI)
    gs = fig.add_gridspec(
        r + 1,
        2,
        height_ratios=[6] + [4.7] * r,
        left=0.1,
        right=0.96,
        bottom=0.045,
        top=0.98,
        wspace=0.36,
        hspace=0.48,
    )
    _venn(fig.add_subplot(gs[0, :]), s["venn"])
    _bars(fig, gs[1:, :].subgridspec(r, 2, wspace=0.36, hspace=0.52), s)
    return fig


def _boxplot(s):
    fig = plt.figure(figsize=(12, 7), dpi=DPI)
    ax = fig.add_axes([0.20, 0.09, 0.64, 0.85])
    ax.set_xlim(0, 4)
    ax.set_ylim(0, s["y_max"])
    ax.set_xticks([])
    ax.set_yticks(range(s["y_max"] + 1))
    ax.grid(axis="y", color="#dfdfdf", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    x = 1.45
    lo, q1, q2, q3, hi = (s[k] for k in ("low", "q1", "q2", "q3", "high"))
    ax.add_patch(patches.Rectangle((x - 0.48, q1), 0.96, q3 - q1, fc="white", ec="black", lw=1.6))
    ax.vlines([x, x], [lo, q3], [q1, hi], color="black", lw=1.6)
    ax.hlines([lo, hi], x - 0.30, x + 0.30, color="black", lw=1.6)
    ax.hlines(q2, x - 0.48, x + 0.48, color="black", lw=1.6)
    for k, val in zip(("low", "q1", "q2", "q3", "high"), (lo, q1, q2, q3, hi)):
        ax.text(
            x + 0.67, val, s["labels"][k], va="center", ha="left", fontstyle="italic", fontsize=20
        )
    return fig


def _primitive(ax, p, z):
    kind = p["type"]
    style = "--" if p.get("dashed") else "-"
    common = {"edgecolor": "black", "linewidth": 1.6, "linestyle": style, "zorder": z}
    fill = FILL[p.get("fill", "none")]
    if kind == "polygon":
        if p.get("edge", True) is False:
            common["edgecolor"] = "none"
        ax.add_patch(patches.Polygon(p["points"], closed=True, facecolor=fill, **common))
    elif kind == "circle":
        ax.add_patch(patches.Circle(p["center"], p["r"], facecolor=fill, **common))
    elif kind == "sector":
        ax.add_patch(
            patches.Wedge(p["center"], p["r"], p["from"], p["to"], facecolor=fill, **common)
        )
    elif kind in ("arc", "ellipse"):
        common["linewidth"] = 1.1 if kind == "arc" else 1.6
        w, h = (2 * p["r"], 2 * p["r"]) if kind == "arc" else (p["width"], p["height"])
        ax.add_patch(
            patches.Arc(
                p["center"], w, h, theta1=p.get("from", 0), theta2=p.get("to", 360), **common
            )
        )
    elif kind in ("segment", "polyline"):
        pts = [p["from"], p["to"]] if kind == "segment" else p["points"]
        ax.plot(*zip(*pts), color="black", lw=1.6, linestyle=style, zorder=z)
    elif kind == "point":
        ax.plot(
            *p["at"],
            marker="o",
            markersize=6.6,
            markeredgecolor="black",
            markeredgewidth=1.2,
            markerfacecolor="white" if p.get("open") else "black",
            zorder=1000,
        )
    elif kind == "text":
        box = dict(facecolor="white", edgecolor="black", pad=3) if p.get("box") else None
        ax.text(
            *p["at"],
            p["text"],
            ha=p.get("ha", "center"),
            va=p.get("va", "center"),
            fontsize=p.get("size", 17),
            weight="bold" if p.get("bold") else "normal",
            style="italic" if p.get("italic") else "normal",
            bbox=box,
            zorder=z,
            clip_on=False,
        )
    elif kind == "dimension":
        a, b = p["from"], p["to"]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length == 0:
            raise ValueError("cota de longitud cero")
        off = p["offset"]
        ox, oy = (-dy / length * off, dx / length * off) if isinstance(off, (int, float)) else off
        x0, y0 = a[0] + ox, a[1] + oy
        x1, y1 = b[0] + ox, b[1] + oy
        ax.plot([x0, x1], [y0, y1], color="black", lw=1.1, zorder=z)
        xlim, ylim = ax.get_xlim(), ax.get_ylim()
        tick = 0.009 * min(xlim[1] - xlim[0], ylim[1] - ylim[0])
        tx, ty = -dy / length * tick, dx / length * tick
        for x, y in ((x0, y0), (x1, y1)):
            ax.plot([x - tx, x + tx], [y - ty, y + ty], color="black", lw=1.1, zorder=z)
        ax.text(
            (x0 + x1) / 2,
            (y0 + y1) / 2,
            p["text"],
            ha="center",
            va="center",
            fontsize=17,
            bbox=dict(facecolor="white", edgecolor="none", pad=2),
            zorder=z + 0.1,
        )
    else:
        raise ValueError(f"primitiva desconocida: {kind}")


def _multiples(lim, step):
    return [i * step for i in range(math.ceil(lim[0] / step), math.floor(lim[1] / step) + 1)]


def _axes(ax, s):
    cfg = s.get("axes")
    if not cfg:
        return
    x, y = s["xlim"], s["ylim"]
    step = cfg["step"]
    xs, ys = _multiples(x, step), _multiples(y, step)
    if cfg.get("grid"):
        for v in xs:
            ax.axvline(v, color="#dedede", lw=0.65, zorder=-10)
        for v in ys:
            ax.axhline(v, color="#dedede", lw=0.65, zorder=-10)

    def fmt(v):
        return f"{v:g}".replace("-", "−")

    arrows = dict(arrowstyle="-|>", lw=1.35, color="black", mutation_scale=11)
    dx, dy = x[1] - x[0], y[1] - y[0]
    for a, b in (((x[0], 0), (x[1], 0)), ((0, y[0]), (0, y[1]))):
        ax.annotate("", b, a, arrowprops=arrows, zorder=2000, annotation_clip=False)
    # Axis tick text is custom if specified; otherwise at step multiples.
    every = cfg.get("label_every", 1)
    xt = cfg.get("x_ticks", [(v, fmt(v)) for v in xs if v and round(v / step) % every == 0])
    yt = cfg.get("y_ticks", [(v, fmt(v)) for v in ys if v and round(v / step) % every == 0])
    if cfg.get("numbers", True):
        for v, label in xt:
            if x[0] < v < x[1]:
                ax.plot([v, v], [-0.009 * dy, 0.009 * dy], color="black", lw=1, zorder=2001)
                ax.annotate(
                    label,
                    (v, 0),
                    xytext=(0, -5),
                    textcoords="offset points",
                    ha="center",
                    va="top",
                    fontsize=16,
                    zorder=2002,
                )
        for v, label in yt:
            if y[0] < v < y[1]:
                ax.plot([-0.009 * dx, 0.009 * dx], [v, v], color="black", lw=1, zorder=2001)
                ax.annotate(
                    label,
                    (0, v),
                    xytext=(-5, 0),
                    textcoords="offset points",
                    ha="right",
                    va="center",
                    fontsize=16,
                    zorder=2002,
                )
    ax.annotate(
        cfg["x_label"],
        (x[1], 0),
        xytext=(-2, 8),
        textcoords="offset points",
        ha="right",
        va="bottom",
        fontsize=17,
        zorder=2002,
    )
    ax.annotate(
        cfg["y_label"],
        (0, y[1]),
        xytext=(8, -2),
        textcoords="offset points",
        ha="left",
        va="top",
        fontsize=17,
        zorder=2002,
    )


def _draw_plane(ax, s):
    ax.set_xlim(s["xlim"])
    ax.set_ylim(s["ylim"])
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    _axes(ax, s)
    for i, p in enumerate(s["primitives"]):
        if s.get("file") == "p1_giros_09.png" and p.get("text") == "$10$ cm":
            # Keep the anchor; align the label away from the radius.
            p = {**p, "ha": "right"}
        if s.get("file") == "p1_reales_08.png" and p.get("text") in ("ℚ", "ℤ"):
            # Place the glyph inside its ellipse without changing the specified anchor.
            ax.annotate(
                p["text"],
                p["at"],
                xytext=(4, -4),
                textcoords="offset points",
                ha="left",
                va="top",
                fontsize=p["size"],
                zorder=i + 1,
            )
            continue
        _primitive(ax, p, i + 1)


def _ratio(s):
    return (s["ylim"][1] - s["ylim"][0]) / (s["xlim"][1] - s["xlim"][0])


def _plano(s):
    # Use the same physical scale on x/y, with modest margins for axis labels.
    extra = 0.52 if s.get("caption") else 0
    plot_height = 11.2 * _ratio(s)
    h = plot_height + 0.65 + extra
    fig = plt.figure(figsize=(12, h), dpi=DPI)
    ax = fig.add_axes([0.4 / 12, (0.32 + extra) / h, 11.2 / 12, plot_height / h])
    _draw_plane(ax, s)
    if s.get("caption"):
        fig.text(0.5, 0.17 / h, s["caption"], ha="center", va="bottom", weight="bold")
    return fig


def _plano_panels(s):
    cols = s["columns"]
    panels = s["panels"]
    rows = math.ceil(len(panels) / cols)
    dx = max(p["xlim"][1] - p["xlim"][0] for p in panels)
    dy = max(p["ylim"][1] - p["ylim"][0] for p in panels)
    cellw = (12 - 0.8 - (cols - 1) * 0.45) / cols
    scale = cellw / dx
    plot_h = dy * scale
    cellh = plot_h + 0.70
    height = rows * cellh + 0.40
    fig = plt.figure(figsize=(12, height), dpi=DPI)
    for i, p in enumerate(panels):
        col, row = i % cols, i // cols
        w = scale * (p["xlim"][1] - p["xlim"][0])
        h = scale * (p["ylim"][1] - p["ylim"][0])
        x = 0.40 + col * (cellw + 0.45) + (cellw - w) / 2
        y = height - 0.2 - (row + 1) * cellh + (plot_h - h) / 2
        ax = fig.add_axes([x / 12, y / height, w / 12, h / height])
        _draw_plane(ax, p)
        fig.text(
            (x + w / 2) / 12,
            (y + h + 0.22) / height,
            p["label"],
            ha="center",
            va="bottom",
            weight="bold",
            fontsize=20,
        )
    return fig


def draw(spec: dict, out: Path) -> None:
    """Write one PNG exactly from the provided declarative specification."""
    kind = spec["kind"]
    if kind == "table":
        fig = _table_figure(spec)
    elif kind == "table_panels":
        fig = _table_panels(spec)
    elif kind == "boxplot":
        fig = _boxplot(spec)
    elif kind == "venn3":
        fig = plt.figure(figsize=(12, 8), dpi=DPI)
        _venn(fig.add_axes([0.05, 0.04, 0.9, 0.92]), spec)
    elif kind == "bar_panels":
        rows = math.ceil(len(spec["panels"]) / 2)
        fig = plt.figure(figsize=(12, 4.9 * rows), dpi=DPI)
        _bars(
            fig,
            fig.add_gridspec(
                rows,
                2,
                left=0.1,
                right=0.96,
                top=0.89,
                bottom=0.16 if rows == 1 else 0.10,
                wspace=0.37,
                hspace=0.52,
            ),
            spec,
        )
    elif kind == "venn3_and_bar_panels":
        fig = _venn_bars(spec)
    elif kind == "plano":
        fig = _plano(spec)
    elif kind == "plano_panels":
        fig = _plano_panels(spec)
    else:
        raise ValueError(f"tipo desconocido: {kind}")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=DPI, metadata={"Software": None})
    finally:
        plt.close(fig)


def run(lote: Path, image_dir: Path = IMG, check: bool = False) -> int:
    spec = json.loads(lote.read_text(encoding="utf-8"))
    if "carpeta_img" in spec:
        folder = Path(spec["carpeta_img"])
        if folder.is_absolute() or folder.anchor:
            raise ValueError("carpeta_img debe ser relativa a la raíz del repositorio")
        image_dir = (ROOT / folder).resolve()
        if not image_dir.is_relative_to(ROOT.resolve()):
            raise ValueError("carpeta_img sale del repositorio")
    with tempfile.TemporaryDirectory() as tmp:
        for f in spec["figures"]:
            name = f["file"]
            if Path(name).name != name or not name.endswith(".png"):
                raise ValueError(f"nombre de PNG inválido: {name}")
            out = image_dir / name
            if check:
                rendered = Path(tmp) / name
                draw(f, rendered)
                if not out.exists() or out.read_bytes() != rendered.read_bytes():
                    print(f"ERROR: {out.name} no coincide con el dibujo")
                    return 1
            else:
                draw(f, out)
    print(f"OK: {len(spec['figures'])} figuras {'comprobadas' if check else 'dibujadas'}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lote", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        return run(args.lote, check=args.check)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
