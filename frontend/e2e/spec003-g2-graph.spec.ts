import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { test, expect } from "./fixtures";
import type { Locator, Page } from "@playwright/test";
import {
  NODE,
  PHONE,
  dataPoint,
  noSideScroll,
  openGraphLesson,
  touchDrag,
  type Grades,
  type View,
} from "./helpers/graph";
import { conicResidual, type ConicName, type Orientation } from "../src/components/Graph/families";

/**
 * Spec 003 G2 (US14; FR-082 … FR-084; SC-007): «Atrapa la cónica», «Ajusta el modelo» and
 * «Dibuja la derivada» on a phone-sized screen, with touch only and with the keyboard only. The
 * items are those of `tests/graph_items.py` (G05 … G08), whose grading the server's tests prove;
 * the mock answers with that grading, so here the screen is under test.
 */

const ELLIPSE = {
  id: "G05",
  kind: "graph",
  tipo: "estandar",
  prompt: "Atrapa la elipse $\\dfrac{(x-1)^2}{16}+\\dfrac{(y+1)^2}{4}=1$.",
  hints: { n1: "Empieza por el centro.", n2: "a va con x.", n3: "a = 4, b = 2." },
  graph: { variant: "conic", view: { x: [-6, 6], y: [-5, 5], step: [1, 1] }, conic: "ellipse" },
};
const PARABOLA = {
  id: "G06",
  kind: "graph",
  tipo: "estandar",
  prompt: "Ubica el vértice y el foco de $y = x^2$.",
  hints: { n1: "El vértice es el punto más bajo.", n2: "$x^2 = 4py$.", n3: "$p = 1/4$." },
  graph: {
    variant: "conic",
    view: { x: [-4, 4], y: [-2, 6], step: [1, 1] },
    conic: "parabola",
    orientation: "vertical",
    p_step: 0.25,
  },
};
const MODEL = {
  id: "G07",
  kind: "graph",
  tipo: "estandar",
  prompt: "Ajusta la recta a las mediciones: que la distancia media sea la menor posible.",
  hints: { n1: "Mira la tendencia.", n2: "¿Cuánto sube por cada paso?", n3: "m ≈ 2." },
  graph: {
    variant: "model",
    view: { x: [-1, 5], y: [-1, 10], step: [1, 1] },
    family: "linear",
    params: [
      { name: "m", label: "Pendiente", range: [-3, 3], step: 0.1, start: 0 },
      { name: "b", label: "Corte", range: [-5, 5], step: 0.5, start: 0 },
    ],
    data: [[0, 1.1], [1, 2.9], [2, 5.2], [3, 6.8], [4, 9.1]],
  },
};
const DERIVATIVE = {
  id: "G08",
  kind: "graph",
  tipo: "estandar",
  prompt: "Dibuja la derivada: sube o baja cada punto hasta la pendiente de la curva.",
  hints: { n1: "¿Dónde sube la curva?", n2: "En el vértice la pendiente es 0.", n3: "Es una recta." },
  graph: {
    variant: "derivative",
    view: { x: [-2, 4], y: [-5, 5], step: [1, 1] },
    family: "quadratic",
    fixed: [1, 1, -1],
    xs: [-1, 0, 1, 2, 3],
  },
};

const FEEDBACK = {
  correct: "Exacto.",
  default: "Mira otra vez dónde queda.",
  semiejes_intercambiados: "El semieje horizontal va bajo la x: es a = 4.",
  p_y_4p: "En la ecuación, el número junto a y es 4p, no p.",
  pendiente_y_corte: "La pendiente es lo que sube por cada paso; el corte, dónde empieza.",
  eso_es_f: "Esa es la curva misma: la derivada dice qué tan inclinada está.",
};

/** graph.py's grading of G05 … G08 (tests/unit/domain/test_spec003_g2_graph.py), written out. */
const GRADES: Grades = {
  [`${NODE}-G05`]: { "1;-1;4;2": "correct", "1;-1;2;4": "semiejes_intercambiados" },
  [`${NODE}-G06`]: { "0;0;0.25": "correct", "0;0;1": "p_y_4p" },
  [`${NODE}-G07`]: { "2;1": "correct", "1;2": "pendiente_y_corte" },
  [`${NODE}-G08`]: { "-4;-2;0;2;4": "correct", "3;0;-1;0;3": "eso_es_f" },
};

const open = (page: Page, practice: object[]) =>
  openGraphLesson(page, { practice, feedback: FEEDBACK, grades: GRADES });

const card = (page: Page, item: { prompt: string }) =>
  page.locator(".block-item").filter({ hasText: item.prompt.slice(0, 20) });

