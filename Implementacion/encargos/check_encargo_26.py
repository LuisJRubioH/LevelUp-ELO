"""Verificador del encargo 26: dibujos y código de los niveles de Álgebra México, Perú, Islas y China.

Se corre desde la raíz del repositorio. Revisa dos cosas por lote:

1. Los dibujos, en `Implementacion/image-prompts/2026-12-22-algebra-mexico-china/`: cada PNG con
   su `.txt` (prompt exacto, primera línea `Referencia: ...katia-primer-plano-enteros.png`), en
   formato 4:3 (aperturas de KatIA) o 1:1 (rompehielos y trampas), al menos 1024 px de lado
   corto y como máximo 8 MB.
2. El código: cada imagen está servida como WebP en `frontend/public/leccion/<carpeta>/` y la
   nombra su archivo de nodo en `src/domain/learning/nodes/`: la portada del centro, los tres
   rompehielos (`image_slot` en True), la apertura de KatIA de cada sala y su trampa.

Solo forma: lo que se ve lo revisa el planeador. Sin opciones revisa lo que haya; con
`--lote N` exige ese lote completo; con `--final`, los cuatro.
"""

import importlib
import struct
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-22-algebra-mexico-china"
PUBLIC = ROOT / "frontend" / "public" / "leccion"
LOTES = {1: {'folder': '11-alg-n4-mexico',
     'hub': 'x00_hub_mexico',
     'hubimg': 'x00-hub-plaza-katia',
     'ref': 'alg-mexico-00-portada-katia.png',
     'ice': ['x00-ice1-ruedas', 'x00-ice2-codice', 'x00-ice3-dos-cestos'],
     'lessons': [('d01_simplificar_factorizando', 'd01-glifos-katia', 'd01-trampa-margen'),
                 ('d02_mcm_polinomios', 'd02-calendarios-katia', 'd02-trampa-piedra'),
                 ('d03_suma_resta', 'd03-cacao-katia', 'd03-trampa-tablilla'),
                 ('d04_fracciones_complejas', 'd04-escalinata-katia', 'd04-trampa-tachado')]},
 2: {'folder': '12-alg-n5-peru',
     'hub': 'q00_hub_peru',
     'hubimg': 'q00-hub-quipus-katia',
     'ref': 'alg-peru-00-portada-katia.png',
     'ice': ['q00-ice1-cuerda-total', 'q00-ice2-colgante-deshilachada', 'q00-ice3-dos-cuerdas'],
     'lessons': [('q01_ecuacion_identidad', 'q01-cuerda-madre-katia', 'q01-trampa-cero'),
                 ('q02_ecuaciones_lineales', 'q02-maiz-katia', 'q02-trampa-cestos'),
                 ('q03_ambos_lados', 'q03-puente-katia', 'q03-trampa-rollos'),
                 ('q04_ecuaciones_fracciones', 'q04-terrazas-katia', 'q04-trampa-renglon')]},
 3: {'folder': '13-alg-n6-islas',
     'hub': 'w00_hub_islas',
     'hubimg': 'w00-hub-puerto-katia',
     'ref': 'alg-islas-00-portada-katia.png',
     'ice': ['w00-ice1-marca-casco', 'w00-ice2-balanza', 'w00-ice3-sacos'],
     'lessons': [('i01_desigualdades_intervalos', 'i01-mareas-katia', 'i01-trampa-punto'),
                 ('i02_inecuaciones_lineales', 'i02-astillero-katia', 'i02-trampa-tablero'),
                 ('i03_inecuaciones_dobles', 'i03-arrecifes-katia', 'i03-trampa-boya'),
                 ('i04_problemas_carga', 'i04-bodega-katia', 'i04-trampa-saco')]},
 4: {'folder': '14-alg-n7-china',
     'hub': 'z00_hub_china',
     'hubimg': 'z00-hub-pabellon-katia',
     'ref': 'alg-china-00-portada-katia.png',
     'ice': ['z00-ice1-varillas', 'z00-ice2-libro', 'z00-ice3-cuatro-puertas'],
     'lessons': [('v01_funcion', 'v01-reloj-agua-katia', 'v01-trampa-columnas'),
                 ('v02_pendiente', 'v02-muralla-katia', 'v02-trampa-estacas'),
                 ('v03_ecuacion_recta', 'v03-catastro-katia', 'v03-trampa-sello'),
                 ('v04_sistemas', 'v04-mesa-varillas-katia', 'v04-trampa-fila')]}}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 8 * 1024 * 1024
MIN_SIDE = 1024
IDENTITY = "katia-primer-plano-enteros.png"
NEEDED = ("pixel art", "cyborg cat", "never mirror the face", "situation, never the solution")
NEEDED_NO_KATIA = ("pixel art", "situation, never the solution")


