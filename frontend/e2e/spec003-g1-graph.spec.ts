import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";
import type { Locator, Page } from "@playwright/test";
import { derivative, evaluate, type FamilyName } from "../src/components/Graph/families";

/**
 * Spec 003 G1 (US10 … US13; FR-070 … FR-080; SC-007, SC-008): the interactive graph in a lesson,
 * on a phone-sized screen, with touch only and with the keyboard only. The API is mocked: it
 * grades the way `src/domain/learning/graph.py` does for these items (the server's own tests
 * prove that); here the screen is under test — what it draws, what it sends and when.
 */
const COURSE = "algebra_basica";
const NODE = "PREALG-N1-B04-NATURALES-CONTAR";
const LESSON_URL = `**/api/student/lessons/${COURSE}/${NODE}`;
const PHONE = { width: 375, height: 812 };

const POINT = {
  id: "G01",
  kind: "graph",
  tipo: "estandar",
  prompt: "Ubica el faro: 3 km al este y 2 km al sur del puerto.",
  hints: { n1: "Primero el este.", n2: "Luego el sur.", n3: "Este es x; sur es y negativa." },
  graph: {
    variant: "point",
    view: { x: [-5, 5], y: [-5, 5], step: [1, 1] },
    handles: [{ id: "A", label: "Faro" }],
  },
};
const CURVE = {
  id: "G03",
  kind: "graph",
  tipo: "estandar",
  prompt: "Ajusta la onda para que pase por las seis mediciones.",
  hints: { n1: "Mira la altura.", n2: "Mira cada cuánto se repite.", n3: "A = 2, B = 2." },
  graph: {
    variant: "curve",
    view: { x: ["-pi/2", "2pi"], y: [-3, 5], step: ["pi/4", 1] },
    family: "sine",
    params: [
      { name: "A", label: "Altura", range: [0, 4], step: 0.5, start: 1 },
      { name: "B", label: "Frecuencia", range: [0.5, 3], step: 0.5, start: 1 },
      { name: "C", label: "Corrimiento", range: ["-2pi", "2pi"], step: "pi/6", start: 0 },
      { name: "D", label: "Nivel medio", range: [-3, 3], step: 0.5, start: 0 },
    ],
    data: [[0, 1], ["pi/4", 3], ["pi/2", 1], ["3pi/4", -1], ["pi", 1], ["5pi/4", 3]],
    display_tolerance: 0.2,
  },
};
const TANGENT = {
  id: "G04",
  kind: "graph",
  tipo: "estandar",
  prompt: "Gira la recta hasta que toque la curva solo en el punto marcado.",
  hints: { n1: "Acércate al punto.", n2: "Mira la pendiente.", n3: "Es 2." },
  graph: {
    variant: "tangent",
    view: { x: [-3, 3], y: [-2, 6], step: [1, 1] },
    family: "quadratic",
    fixed: [1, 0, 0],
    at: 1,
    slope_step: 0.5,
    slope_range: [-6, 6],
  },
};
const EXPLORE = {
  variant: "explore",
  prompt: "Mueve la frecuencia y mira qué le pasa a la onda.",
  view: { x: ["-pi", "2pi"], y: [-3, 3], step: ["pi/2", 1] },
  family: "sine",
  params: [
    { name: "A", label: "Altura", range: [0, 3], step: 0.5, start: 1 },
    { name: "B", label: "Frecuencia", range: [0.5, 4], step: 0.5, start: 1 },
    { name: "C", label: "Corrimiento", range: ["-pi", "pi"], step: "pi/6", start: 0 },
    { name: "D", label: "Nivel medio", range: [-2, 2], step: 0.5, start: 0 },
  ],
};

const FEEDBACK = {
  correct: "Exacto.",
  default: "Mira otra vez dónde queda.",
  coordenadas_invertidas: "Pusiste primero el sur: la primera coordenada es el este (x).",
  periodo_y_frecuencia: "La onda se repite cada π: B es cuántas veces cabe en 2π.",
  secante_no_tangente: "Esa recta corta la curva en otro punto: es una secante.",
};

