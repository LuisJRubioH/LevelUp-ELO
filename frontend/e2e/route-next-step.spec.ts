import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery VD (FR-165 … FR-169): the 10.° and 11.° route as in the sketch of the 11.° route
 * (the team's teacher, 2026-12-29, «Pasarlo al código»). A colleague of hers tried «Precálculo y
 * cálculo» on his phone and saw only the main nodes: 25 of its 29 steps start locked and nothing
 * said what each one held. The route now opens on «Tu siguiente paso» with one button, lists what
 * comes next in the unit and what opens it, and a locked lesson says so instead of blaming the
 * connection. The API is mocked.
 */
const U4 = "La derivada";
const step = (o: Partial<Record<string, unknown>> & { step_id: string; title: string; state: string }) => ({
  kind: "subtopic",
  unit: "N1",
  unit_title: "Números reales y desigualdades",
  topic: "Números reales y desigualdades",
  subtopic: String(o.title).toLowerCase(),
  objective: `Objetivo de ${String(o.title).toLowerCase()}`,
  prerequisites: [],
  item_count: 10,
  answers: 0,
  correct: 0,
  ficha: null,
  lesson: null,
  ...o,
});
const ficha = (id: string, title: string) => ({ id, title, subtopic: title.toLowerCase(), kind: "ficha" });
const lesson = (id: string, title: string) => ({ id, title, subtopic: "", kind: "lesson" });

const ROUTE = [
  step({ step_id: "C11.R0", kind: "lesson", title: "Repaso de expresiones algebraicas", state: "current",
    objective: "Reduce términos semejantes y factoriza", item_count: 0, lesson: lesson("C11.R0", "Repaso de expresiones algebraicas") }),
  step({ step_id: "C11.R1", title: "Sistemas numéricos", state: "blocked", item_count: 10,
    objective: "Clasifica números", ficha: ficha("C11.R1", "Sistemas numéricos") }),
  step({ step_id: "C11.R2", title: "Intervalos", state: "blocked", item_count: 11, ficha: ficha("C11.R2", "Intervalos") }),
  step({ step_id: "C11.R3", title: "Valor absoluto", state: "blocked" }),
];

// The derivative unit alone (the route numbers it 1), with its second entry lesson (C11.P0) locked.
const ROUTE_U4 = [
  ...["D1", "D2", "D3"].map((id, i) =>
    step({ step_id: `C11.${id}`, unit: "N4", unit_title: U4, topic: U4, title: `Derivada ${i + 1}`,
      state: i === 0 ? "current" : "blocked", ficha: ficha(`C11.${id}`, `Derivada ${i + 1}`) }),
  ),
  step({ step_id: "C11.P0", kind: "lesson", unit: "N4", unit_title: U4, topic: "Aplicaciones de la derivada",
    title: "Lo que la pendiente dice de la forma", state: "blocked", item_count: 0,
    lesson: lesson("C11.P0", "Lo que la pendiente dice de la forma") }),
];

async function openRoute(page: Page, route = ROUTE, nodes: unknown[] = [], width = 390, height = 844) {
  await page.setViewportSize({ width, height });
  await mockStudentApi(page);
  await page.route("**/api/student/map/*", (r) =>
    r.fulfill({
      json: { course_id: "precalculo_calculo", course_name: "Precálculo y cálculo", diagnostic_done: true, nodes, route },
    }),
  );
  await injectAuth(page);
  await page.goto("/student/course/precalculo_calculo/map");
  await expect(page.locator(".map-nodes button.node")).toHaveCount(route.length);
}

test.describe("Ruta: tu siguiente paso arriba (spec 008 VD)", () => {
  test("abre con «Tu siguiente paso» y un solo botón, que abre el paso (FR-165, FR-167)", async ({ page }) => {
    await openRoute(page);
    const next = page.getByRole("region", { name: "Tu siguiente paso" });
    await expect(next).toContainText("Tu siguiente paso · Números reales y desigualdades");
    await expect(next.getByRole("heading", { name: "Repaso de expresiones algebraicas" })).toBeVisible();
    await expect(next).toContainText("Reduce términos semejantes y factoriza");
    const start = next.getByRole("button", { name: "Empezar" });
    await expect(start).toBeInViewport();
    await expect(start).toHaveCSS("background-color", "rgb(91, 82, 230)");
    // FR-167: one main button on the screen: «Continuar mi ruta» waits until «Empezar» is out of view.
    await expect(page.getByRole("button", { name: "Continuar mi ruta" })).toHaveCount(0);
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await expect(page.getByRole("button", { name: "Continuar mi ruta" })).toBeInViewport();
    await page.evaluate(() => window.scrollTo(0, 0));
    await start.click();
    await expect(page).toHaveURL("/student/course/precalculo_calculo/leccion/C11.R0");
  });

  test("dice qué trae cada paso que sigue y qué lo abre, sin tocarlo (FR-166)", async ({ page }) => {
    await openRoute(page);
    const next = page.getByRole("region", { name: "Tu siguiente paso" });
    await expect(next).toContainText("Lo que sigue en la unidad 1");
    const rows = next.locator(".lm-next-row");
    await expect(rows).toHaveCount(2);
    await expect(rows.nth(0)).toContainText("2. Sistemas numéricos");
    await expect(rows.nth(0)).toContainText("Clasifica números · 10 preguntas");
    await expect(rows.nth(0)).toContainText("Se abre al terminar el paso 1");
    await expect(rows.nth(1)).toContainText("3. Intervalos");
    await expect(rows.nth(1)).toContainText("11 preguntas");
    // The route's note is gone: each step says it. A locked node says what opens it to a screen reader.
    await expect(page.locator(".lm-route-note")).toHaveCount(0);
    await expect(page.locator('button.node[title="Sistemas numéricos"]')).toHaveAttribute(
      "aria-label",
      "Sistemas numéricos: con candado. Se abre cuando completes «Repaso de expresiones algebraicas».",
    );
    // A row opens what its node opens: here, the locked step's sheet.
    await rows.nth(0).click();
    await expect(page.getByRole("dialog", { name: "Paso con candado" })).toContainText(
      "Se abre cuando completes «Repaso de expresiones algebraicas».",
    );
    await page.keyboard.press("Escape");
    // «Ver el mapa» takes the student to the current step on the map.
    await next.getByRole("button", { name: "Ver el mapa" }).click();
    const here = page.locator('.node-anchor[data-current="true"] button.node');
    await expect(here).toBeInViewport();
    await expect(here).toBeFocused();
  });

  test("las fichas de la unidad se abren en una hoja y una lección con candado lo dice (FR-168)", async ({ page }) => {
    await openRoute(page, ROUTE_U4, [
      { topic: U4, label: U4, elo: null, rd: 350, item_count: 30, state: "available",
        fichas: [ficha("C11.D1", "Derivada 1")] },
      { topic: "Aplicaciones de la derivada", label: "Aplicaciones de la derivada", elo: null, rd: 350, item_count: 30,
        state: "available", fichas: [lesson("C11.P0", "Lo que la pendiente dice de la forma")] },
    ]);
    await page.getByRole("button", { name: "Fichas (4)" }).click();
    const sheet = page.getByRole("dialog", { name: "Fichas de la unidad 1" });
    await expect(sheet).toContainText("Léelas cuando quieras. No cambian tu ELO.");
    const locked = sheet.locator(".lm-cards-row.locked");
    await expect(locked).toContainText("Lo que la pendiente dice de la forma");
    await expect(locked).toContainText("Lección del paso 4 · se abre al llegar a ese paso");
    await expect(locked).toBeDisabled();
    await locked.click({ force: true });
    await expect(page).toHaveURL("/student/course/precalculo_calculo/map");
    await sheet.getByRole("button", { name: "Derivada 2" }).click();
    await expect(page).toHaveURL("/student/course/precalculo_calculo/ficha/C11.D2");
    // The course map's «Fichas de repaso» list says it too, and does not open it.
    await page.goBack();
    const card = page.locator(".lm-fichas .lm-leccion-card");
    await expect(card).toContainText("Se abre al llegar a su paso");
    await expect(card).toBeDisabled();
  });

  test("en pantalla ancha, «Tu siguiente paso» va a la derecha del mapa (FR-165)", async ({ page }) => {
    await openRoute(page, ROUTE, [], 1366, 860);
    const panel = await page.getByRole("region", { name: "Tu siguiente paso" }).boundingBox();
    const canvas = await page.locator(".lm-canvas").boundingBox();
    expect(panel!.x).toBeGreaterThanOrEqual(canvas!.x + canvas!.width);
    await expect(page.getByRole("button", { name: "Empezar" })).toBeInViewport();
  });

  test("una lección con candado lo dice y vuelve a la ruta, no culpa a la conexión (FR-169)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/lecciones/**", (r) =>
      r.fulfill({ status: 403, json: { detail: "Este paso se abre cuando completes el anterior de la unidad." } }),
    );
    await page.route("**/api/student/map/*", (r) =>
      r.fulfill({ json: { course_id: "precalculo_calculo", course_name: "Precálculo y cálculo", diagnostic_done: true, nodes: [], route: ROUTE_U4 } }),
    );
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/leccion/C11.P0");
    await expect(page.getByRole("heading", { name: "Esta lección todavía tiene candado" })).toBeVisible();
    await expect(page.getByText("Revisa tu conexión")).toHaveCount(0);
    await page.getByRole("button", { name: "Volver a la ruta" }).click();
    await expect(page).toHaveURL("/student/course/precalculo_calculo/map");
  });
});
