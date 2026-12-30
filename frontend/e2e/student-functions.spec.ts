import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * The student's screens work better in class (the team's teacher, 2026-12-26: «ataquemos el
 * funcionamiento»), without touching their look. Spec 001 UE (FR-020f): leaving a diagnostic under
 * way asks first and a failed load offers to retry. Spec 008 UE (FR-143, FR-144): the route scrolls
 * to the current step, a locked step says what opens it, «back» leaves the map for the courses, and
 * a lesson that could not be marked read says so. Spec 005 UE (FR-041): KatIA's chat does not pull
 * the phone's keyboard up when it opens. Spec 006 UE (FR-141): a saved exam is discarded only after
 * asking. The API is mocked.
 */

const json = (page: Page, url: string, body: unknown, status = 200) =>
  page.route(url, (route) =>
    route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) }),
  );

test.describe("Diagnóstico (spec 001 FR-020f)", () => {
  test("salir con el diagnóstico empezado pregunta antes (FR-020f)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/diagnostic/*", {
      completed: false,
      course_id: "calculo",
      questions: [
        { id: "q1", content: "¿Cuánto es 2 + 2?", topic: "Aritmética", difficulty: 900, options: ["3", "4"] },
        { id: "q2", content: "¿Cuánto es 3 + 3?", topic: "Aritmética", difficulty: 900, options: ["5", "6"] },
      ],
    });
    await injectAuth(page);
    await page.goto("/student/course/calculo");
    await page.getByRole("button", { name: /Comenzar/ }).click();
    await page.getByRole("button", { name: /4/ }).click();

    page.once("dialog", (d) => d.dismiss());
    await page.getByRole("button", { name: "Salir" }).click();
    await expect(page.getByText("¿Cuánto es 2 + 2?")).toBeVisible();

    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Salir" }).click();
    await expect(page).toHaveURL("/student/courses");
  });

  test("si la materia no carga, ofrece reintentar o volver (FR-020f)", async ({ page }) => {
    await mockStudentApi(page);
    let calls = 0;
    await page.route("**/api/student/diagnostic/*", (route) => {
      calls += 1;
      return calls === 1
        ? route.fulfill({ status: 404, json: { detail: "no" } })
        : route.fulfill({
            json: {
              completed: false,
              course_id: "calculo",
              questions: [{ id: "q1", content: "¿Cuánto es 2 + 2?", topic: "Aritmética", difficulty: 900, options: ["3", "4"] }],
            },
          });
    });
    await injectAuth(page);
    await page.goto("/student/course/calculo");
    const alert = page.getByRole("alert").filter({ hasText: "No se pudo cargar la materia." });
    await expect(alert.getByRole("button", { name: "Volver a materias" })).toBeVisible();
    await alert.getByRole("button", { name: "Reintentar" }).click();
    await expect(page.getByRole("button", { name: /Comenzar/ })).toBeVisible();
  });
});

const step = (i: number, state: string) => ({
  step_id: `T10.S${i}`,
  kind: "subtopic",
  unit: i < 15 ? "N1" : "N2",
  unit_title: i < 15 ? "Ángulos" : "Triángulos",
  topic: i < 15 ? "Ángulos" : "Triángulos",
  title: `Paso ${i + 1}`,
  subtopic: `paso ${i + 1}`,
  objective: "",
  prerequisites: [],
  item_count: 6,
  answers: 0,
  correct: 0,
  state,
  ficha: null,
  lesson: null,
});

async function routeMap(page: Page) {
  await mockStudentApi(page);
  const route = Array.from({ length: 30 }, (_, i) =>
    step(i, i < 25 ? "completed" : i === 25 ? "current" : i === 26 ? "available" : "blocked"),
  );
  await json(page, "**/api/student/map/*", {
    course_id: "trigonometria",
    course_name: "Trigonometría",
    diagnostic_done: true,
    nodes: [],
    route,
  });
  await injectAuth(page);
  await page.goto("/student/course/trigonometria/map");
}