/** What the server answers for these items (graph.py's grading, written out). */
const GRADES: Record<string, Record<string, string>> = {
  [`${NODE}-G01`]: { "3;-2": "correct", "-2;3": "coordenadas_invertidas" },
  [`${NODE}-G03`]: { "2;2;0;1": "correct", "2;0.5;0;1": "periodo_y_frecuencia" },
  [`${NODE}-G04`]: { "2": "correct", "3": "secante_no_tangente" },
};

type Responses = Record<string, { selected_option: string; is_expected: boolean | null }>;

function lesson(practice: object[], responses: Responses = {}, explore?: object) {
  return {
    node_id: NODE,
    node_type: "concept",
    course_id: COURSE,
    i18n_prefix: "",
    next_node_id: null,
    state: "current",
    presentation: "basico",
    explored_complex_branch: false,
    affects_elo: false,
    is_safe_zone: true,
    optional_branch: false,
    objectives: [],
    optional_objectives: [],
    unlock_after: null,
    interactions: [],
    progress: {
      state: "current",
      objectives_viewed: false,
      math_convention_viewed: false,
      viewed_at: null,
      completed_at: null,
      responses,
    },
    content: {
      kind: "eleven_block_node",
      title: "Mapa de la rada",
      intro: "Coordenadas en el mapa.",
      ...(explore ? { explore_graph: explore } : {}),
      discovery: { eyebrow: "Descubre", title: "Ubicar", body: "…", cases: [], resolution: "…" },
      definition_title: "El plano",
      definition_katex: "(x, y)",
      definition_symbols: [],
      definition: "Dos números ubican un punto.",
      worked_examples: [],
      practice,
      feedback: FEEDBACK,
      footer: { label: "Dominio", states: { sin_ayuda: "Sin ayuda", consolidacion: "Con ayuda", repasar: "Repasar" } },
      finish_label: "Terminar el nodo",
    },
  };
}

/** Opens the lesson; returns the bodies sent to `/interactions` and every API request made. */
async function open(page: Page, practice: object[], responses: Responses = {}, explore?: object) {
  const sent: { interaction_id: string; selected_option: string }[] = [];
  const requests: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (url.pathname.startsWith("/api/")) requests.push(`${request.method()} ${url.pathname}`);
  });
  await page.route(LESSON_URL, (route) => route.fulfill({ json: lesson(practice, responses, explore) }));
  await page.route(`${LESSON_URL}/events`, (route) =>
    route.fulfill({ json: lesson(practice, responses, explore) }),
  );
  await page.route(`${LESSON_URL}/interactions`, async (route) => {
    const body = route.request().postDataJSON();
    sent.push(body);
    const key = GRADES[body.interaction_id]?.[body.selected_option] ?? "default";
    await route.fulfill({
      json: {
        interaction_id: body.interaction_id,
        selected_option: body.selected_option,
        is_expected: key === "correct",
        misconception_tag: null,
        feedback_key: key,
      },
    });
  });
  await mockStudentApi(page);
  await injectAuth(page);
  await page.goto(`/student/course/${COURSE}/lesson/${NODE}`);
  await expect(page.getByRole("heading", { name: "Mapa de la rada" })).toBeVisible();
  await page.waitForLoadState("networkidle");
  return { sent, requests };
}

/** The client point of a data coordinate on a plane (the plane's own mapping, W 360 × H 300). */
async function clientPoint(plane: Locator, view: { x: number[]; y: number[] }, x: number, y: number) {
  const box = (await plane.boundingBox())!;
  const [W, H, PAD] = [360, 300, 30];
  const vx = PAD + ((x - view.x[0]) / (view.x[1] - view.x[0])) * (W - 2 * PAD);
  const vy = H - PAD - ((y - view.y[0]) / (view.y[1] - view.y[0])) * (H - 2 * PAD);
  return { clientX: box.x + (vx * box.width) / W, clientY: box.y + (vy * box.height) / H };
}

