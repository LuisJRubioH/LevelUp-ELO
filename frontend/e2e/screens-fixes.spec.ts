import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * Two fixes from the screens inventory before class (the team's teacher, 2026-12-26: «Arreglarlos
 * ya»). Spec 006 UF (FR-137): the exam form's tab goes back to the exam being edited as it was, and
 * an unsaved change is dropped only once the teacher says so. Spec 001 UF (FR-020e): the
 * diagnostic offers one way to pass a question, «No lo sé». The API is mocked.
 */

const DRAFT = {
  id: 1,
  teacher_id: 1,
  course_id: "trigonometria",
  title: "Diagnóstico 10-1",
  time_limit_min: 15,
  item_ids: ["a"],
  archived: false,
  created_at: "2026-12-26",
  assigned: false,
  locked: false,
  open_questions: [],
  max_attempts: 1,
  practice: true,
  open_weight: 0,
};

async function openExams(page: import("@playwright/test").Page) {
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ status: 200, json: [{ id: "trigonometria", name: "Trigonometría", block: "Colegio" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) =>
    route.fulfill({ status: 200, json: [DRAFT] }),
  );
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");
}

test.describe("Exámenes — el formulario no pierde lo que llevas (FR-137)", () => {
  test("la pestaña del formulario vuelve al examen que estabas editando, tal como iba (FR-137)", async ({ page }) => {
    await openExams(page);
    const card = page.locator(".ex-card").filter({ hasText: "Diagnóstico 10-1" });
    await card.getByRole("button", { name: "Editar" }).click();
    await page.getByLabel("Título del examen").fill("Diagnóstico 10-1 (revisado)");

    await page.getByRole("button", { name: /Mis exámenes/ }).click();
    await page.getByRole("button", { name: /Editar examen/ }).click();
    await expect(page.getByLabel("Título del examen")).toHaveValue("Diagnóstico 10-1 (revisado)");

    // On the form already, its tab changes nothing.
    await page.getByRole("button", { name: /Editar examen/ }).click();
    await expect(page.getByLabel("Título del examen")).toHaveValue("Diagnóstico 10-1 (revisado)");
  });

  test("«Cancelar» con cambios sin guardar pregunta antes de descartarlos (FR-137)", async ({ page }) => {
    await openExams(page);
    const card = page.locator(".ex-card").filter({ hasText: "Diagnóstico 10-1" });
    await card.getByRole("button", { name: "Editar" }).click();
    await page.getByLabel("Título del examen").fill("Otro título");

    page.once("dialog", (d) => d.dismiss());
    await page.getByRole("button", { name: "Cancelar" }).click();
    await expect(page.getByLabel("Título del examen")).toHaveValue("Otro título");

    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Cancelar" }).click();
    await expect(page.getByLabel("Título del examen")).toHaveCount(0);
    await expect(page.getByRole("button", { name: /Crear examen/ }).first()).toBeVisible();
  });

  test("sin cambios, «Cancelar» cierra sin preguntar (FR-137)", async ({ page }) => {
    await openExams(page);
    let asked = false;
    page.on("dialog", (d) => {
      asked = true;
      return d.dismiss();
    });
    const card = page.locator(".ex-card").filter({ hasText: "Diagnóstico 10-1" });
    await card.getByRole("button", { name: "Editar" }).click();
    await page.getByRole("button", { name: "Cancelar" }).click();
    await expect(page.getByLabel("Título del examen")).toHaveCount(0);
    expect(asked).toBe(false);
  });
});

test.describe("Diagnóstico — una sola forma de pasar una pregunta (FR-020e)", () => {
  test("ofrece «No lo sé» y no un «Saltar» que hace lo mismo (FR-020e)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/diagnostic/*", (route) =>
      route.fulfill({
        json: {
          completed: false,
          course_id: "calculo",
          questions: [
            { id: "q1", content: "¿Cuánto es 2 + 2?", topic: "Aritmética", difficulty: 900, options: ["3", "4", "5", "6"] },
            { id: "q2", content: "¿Cuánto es 3 + 3?", topic: "Aritmética", difficulty: 900, options: ["5", "6", "7", "8"] },
          ],
        },
      }),
    );
    await injectAuth(page);
    await page.goto("/student/course/calculo");

    await page.getByRole("button", { name: /Comenzar/ }).click();
    await expect(page.getByRole("button", { name: /No lo sé/ })).toBeVisible();
    await expect(page.getByRole("button", { name: /Saltar/ })).toHaveCount(0);

    await page.getByRole("button", { name: /No lo sé/ }).click();
    await expect(page.locator(".dx-count b")).toHaveText("2");
  });
});