const ELLIPSE_VIEW: View = { x: [-6, 6], y: [-5, 5] };
const PARABOLA_VIEW: View = { x: [-4, 4], y: [-2, 6] };
const DERIVATIVE_VIEW: View = { x: [-2, 4], y: [-5, 5] };

/** Every point of a drawn path, in data coordinates (the browser's drawing, read back). */
async function drawnPoints(path: Locator, view: View) {
  const d = (await path.getAttribute("d")) ?? "";
  return [...d.matchAll(/[ML](-?[\d.]+),(-?[\d.]+)/g)].map((m) => dataPoint(view, Number(m[1]), Number(m[2])));
}

async function press(page: Page, key: string, times: number) {
  for (let i = 0; i < times; i += 1) await page.keyboard.press(key);
}

test.describe("Spec 003 G2 — cónicas, modelos y la derivada", () => {
  test.use({ viewport: PHONE, hasTouch: true });

  test("atrapa la cónica: con el dedo, el centro y los semiejes; lo dibujado cumple la ecuación", async ({
    page,
  }) => {
    const { sent } = await open(page, [ELLIPSE]);
    const item = card(page, ELLIPSE);
    const plane = item.getByTestId("graph-plane");
    const check = item.getByRole("button", { name: "Comprobar" });
    const hit = (await item.getByTestId("graph-handle-centre").locator(".graph-hit").boundingBox())!;
    expect(hit.width).toBeGreaterThanOrEqual(44);
    await expect(check).toBeDisabled();

    await touchDrag(plane, item.getByTestId("graph-handle-centre"), ELLIPSE_VIEW, 1.2, -0.9);
    await expect(item.getByTestId("graph-handle-centre")).toHaveAttribute("aria-label", /x = 1, y = −1/);
    // The size handles travel with the centre and move along their own axis only.
    await touchDrag(plane, item.getByTestId("graph-handle-a"), ELLIPSE_VIEW, 5, 2);
    await touchDrag(plane, item.getByTestId("graph-handle-b"), ELLIPSE_VIEW, 4, 1);
    await expect(item.getByTestId("graph-handle-a")).toHaveAttribute("aria-label", /Semieje horizontal: 4\./);
    await expect(item.getByTestId("graph-handle-b")).toHaveAttribute("aria-label", /Semieje vertical: 2\./);

    // SC-007: what the browser draws satisfies the equation the server grades with.
    const points = await drawnPoints(item.getByTestId("graph-conic"), ELLIPSE_VIEW);
    expect(points.length).toBeGreaterThan(100);
    for (const { x, y } of points) {
      expect(Math.abs(conicResidual("ellipse", null, [1, -1, 4, 2], x, y))).toBeLessThan(0.02);
    }

    await check.click();
    await expect(item.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent).toEqual([{ interaction_id: `${NODE}-G05`, selected_option: "1;-1;4;2" }]);
    await noSideScroll(page);
  });

  test("atrapa la cónica: solo con el teclado, y los semiejes cambiados dan el error con nombre", async ({
    page,
  }) => {
    const { sent } = await open(page, [ELLIPSE]);
    const item = card(page, ELLIPSE);
    // Starts at (−5, −4) with a = b = 1.
    await item.getByTestId("graph-handle-centre").focus();
    await press(page, "ArrowRight", 6);
    await press(page, "ArrowUp", 3);
    await page.keyboard.press("Tab"); // a
    await press(page, "ArrowRight", 1);
    await page.keyboard.press("Tab"); // b
    await press(page, "ArrowUp", 3);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.semiejes_intercambiados)).toBeVisible();
    // A handle that moves along one axis takes every arrow: up and right grow it.
    await item.getByTestId("graph-handle-a").focus();
    await press(page, "ArrowUp", 2);
    await item.getByTestId("graph-handle-b").focus();
    await press(page, "ArrowLeft", 2);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent.map((s) => s.selected_option)).toEqual(["1;-1;2;4", "1;-1;4;2"]);
  });

  test("la parábola: el vértice y el foco, que nunca cae en el vértice", async ({ page }) => {
    const { sent } = await open(page, [PARABOLA]);
    const item = card(page, PARABOLA);
    const plane = item.getByTestId("graph-plane");
    await touchDrag(plane, item.getByTestId("graph-handle-centre"), PARABOLA_VIEW, 0, 0);
    await expect(item.locator(".graph-readout")).toHaveText(/vértice = \(0; 0\)\s+p = 1/);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.p_y_4p)).toBeVisible();

    // The focus steps by p_step; past the vertex it jumps, since p = 0 is no parabola.
    const focus = item.getByTestId("graph-handle-p");
    await focus.focus();
    await press(page, "ArrowDown", 4);
    await expect(item.locator(".graph-readout")).toHaveText(/p = −0,25/);
    await press(page, "ArrowUp", 1);
    await expect(item.locator(".graph-readout")).toHaveText(/p = 0,25/);
    for (const { x, y } of await drawnPoints(item.getByTestId("graph-conic"), PARABOLA_VIEW)) {
      expect(Math.abs(conicResidual("parabola", "vertical", [0, 0, 0.25], x, y))).toBeLessThan(0.05);
    }
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent.map((s) => s.selected_option)).toEqual(["0;0;1", "0;0;0.25"]);
    await noSideScroll(page);
  });

  test("ajusta el modelo: la distancia media cambia al mover y no envía nada", async ({ page }) => {
    const { sent, requests } = await open(page, [MODEL]);
    const item = card(page, MODEL);
    const meter = item.getByTestId("graph-distance");
    const before = [...requests];
    // y = 0 against 1,1 · 2,9 · 5,2 · 6,8 · 9,1: √(165,71 / 5) ≈ 5,76.
    await expect(meter).toHaveText("Distancia media a los puntos: 5,76");
    await item.getByTestId("graph-param-m").fill("2");
    await expect(meter).not.toHaveText(/5,76/);
    await item.getByTestId("graph-param-b").focus();
    await press(page, "ArrowRight", 2);
    await expect(meter).toHaveText("Distancia media a los puntos: 0,15");
    // It says how far, not whether it passes: no point turns «hit», nothing is sent.
    await expect(item.locator(".graph-datum.is-hit")).toHaveCount(0);
    await page.waitForLoadState("networkidle");
    expect(requests).toEqual(before);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent).toEqual([{ interaction_id: `${NODE}-G07`, selected_option: "2;1" }]);
    await noSideScroll(page);
  });

  test("dibuja la derivada: dibujar f da el error con nombre; las alturas de f′, bien", async ({ page }) => {
    const { sent } = await open(page, [DERIVATIVE]);
    const item = card(page, DERIVATIVE);
    const plane = item.getByTestId("graph-plane");
    await expect(item.locator(".graph.is-derivative .graph-curve")).toHaveCount(1);
    const handle = (i: number) => item.getByTestId(`graph-handle-d${i}`);
    const hit = (await handle(0).locator(".graph-hit").boundingBox())!;
    expect(hit.height).toBeGreaterThanOrEqual(44);

    // The keyboard draws f itself: 3, 0, −1, 0, 3.
    await handle(0).focus();
    await press(page, "ArrowUp", 3);
    await handle(2).focus();
    await press(page, "ArrowDown", 1);
    await handle(4).focus();
    await press(page, "ArrowRight", 3); // a handle that moves up and down takes every arrow
    await expect(handle(4)).toHaveAttribute("aria-label", /Altura en x = 3: 3\./);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.eso_es_f)).toBeVisible();

    // The finger: each handle only goes up or down, whatever the drag's sideways part.
    const knobX = await handle(0).locator(".graph-knob").getAttribute("cx");
    for (const [i, y] of [[0, -4], [1, -2], [2, 0], [3, 2], [4, 4]] as const) {
      await touchDrag(plane, handle(i), DERIVATIVE_VIEW, i - 1 + 0.6, y + 0.2);
    }
    await expect(handle(0).locator(".graph-knob")).toHaveAttribute("cx", knobX!);
    await item.getByRole("button", { name: "Comprobar" }).click();
    await expect(item.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent.map((s) => s.selected_option)).toEqual(["3;0;-1;0;3", "-4;-2;0;2;4"]);
    await noSideScroll(page);
  });

  test("las cónicas del navegador dan los mismos valores que el servidor", () => {
    const path = fileURLToPath(new URL("../../tests/fixtures/graph_family_samples.json", import.meta.url));
    const { conics } = JSON.parse(readFileSync(path, "utf-8")) as {
      conics: {
        conic: ConicName;
        orientation: Orientation | null;
        params: number[];
        points: [number, number][];
        residual: number[];
      }[];
    };
    expect(conics.length).toBeGreaterThanOrEqual(6);
    for (const sample of conics) {
      sample.points.forEach(([x, y], i) => {
        const got = conicResidual(sample.conic, sample.orientation, sample.params, x, y);
        expect(Math.abs(got - sample.residual[i]), `${sample.conic} at (${x}, ${y})`).toBeLessThanOrEqual(1e-9);
      });
    }
  });
});