/** A finger drag: pointer events of type touch, from the handle to (x, y). */
async function touchDrag(plane: Locator, handle: Locator, view: { x: number[]; y: number[] }, x: number, y: number) {
  const from = (await handle.locator(".graph-knob").boundingBox())!;
  const start = { clientX: from.x + from.width / 2, clientY: from.y + from.height / 2 };
  const touch = { pointerId: 7, pointerType: "touch", isPrimary: true, bubbles: true };
  await handle.dispatchEvent("pointerdown", { ...touch, ...start });
  const end = await clientPoint(plane, view, x, y);
  for (const t of [0.5, 1]) {
    await plane.dispatchEvent("pointermove", {
      ...touch,
      clientX: start.clientX + (end.clientX - start.clientX) * t,
      clientY: start.clientY + (end.clientY - start.clientY) * t,
    });
  }
  await plane.dispatchEvent("pointerup", { ...touch, ...end });
}

async function noSideScroll(page: Page) {
  const width = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(width).toBeLessThanOrEqual(PHONE.width);
}

const POINT_VIEW = { x: [-5, 5], y: [-5, 5] };
const TANGENT_VIEW = { x: [-3, 3], y: [-2, 6] };

test.describe("Spec 003 G1 — la gráfica interactiva", () => {
  test.use({ viewport: PHONE, hasTouch: true });

  test("pon el punto: con el dedo, en 375 px, sin desplazar la página", async ({ page }) => {
    const { sent } = await open(page, [POINT]);
    const card = page.locator(".block-item").filter({ hasText: POINT.prompt });
    const plane = card.getByTestId("graph-plane");
    const handle = card.getByTestId("graph-handle-A");
    const check = card.getByRole("button", { name: "Comprobar" });

    // FR-074: 44 px of touch area, the plane inside the screen.
    const hit = (await handle.locator(".graph-hit").boundingBox())!;
    expect(hit.width).toBeGreaterThanOrEqual(44);
    await noSideScroll(page);

    // Nothing moved yet: nothing to check.
    await expect(check).toBeDisabled();
    await touchDrag(plane, handle, POINT_VIEW, 3.2, -1.9); // snaps to (3, −2)
    await expect(handle).toHaveAttribute("aria-label", /x = 3, y = −2/);
    await check.click();
    await expect(card.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent).toEqual([{ interaction_id: `${NODE}-G01`, selected_option: "3;-2" }]);
    // Right: locked, like any item.
    await expect(check).toBeDisabled();
    await noSideScroll(page);
  });

  test("pon el punto: solo con el teclado", async ({ page }) => {
    const { sent } = await open(page, [POINT]);
    const card = page.locator(".block-item").filter({ hasText: POINT.prompt });
    const handle = card.getByTestId("graph-handle-A");
    // Starts at (−4, −4): seven steps right, two up.
    await handle.focus();
    for (let i = 0; i < 7; i += 1) await page.keyboard.press("ArrowRight");
    await page.keyboard.press("ArrowUp");
    await page.keyboard.press("ArrowUp");
    await expect(handle).toHaveAttribute("aria-label", /x = 3, y = −2/);
    await page.keyboard.press("Tab");
    await expect(card.getByRole("button", { name: "Comprobar" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(card.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent.at(-1)?.selected_option).toBe("3;-2");
  });

  test("el error con nombre llega del servidor", async ({ page }) => {
    const { sent } = await open(page, [POINT]);
    const card = page.locator(".block-item").filter({ hasText: POINT.prompt });
    const plane = card.getByTestId("graph-plane");
    const handle = card.getByTestId("graph-handle-A");
    await touchDrag(plane, handle, POINT_VIEW, -2, 3);
    await card.getByRole("button", { name: "Comprobar" }).click();
    await expect(card.getByText(FEEDBACK.coordenadas_invertidas)).toBeVisible();
    expect(sent.at(-1)?.selected_option).toBe("-2;3");
    // Not locked: the student moves the point and checks again.
    await touchDrag(plane, handle, POINT_VIEW, 3, -2);
    await card.getByRole("button", { name: "Comprobar" }).click();
    await expect(card.getByText(FEEDBACK.correct)).toBeVisible();
  });

  test("al recargar, los puntos quedan donde estaban", async ({ page }) => {
    await open(page, [POINT, CURVE], {
      [`${NODE}-G01`]: { selected_option: "-2;3", is_expected: false },
      [`${NODE}-G03`]: { selected_option: "2;2;0;1", is_expected: true },
    });
    const point = page.locator(".block-item").filter({ hasText: POINT.prompt });
    await expect(point.getByTestId("graph-handle-A")).toHaveAttribute("aria-label", /x = −2, y = 3/);
    // A stored answer is a moved one: it can be checked again at once.
    await expect(point.getByRole("button", { name: "Comprobar" })).toBeEnabled();
    const curve = page.locator(".block-item").filter({ hasText: CURVE.prompt });
    await expect(curve.getByTestId("graph-param-A")).toHaveValue("2");
    await expect(curve.getByTestId("graph-param-B")).toHaveValue("2");
    await expect(curve.getByTestId("graph-meter")).toHaveText("La curva pasa por 6 de 6 puntos");
    await expect(curve.getByRole("button", { name: "Comprobar" })).toBeDisabled(); // right: locked
  });

  test("ajusta la curva: el contador cambia al mover y no envía nada", async ({ page }) => {
    const { requests } = await open(page, [CURVE]);
    const card = page.locator(".block-item").filter({ hasText: CURVE.prompt });
    const meter = card.getByTestId("graph-meter");
    const before = [...requests];
    // sin(x) touches only (π/2, 1); 2·sin(x) + 1 touches x = 0 and x = π.
    await expect(meter).toHaveText("La curva pasa por 1 de 6 puntos");
    await card.getByTestId("graph-param-A").fill("2");
    await card.getByTestId("graph-param-D").fill("1");
    await expect(meter).toHaveText("La curva pasa por 2 de 6 puntos");
    await card.getByTestId("graph-param-B").fill("2");
    await expect(meter).toHaveText("La curva pasa por 6 de 6 puntos");
    await expect(card.locator(".graph-datum.is-hit")).toHaveCount(6);
    await page.waitForLoadState("networkidle");
    expect(requests).toEqual(before);
    await noSideScroll(page);
  });

  test("ajusta la curva: comprobar con todos los puntos", async ({ page }) => {
    const { sent } = await open(page, [CURVE]);
    const card = page.locator(".block-item").filter({ hasText: CURVE.prompt });
    // Keyboard on the sliders: A 1 → 2, B 1 → 2, D 0 → 1 (steps of 0.5).
    for (const [name, presses] of [["A", 2], ["B", 2], ["D", 2]] as const) {
      await card.getByTestId(`graph-param-${name}`).focus();
      for (let i = 0; i < presses; i += 1) await page.keyboard.press("ArrowRight");
    }
    await expect(card.getByTestId("graph-meter")).toHaveText("La curva pasa por 6 de 6 puntos");
    await card.getByRole("button", { name: "Comprobar" }).click();
    await expect(card.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent).toEqual([{ interaction_id: `${NODE}-G03`, selected_option: "2;2;0;1" }]);
  });

  test("pon la tangente: la recta gira por el punto y nada dice si está bien antes de comprobar", async ({
    page,
  }) => {
    const { sent, requests } = await open(page, [TANGENT]);
    const card = page.locator(".block-item").filter({ hasText: TANGENT.prompt });
    const plane = card.getByTestId("graph-plane");
    const handle = card.getByTestId("graph-handle-slope");
    const check = card.getByRole("button", { name: "Comprobar" });
    await expect(check).toBeDisabled();
    const before = [...requests];

    // A finger on the line at x = 2: through (1, 1) and (2, 3), slope 2.
    await touchDrag(plane, handle, TANGENT_VIEW, 2, 3);
    await expect(handle).toHaveAttribute("aria-valuetext", "pendiente 2");
    // The line still passes through the point, whatever its slope (FR-079).
    const line = card.locator(".graph-tangent");
    const [x1, y1, x2, y2] = await Promise.all(["x1", "y1", "x2", "y2"].map((a) => line.getAttribute(a)));
    const anchor = card.locator(".graph-anchor");
    const [cx, cy] = await Promise.all(["cx", "cy"].map((a) => anchor.getAttribute(a)));
    const along = (Number(cx) - Number(x1)) / (Number(x2) - Number(x1));
    expect(Math.abs(Number(y1) + along * (Number(y2) - Number(y1)) - Number(cy))).toBeLessThan(0.01);
    // No sign of right or wrong before «Comprobar».
    await expect(card.locator(".block-feedback")).toHaveCount(0);
    await expect(card.locator(".is-hit")).toHaveCount(0);
    await page.waitForLoadState("networkidle");
    expect(requests).toEqual(before);

    // The keyboard turns it too: one step up is the secant's slope, the named error.
    await handle.focus();
    await page.keyboard.press("ArrowUp");
    await page.keyboard.press("ArrowUp");
    await check.click();
    await expect(card.getByText(FEEDBACK.secante_no_tangente)).toBeVisible();
    await handle.focus();
    await page.keyboard.press("ArrowDown");
    await page.keyboard.press("ArrowDown");
    await check.click();
    await expect(card.getByText(FEEDBACK.correct)).toBeVisible();
    expect(sent.map((s) => s.selected_option)).toEqual(["3", "2"]);
    await noSideScroll(page);
  });

  test("explorar: mover no envía nada ni cuenta para completar", async ({ page }) => {
    const { requests } = await open(page, [], {}, EXPLORE);
    const explore = page.getByRole("region", { name: "Explora la gráfica" });
    await expect(explore.locator("p", { hasText: EXPLORE.prompt })).toBeVisible();
    const curve = explore.locator(".graph-curve");
    const before = [...requests];
    const shape = await curve.getAttribute("d");
    await explore.getByTestId("graph-param-B").focus();
    await page.keyboard.press("ArrowRight");
    await expect(curve).not.toHaveAttribute("d", shape!);
    await expect(explore.getByRole("button", { name: "Comprobar" })).toHaveCount(0);
    await page.waitForLoadState("networkidle");
    expect(requests).toEqual(before);
    await noSideScroll(page);
  });

  test("las familias dibujan lo mismo que calcula el servidor", () => {
    const path = fileURLToPath(new URL("../../tests/fixtures/graph_family_samples.json", import.meta.url));
    const { samples } = JSON.parse(readFileSync(path, "utf-8")) as {
      samples: { family: FamilyName; params: number[]; x: number[]; f: (number | null)[]; df: (number | null)[] }[];
    };
    expect(samples.length).toBeGreaterThan(0);
    for (const sample of samples) {
      sample.x.forEach((x, i) => {
        for (const [got, want] of [
          [evaluate(sample.family, sample.params, x), sample.f[i]],
          [derivative(sample.family, sample.params, x), sample.df[i]],
        ] as const) {
          if (want === null) expect(got, `${sample.family} at ${x}`).toBeNull();
          else expect(Math.abs((got as number) - want), `${sample.family} at ${x}`).toBeLessThanOrEqual(1e-9);
        }
      });
    }
  });
});
