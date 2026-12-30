"""Spec 010 FR-057: no screen that existed before the feature links to `/universidad`."""

import pathlib
import re

_SRC = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "src"
_OWN = ("pages/Universidad/", "api/universidad.ts", "i18n/universidad.", "App.tsx")
_LINK = re.compile(r"""["'`]/universidad(?![\w-])""")


def test_no_existing_screen_links_to_the_university_area():
    files = [p for p in _SRC.rglob("*.ts*") if p.is_file()]
    assert files, "no frontend source found"
    offenders = [
        p.relative_to(_SRC).as_posix()
        for p in files
        if not p.relative_to(_SRC).as_posix().startswith(_OWN)
        and _LINK.search(p.read_text(encoding="utf-8"))
    ]
    assert offenders == []
