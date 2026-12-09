"""Comprobaciones comunes de los verificadores de encargos (03 en adelante).

Una pregunta de opción múltiple en la plantilla de `docs/preguntas-ineditas.md`: enunciado,
opciones, respuesta idéntica a una opción, dificultad entera, imagen opcional y el LaTeX sano
(AGENTS.md R5). Solo forma: el criterio lo revisa el planeador.
"""

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_ESCAPED = re.compile(r"\\\$")


def load_items(path: Path, errors: list[str]) -> list[dict]:
    """Los ítems de un archivo `{"items": [...]}`; anota en `errors` si no se puede leer."""
    try:
        data = json.loads(path.read_text("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"{path.name}: no es JSON UTF-8 válido ({exc.__class__.__name__})")
        return []
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list) or not items:
        errors.append(
            f'{path.name}: se espera un objeto {{"items": [...]}} con al menos una pregunta'
        )
        return []
    return items


def text_ok(value, where: str, field: str, errors: list[str]) -> bool:
    """Un texto no vacío, sin caracteres de control y con los `$` en pares (R5)."""
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where}: {field} debe ser un texto no vacío")
        return False
    if _CONTROL.search(value):
        errors.append(
            f"{where}: {field} tiene un carácter de control: ¿una barra invertida sola (\\f, \\b, \\t)? "
            "Van dobles: \\\\frac"
        )
        return False
    if _ESCAPED.sub("", value).count("$") % 2:
        errors.append(f"{where}: {field} tiene un $ sin cerrar")
        return False
    return True


def check_choice(item: dict, where: str, errors: list[str], *, low=400, high=2000, image_dir=None):
    """Enunciado, cuatro opciones distintas, respuesta, dificultad e imagen."""
    text_ok(item.get("content"), where, "content", errors)
    options = item.get("options")
    if not isinstance(options, list) or len(options) != 4:
        errors.append(f"{where}: options debe tener exactamente 4 opciones")
        return
    for k, option in enumerate(options, 1):
        text_ok(option, where, f"la opción {k}", errors)
    if len({normal(o) for o in options if isinstance(o, str)}) != 4:
        errors.append(f"{where}: hay opciones repetidas")
    if item.get("correct_option") not in options:
        errors.append(f"{where}: correct_option no es idéntica a ninguna opción")
    difficulty = item.get("difficulty")
    if not (isinstance(difficulty, int) and not isinstance(difficulty, bool)):
        errors.append(f'{where}: difficulty debe ser un entero (900, no 900.0 ni "900")')
    elif not low <= difficulty <= high:
        errors.append(f"{where}: difficulty {difficulty} fuera de {low}–{high}")
    image = item.get("image")
    if image is not None:
        if not isinstance(image, str) or not re.fullmatch(r"[\w.-]+\.(png|jpg|jpeg)", image):
            errors.append(f"{where}: image debe ser un nombre de archivo .png o .jpg")
        elif image_dir is not None and not (image_dir / image).exists():
            errors.append(f"{where}: no está la imagen {image} en {image_dir.relative_to(ROOT)}")
    if "duda" in item and not (isinstance(item["duda"], str) and item["duda"].strip()):
        errors.append(f"{where}: duda, si va, es una frase")


def normal(text: str) -> str:
    """El texto sin tildes, mayúsculas, espacios ni `$`: para hallar repetidos."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[\s$]+", "", plain.lower())


def report(errors: list[str], summary: str) -> int:
    for error in errors:
        print(error)
    if errors:
        print(f"{len(errors)} errores")
        return 1
    print(summary)
    return 0
