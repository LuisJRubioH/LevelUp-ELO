"""Ayudas de los planeadores del encargo 31: primitivas del tipo `plano` de
`scripts/figuras_saber11.py` (Parte A2 a A6 del encargo 27) y la escritura de cada lote."""

import json
from math import cos, sin, radians, hypot
from pathlib import Path

R = lambda v: round(v, 3)
P = lambda x, y: [R(x), R(y)]


def seg(a, b, **k):
    return {"type": "segment", "from": P(*a), "to": P(*b), **k}


def pt(a, **k):
    return {"type": "point", "at": P(*a), **k}


def txt(a, s, **k):
    return {"type": "text", "at": P(*a), "text": s, **k}


def dim(a, b, off, s):
    return {"type": "dimension", "from": P(*a), "to": P(*b), "offset": P(*off), "text": s}


def poly(pts, fill="none", **k):
    return {"type": "polygon", "points": [P(*p) for p in pts], "fill": fill, **k}


def line(pts, **k):
    return {"type": "polyline", "points": [P(*p) for p in pts], **k}


def circ(c, r, fill="none", **k):
    return {"type": "circle", "center": P(*c), "r": R(r), "fill": fill, **k}


def arc(c, r, a, b):
    return {"type": "arc", "center": P(*c), "r": R(r), "from": R(a), "to": R(b)}


def sector(c, r, a, b, fill="claro"):
    return {"type": "sector", "center": P(*c), "r": R(r), "from": R(a), "to": R(b), "fill": fill}


def ellipse(c, w, h, **k):
    return {"type": "ellipse", "center": P(*c), "width": R(w), "height": R(h), **k}


def polar(c, r, a):
    return (c[0] + r * cos(radians(a)), c[1] + r * sin(radians(a)))


def angle(c, r, a, b, label, lr=None):
    """Arco de un ángulo entre las direcciones a y b (grados) y su rótulo en la bisectriz."""
    lr = lr or r * 1.6
    return [arc(c, r, a, b), txt(polar(c, lr, (a + b) / 2), label, size=15)]


def recto(c, u, v, s):
    """Marca de ángulo recto en c, con lados en las direcciones unitarias u y v."""
    p1 = (c[0] + u[0] * s, c[1] + u[1] * s)
    p3 = (c[0] + v[0] * s, c[1] + v[1] * s)
    p2 = (p1[0] + v[0] * s, p1[1] + v[1] * s)
    return line([p1, p2, p3])


def punta(tip, d, s, w=0.45):
    """Punta de flecha rellena en `tip`, apuntando en la dirección unitaria d."""
    n = (-d[1], d[0])
    b = (tip[0] - d[0] * s, tip[1] - d[1] * s)
    return poly([tip, (b[0] + n[0] * s * w, b[1] + n[1] * s * w),
                 (b[0] - n[0] * s * w, b[1] - n[1] * s * w)], "negro")


def flecha(a, b, s, **k):
    d = (b[0] - a[0], b[1] - a[1])
    n = hypot(*d)
    return [seg(a, b, **k), punta(b, (d[0] / n, d[1] / n), s)]


def arco_grueso(c, r, a, b, n=60):
    """Un arco dibujado como polyline, del grosor de un segmento (para resaltar un recorrido)."""
    return line([polar(c, r, a + (b - a) * i / n) for i in range(n + 1)])


def escribir(path, n, figuras, asignacion):
    """Escribe loteN.json al lado del planeador. Cada fila de `asignacion` dice qué pregunta recibe
    qué figura y dónde vive esa pregunta (base o nuevos)."""
    nombres = [f["file"] for f in figuras]
    assert len(nombres) == len(set(nombres))
    assert sorted(nombres) == sorted(a["image"] for a in asignacion)
    out = {
        "lote": n,
        "carpeta_img": "items/source/mapa_10_11/nuevos/img",
        "figures": figuras,
        "asignacion": asignacion,
    }
    target = Path(path).with_name(f"lote{n}.json")
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{target.name}: {len(figuras)} figuras, {len(asignacion)} preguntas")


ROOT = Path(__file__).resolve().parents[3]
BASE = "items/source/mapa_10_11/trigonometria_base.json"


def pregunta(ident):
    """La pregunta tal como está hoy en el banco de su curso (para comprobar los datos)."""
    bank = "trigonometria" if not ident.startswith("PC11-") else "precalculo_calculo"
    items = json.loads((ROOT / f"items/bank/{bank}.json").read_text(encoding="utf-8"))
    return next(i for i in items if i["id"] == ident)


def fila(ident, fuente, image):
    """Una fila de la asignación: base → `image_url` en trigonometria_base.json; nuevos → `image`."""
    q = pregunta(ident)
    row = {"id": ident, "fuente": fuente, "image": image, "inicio": q["content"][:60]}
    if fuente == BASE:
        assert not ident.startswith(("TG10-", "PC11-"))
        row["image_url"] = "items/assets/trigonometria/" + image.rsplit(".", 1)[0] + ".webp"
    else:
        assert fuente.startswith("items/source/mapa_10_11/nuevos/") and "image_url" not in q
    return row
