"""The course map backgrounds: every place has both strips, and the CSS names exactly those.

`scripts/build_map_backgrounds.py` writes the WebP strips in `frontend/public/mapa/` and the CSS
that names them. A strip added or removed by hand would leave a band with no picture, or a
picture nobody shows; the mapping in `mapBackgrounds.ts` must name places that exist.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import build_map_backgrounds as builder  # noqa: E402

_STRIP = re.compile(r"^m-(?P<place>[a-z0-9-]+)-(?P<theme>oscuro|claro)\.webp$")


def _places():
    found = {}
    for path in builder.OUT_DIR.glob("*.webp"):
        match = _STRIP.match(path.name)
        assert match, f"unexpected file in mapa/: {path.name}"
        found.setdefault(match["place"], set()).add(match["theme"])
    return found


def test_every_place_has_a_dark_and_a_light_strip():
    places = _places()
    assert "g" in places
    assert {p: t for p, t in places.items() if t != {"oscuro", "claro"}} == {}


def test_the_css_is_the_builders_output_for_the_committed_strips():
    expected = builder.css(sorted(_places()))
    assert builder.CSS_FILE.read_text(encoding="utf-8") == expected


def test_the_map_names_only_places_that_have_strips():
    source = (ROOT / "frontend" / "src" / "pages" / "Student" / "mapBackgrounds.ts").read_text(
        encoding="utf-8"
    )
    named = set(re.findall(r'"((?:prealg|alg)-n\d)"', source))
    prefixes = set(re.findall(r':\s*"(t10|c11|e10|e11)"', source))
    named |= {f"{p}-n{n}" for p in prefixes for n in range(1, 5)}
    courses = set(
        re.findall(r'"(arit|geo|sem|s11|epa8|prob|alin|cdif|cint|cvv|edo|dian|sena)"', source)
    )
    named |= courses
    assert len(courses) == 13  # encargo 24: one background per course without its own
    assert len(named) == 7 + 16 + 13
    assert named - set(_places()) == set()
