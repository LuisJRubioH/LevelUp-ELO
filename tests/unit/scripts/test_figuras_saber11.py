"""Deterministic rendering, supported specification families, and stale-output detection."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from scripts.figuras_saber11 import draw, run


class TestFigurasSaber11(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def _check(self, spec):
        a, b = self.root / "a.png", self.root / "b.png"
        draw(spec, a)
        draw(spec, b)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        with Image.open(a) as img:
            self.assertEqual(img.format, "PNG")
            self.assertTrue(1000 <= img.width <= 1600)

    def test_table(self):
        self._check(
            dict(
                kind="table",
                header=["A", "B"],
                rows=[["", "1"]],
                bold_first_column=True,
                title="Tabla",
            )
        )

    def test_table_panels(self):
        self._check(
            dict(
                kind="table_panels",
                header=["A", "B"],
                columns=2,
                panels=[
                    dict(label="Tabla 1", rows=[["a", "1"]]),
                    dict(label="Tabla 2", rows=[["b", "2"]]),
                ],
            )
        )

    def _bars(self):
        return dict(
            x_label="X",
            y_label="Y",
            y_max=5,
            y_step=1,
            show_values=True,
            categories=["1", "2"],
            panels=[dict(label="Gráfica 1", values=[0, 4])],
        )

    def test_bars(self):
        self._check(dict(kind="bar_panels", **self._bars()))

    def test_box(self):
        self._check(
            dict(
                kind="boxplot",
                y_max=5,
                low=1,
                q1=2,
                q2=3,
                q3=4,
                high=5,
                labels=dict(low="Li", q1="Q1", q2="Q2", q3="Q3", high="Ls"),
            )
        )

    def _venn(self):
        return dict(sets=["A", "B", "C"], regions=dict(a=1, b=2, c=3, ab=4, ac=5, bc=6, abc=7))

    def test_venn(self):
        self._check(dict(kind="venn3", **self._venn()))

    def test_venn_bars(self):
        self._check(dict(kind="venn3_and_bar_panels", venn=self._venn(), **self._bars()))

    def _plane(self, axes=False):
        spec = dict(
            xlim=[-3.5, 3.5],
            ylim=[-2, 3],
            primitives=[
                dict(type="polygon", points=[[0, 0], [1, 1], [2, 0]], fill="gris", edge=False),
                dict(type="polyline", points=[[-2, 1], [0, 0], [2, 2]]),
                dict(type="circle", center=[0, 0], r=0.5, fill="negro"),
                dict(type="point", at=[2, 2], open=True),
            ],
        )
        if axes:
            spec["axes"] = dict(
                step=1, grid=True, label_every=2, x_label="$x$", y_label="$y$", x_ticks=[[1, "25"]]
            )
        return spec

    def test_plane(self):
        self._check(dict(kind="plano", caption="Figura", **self._plane()))

    def test_plane_axes(self):
        self._check(dict(kind="plano", **self._plane(True)))

    def test_plane_panels(self):
        self._check(
            dict(
                kind="plano_panels",
                columns=2,
                panels=[
                    dict(label="Gráfica 1", **self._plane(True)),
                    dict(label="Gráfica 2", **self._plane()),
                ],
            )
        )

    def test_unknown_type(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            draw(dict(kind="unknown"), self.root / "a.png")
        spec = self._plane()
        spec["primitives"].append(dict(type="unknown"))
        with self.assertRaisesRegex(ValueError, "unknown"):
            draw(dict(kind="plano", **spec), self.root / "a.png")

    def test_check_detects_changed_png(self):
        spec = dict(kind="table", file="one.png", header=["A"], rows=[["B"]])
        lote = self.root / "lote.json"
        lote.write_text(json.dumps(dict(figures=[spec])))
        self.assertEqual(run(lote, self.root), 0)
        self.assertEqual(run(lote, self.root, check=True), 0)
        (self.root / "one.png").write_bytes(b"changed")
        self.assertEqual(run(lote, self.root, check=True), 1)

    def test_relative_image_directory_and_check(self):
        spec = dict(kind="table", file="one.png", header=["A"], rows=[["B"]])
        lote = self.root / "lote.json"
        lote.write_text(json.dumps(dict(figures=[spec], carpeta_img="other/img")))
        with patch("scripts.figuras_saber11.ROOT", self.root):
            self.assertEqual(run(lote, self.root / "unused"), 0)
            self.assertTrue((self.root / "other/img/one.png").is_file())
            self.assertFalse((self.root / "unused/one.png").exists())
            self.assertEqual(run(lote, self.root / "unused", check=True), 0)
            (self.root / "other/img/one.png").write_bytes(b"changed")
            self.assertEqual(run(lote, self.root / "unused", check=True), 1)

    def test_absolute_image_directory_is_rejected(self):
        lote = self.root / "lote.json"
        lote.write_text(json.dumps(dict(figures=[], carpeta_img=str(self.root))))
        with patch("scripts.figuras_saber11.ROOT", self.root):
            with self.assertRaisesRegex(ValueError, "carpeta_img"):
                run(lote)

    def test_image_directory_outside_repository_is_rejected(self):
        lote = self.root / "lote.json"
        lote.write_text(json.dumps(dict(figures=[], carpeta_img="../outside")))
        with patch("scripts.figuras_saber11.ROOT", self.root):
            with self.assertRaisesRegex(ValueError, "carpeta_img"):
                run(lote)
