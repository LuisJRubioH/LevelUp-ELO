import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery VC (FR-164): «Continuar mi ruta» opens the student's current step. The route
 * already opens at that step (FR-143), so a button that only scrolled there did nothing a student
 * could see, above all on the first step: the team's teacher, on her phone, 2026-12-29, «El botón
 * de comenzar mi ruta no funciona». The API is mocked.
 */
const step = (i: number, state: string, lesson = false) => ({
  step_id: `T10.S${i}`,
  kind: lesson ? "lesson" : "subtopic",
  unit: "N1",
  unit_title: "Ángulos",
  topic: "Ángulos",
  title: `Paso ${i + 1}`,
  subtopic: `paso ${i + 1}`,
  objective: "",
  prerequisites: [],
  item_count: 6,
  answers: 0,
  correct: 0,
  state,
  ficha: null,
  lesson: lesson ? { id: "T10.L1", title: "Paso 1" } : null,
});

async function openRoute(page: Page, route: ReturnType<typeof step>[]) {
  await mockStudentApi(page);
  await page.route("**/api/student/map/*", (r) =>
    r.fulfill({
      json: { course_id: "trigonometria", course_name: "Trigonometría", diagnostic_done: true, nodes: [], route },
    }),
  );
  await injectAuth(page);
  await page.goto("/student/course/trigonometria/map");
  await expect(page.locator(".map-nodes button.node")).toHaveCount(route.length);
}

test.describe("«Continuar mi ruta» abre el paso actual (spec 008 VC)", () => {
  test.use({ viewport: { width: 412, height: 915 }, hasTouch: true, isMobile: true });

  test("en el primer paso, tocarlo abre el paso para practicar (FR-164)", async ({ page }) => {
    await openRoute(page, [step(0, "current"), ...[1, 2, 3, 4].map((i) => step(i, "blocked"))]);
    // FR-167: the button shows once «Empezar» at the top is out of view.
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.getByRole("button", { name: "Continuar mi ruta" }).tap();
    const sheet = page.getByRole("dialog");
    await expect(sheet).toContainText("Paso 1");
    await expect(sheet.getByRole("button", { name: "Practicar" })).toBeVisible();
  });

  test("si el paso actual es una lección, la abre (FR-164)", async ({ page }) => {
    await openRoute(page, [step(0, "current", true), ...[1, 2].map((i) => step(i, "blocked"))]);
    // FR-167: the button shows once «Empezar» at the top is out of view.
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.getByRole("button", { name: "Continuar mi ruta" }).tap();
    await expect(page).toHaveURL("/student/course/trigonometria/leccion/T10.L1");
  });
});