test.describe("Ruta (spec 008 FR-143)", () => {
  test("abre con el paso actual arriba y un paso bloqueado dice qué lo abre (FR-165)", async ({ page }) => {
    await routeMap(page);
    // Spec 008 FR-165 (changes FR-143): the route opens at its top, which names the current step.
    const next = page.getByRole("region", { name: "Tu siguiente paso" });
    await expect(next.getByRole("heading", { name: "Paso 26" })).toBeInViewport();
    // Spec 008 FR-163: the lock says it under the label no more; a tap says which step opens it.
    const locked = page.locator(".node-anchor", { has: page.locator("button.node.blocked") }).first();
    await expect(locked).not.toContainText("Se abre al completar");
    await locked.locator("button.node").click({ force: true });
    const sheet = page.getByRole("dialog", { name: "Paso con candado" });
    await expect(sheet).toContainText("Se abre cuando completes «Paso 27».");
    await sheet.getByRole("button", { name: "Ir a Paso 26" }).click();
    await expect(sheet).toHaveCount(0);
    await expect(page.locator('.node-anchor[data-current="true"] button.node')).toBeFocused();
  });

  test("«Volver» deja el mapa y va a las materias, sin volver al mismo mapa (FR-143)", async ({ page }) => {
    await routeMap(page);
    await page.getByRole("button", { name: "Volver a la materia" }).click();
    await expect(page).toHaveURL("/student/courses");
  });
});

test.describe("Lección (spec 008 FR-144)", () => {
  test("si no se pudo marcar leída, lo dice y no se va (FR-144)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/lecciones/precalculo_calculo/C11.R0", {
      id: "C11.R0",
      course_id: "precalculo_calculo",
      title: "Repaso de expresiones algebraicas",
      topic: "Números reales y desigualdades",
      purpose: "Vas a repasar.",
      prerequisites: "Álgebra básica.",
      intro: [],
      sections: [{ title: "Semejantes", blocks: [{ kind: "p", text: "Se suman los semejantes." }] }],
    });
    await json(page, "**/api/student/lecciones/precalculo_calculo/C11.R0/leida", { detail: "no" }, 400);
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/leccion/C11.R0");
    await page.getByRole("button", { name: "Terminé la lección" }).click();
    await expect(page.getByRole("alert")).toContainText("No pudimos marcar la lección como leída");
    await expect(page).toHaveURL(/\/leccion\/C11\.R0$/);
  });
});

test.describe("KatIA (spec 005 FR-041)", () => {
  test("al abrir el chat no sube el teclado del celular (FR-041)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/ai/socratic", (route) =>
      route.fulfill({ status: 200, contentType: "text/event-stream", body: "" }),
    );
    await injectAuth(page);
    await page.goto("/student/courses");
    await page.getByRole("button", { name: /Practicar/ }).first().click();
    await page.getByRole("button", { name: /Ir a practicar/ }).click();
    await page.getByRole("button", { name: /Pregúntale a KatIA/ }).click();
    const input = page.getByPlaceholder("Escribe tu pregunta a KatIA...");
    await expect(input).toBeVisible();
    await expect(input).not.toBeFocused();
  });
});

test.describe("Examen guardado (spec 006 FR-141)", () => {
  test("«Descartar» pregunta antes de borrar el examen guardado (FR-141)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/exam/pending", []);
    await json(page, "**/api/student/exam/templates*", []);
    await injectAuth(page);
    await page.addInitScript(() => {
      window.localStorage.setItem(
        "levelup-exam-draft",
        JSON.stringify({
          sessionId: "s-ue",
          courseId: "calculo",
          courseName: "Cálculo Diferencial",
          nQuestions: 2,
          timeLimitMin: 15,
          templateId: null,
          items: [{ id: "ue-uno", content: "Pregunta uno", difficulty: 900, topic: "Límites", options: ["A", "B"], image_url: null, tags: [] }],
          answers: { "ue-uno": "B" },
          itemTimes: {},
          startedAt: Date.now() - 60_000,
          timeLimitSeconds: 900,
          savedAt: Date.now(),
        }),
      );
    });
    await page.goto("/student/exam");

    const discard = page.getByRole("button", { name: "Descartar" });
    // Un solo manejador con la lista de respuestas: con dos `page.once` el
    // segundo podía registrarse antes de que llegara el primer diálogo, y los
    // dos intentaban responderlo («dialog already handled»).
    const answers: Array<"dismiss" | "accept"> = ["dismiss", "accept"];
    page.on("dialog", (d) => (answers.shift() === "accept" ? d.accept() : d.dismiss()));

    await Promise.all([page.waitForEvent("dialog"), discard.click()]);
    await expect(discard).toBeVisible();

    await Promise.all([page.waitForEvent("dialog"), discard.click()]);
    await expect(discard).toHaveCount(0);
  });
});
