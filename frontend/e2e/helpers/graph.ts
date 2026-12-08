import { expect } from "../fixtures";
import { injectAuth, mockStudentApi } from "./auth";
import type { Locator, Page } from "@playwright/test";

/**
 * Spec 003 G1 and G2: one lesson with graph items, its API mocked. The mock grades the way
 * `src/domain/learning/graph.py` does for the items under test (the server's own tests prove
 * that); the screen is what is under test.
 */
export const COURSE = "algebra_basica";
export const NODE = "PREALG-N1-B04-NATURALES-CONTAR";
const LESSON_URL = `**/api/student/lessons/${COURSE}/${NODE}`;
export const PHONE = { width: 375, height: 812 };

export type Responses = Record<string, { selected_option: string; is_expected: boolean | null }>;
/** interaction id → answer string → the feedback key the server answers with. */
export type Grades = Record<string, Record<string, string>>;

type Setup = {
  practice: object[];
  feedback: Record<string, string>;
  grades: Grades;
  responses?: Responses;
  explore?: object;
};

function lesson({ practice, feedback, responses = {}, explore }: Setup) {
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
      feedback,
      footer: { label: "Dominio", states: { sin_ayuda: "Sin ayuda", consolidacion: "Con ayuda", repasar: "Repasar" } },
      finish_label: "Terminar el nodo",
    },
  };
}

/** Opens the lesson; returns the bodies sent to `/interactions` and every API request made. */
export async function openGraphLesson(page: Page, setup: Setup) {
  const sent: { interaction_id: string; selected_option: string }[] = [];
  const requests: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (url.pathname.startsWith("/api/")) requests.push(`${request.method()} ${url.pathname}`);
  });
  await page.route(LESSON_URL, (route) => route.fulfill({ json: lesson(setup) }));
  await page.route(`${LESSON_URL}/events`, (route) => route.fulfill({ json: lesson(setup) }));
  await page.route(`${LESSON_URL}/interactions`, async (route) => {
    const body = route.request().postDataJSON();
    sent.push(body);
    const key = setup.grades[body.interaction_id]?.[body.selected_option] ?? "default";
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

export type View = { x: number[]; y: number[] };

/** The client point of a data coordinate on a plane (the plane's own mapping, W 360 × H 300). */
export async function clientPoint(plane: Locator, view: View, x: number, y: number) {
  const box = (await plane.boundingBox())!;
  const [W, H, PAD] = [360, 300, 30];
  const vx = PAD + ((x - view.x[0]) / (view.x[1] - view.x[0])) * (W - 2 * PAD);
  const vy = H - PAD - ((y - view.y[0]) / (view.y[1] - view.y[0])) * (H - 2 * PAD);
  return { clientX: box.x + (vx * box.width) / W, clientY: box.y + (vy * box.height) / H };
}

/** The data coordinate of a point in the SVG's own units (the inverse of the plane's mapping). */
export function dataPoint(view: View, vx: number, vy: number) {
  const [W, H, PAD] = [360, 300, 30];
  return {
    x: view.x[0] + ((vx - PAD) / (W - 2 * PAD)) * (view.x[1] - view.x[0]),
    y: view.y[0] + ((H - PAD - vy) / (H - 2 * PAD)) * (view.y[1] - view.y[0]),
  };
}

/** Waits until the plane holds still: feedback appearing scrolls the page smoothly. */
async function settle(plane: Locator) {
  let before = await plane.boundingBox();
  for (let i = 0; i < 40; i += 1) {
    await plane.page().evaluate(() => new Promise((done) => requestAnimationFrame(() => done(null))));
    const now = await plane.boundingBox();
    if (now && before && now.x === before.x && now.y === before.y) return;
    before = now;
  }
}

/** A finger drag: pointer events of type touch, from the handle to (x, y). */
export async function touchDrag(plane: Locator, handle: Locator, view: View, x: number, y: number) {
  await settle(plane);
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

export async function noSideScroll(page: Page) {
  const width = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(width).toBeLessThanOrEqual(PHONE.width);
}