def png_size(path):
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def names(lote):
    spec = LOTES[lote]
    out = [(n, "1:1", False) for n in spec["ice"]]
    for _node, katia, trap in spec["lessons"]:
        out += [(katia, "4:3", True), (trap, "1:1", False)]
    return out


def check_drawing(name, ratio, with_katia, errors):
    png, txt = OUT / f"{name}.png", OUT / f"{name}.txt"
    if not png.exists():
        if txt.exists():
            errors.append(f"{txt.name}: hay prompt pero falta {png.name}")
        return False
    size = png_size(png)
    if size is None:
        errors.append(f"{png.name}: no es un PNG")
    else:
        w, h = size
        want = 4 / 3 if ratio == "4:3" else 1.0
        if abs(w / h - want) > 0.02:
            errors.append(f"{png.name}: mide {w} × {h}; debe ser {ratio}")
        if min(w, h) < MIN_SIDE:
            errors.append(f"{png.name}: el lado corto mide {min(w, h)} px; mínimo {MIN_SIDE}")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 8 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    lines = txt.read_text("utf-8").strip().splitlines()
    first = lines[0].strip() if lines else ""
    if not first.startswith("Referencia: ") or IDENTITY not in first:
        errors.append(f"{txt.name}: la primera línea debe ser «Referencia: <rutas>» con {IDENTITY}")
    body = " ".join(lines[1:]).lower()
    for needed in NEEDED if with_katia else NEEDED_NO_KATIA:
        if needed not in body:
            errors.append(f"{txt.name}: el prompt no trae «{needed}»: ¿se pegaron los bloques?")
    return True


def node_content(module):
    sys.path.insert(0, str(ROOT))
    return importlib.import_module(f"src.domain.learning.nodes.{module}").CONTENT


def check_code(lote, errors):
    spec = LOTES[lote]
    base = f"/leccion/{spec['folder']}/"

    def served(name, where):
        url = base + name + ".webp"
        if not (PUBLIC / spec["folder"] / f"{name}.webp").exists():
            errors.append(f"falta {url} (convierte con scripts/optimize_images.py --apply)")
        return url

    hub = node_content(spec["hub"])
    url = served(spec["hubimg"], spec["hub"])
    if hub.get("image") != url:
        errors.append(f"{spec['hub']}: «image» debe ser {url}")
    items = hub.get("icebreaker", {}).get("items", [])
    for i, name in enumerate(spec["ice"]):
        url = served(name, spec["hub"])
        item = items[i] if i < len(items) else {}
        if item.get("image_slot") is not True or item.get("image") != url:
            errors.append(f"{spec['hub']}: el rompehielos {i + 1} debe tener image_slot True e image {url}")
    for node, katia, trap in spec["lessons"]:
        content = node_content(node)
        url = served(katia, node)
        if content.get("katia", {}).get("image") != url:
            errors.append(f"{node}: katia.image debe ser {url}")
        url = served(trap, node)
        traps = [w for w in content.get("worked_examples", []) if w.get("trap")]
        if not traps or traps[0].get("image_slot") is not True or traps[0].get("image") != url:
            errors.append(f"{node}: la trampa debe tener image_slot True e image {url}")


def main(argv):
    if not (ROOT / "Implementacion" / "encargos").is_dir():
        print("Córrelo desde la raíz del repositorio LevelUp-ELO.")
        return 1
    errors, required = [], []
    if "--final" in argv:
        required = sorted(LOTES)
    elif "--lote" in argv:
        i = argv.index("--lote")
        try:
            required = [int(argv[i + 1])]
            LOTES[required[0]]
        except (IndexError, ValueError, KeyError):
            print("Uso: --lote 1|2|3|4  o  --final")
            return 1
    known = {f"{n}.{ext}" for lote in LOTES for n, _, _ in names(lote) for ext in ("png", "txt")}
    done = 0
    if OUT.is_dir():
        for extra in sorted(p.name for p in OUT.iterdir() if p.name not in known):
            errors.append(f"{extra}: archivo que el encargo no pide")
        for lote in LOTES:
            for name, ratio, with_katia in names(lote):
                if check_drawing(name, ratio, with_katia, errors):
                    done += 1
                elif lote in required:
                    errors.append(f"falta {name}.png (lote {lote})")
    elif required:
        errors.append(f"falta la carpeta {OUT.relative_to(ROOT)}")
    for lote in required:
        check_code(lote, errors)
    if errors:
        print("\n".join(errors))
        return 1
    total = sum(len(names(lote)) for lote in LOTES)
    wired = f"; código de los lotes {', '.join(map(str, required))} en su sitio" if required else ""
    print(f"OK: {done} de {total} dibujos del encargo 26{wired}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
