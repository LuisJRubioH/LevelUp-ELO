import { test, expect } from "./fixtures";
import type { Request } from "@playwright/test";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 IN (FR-068, FR-071, FR-072): the teacher sets a template's attempts, its practice mark
 * and the weight of its open questions; the student sees how many attempts are left and which
 * tests are practice tests.
 */

const DRAFT = {
  id: 1,
  teacher_id: 1,
  course_id: "calculo",
  title: "Fase 1 · Grado 8",
  time_limit_min: 60,
  item_ids: ["a"],
  archived: false,
  created_at: "2026-12-01",
  assigned: false,
  locked: false,
  open_questions: [],
  max_attempts: 1,
  practice: false,
  open_weight: 0,
};

test.describe("Exámenes — intentos y simulacros", () => {
  test("el docente fija los intentos y el peso de las abiertas", async ({ page }) => {
    const patches: Request[] = [];
    await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
    await page.route("**/api/teacher/courses", (route) =>
      route.fulfill({ status: 200, json: [{ id: "calculo", name: "Cálculo", block: "Universidad" }] }),
    );
    await page.route("**/api/teacher/exam-templates?*", (route) =>
      route.fulfill({ status: 200, json: [DRAFT] }),
    );
    await page.route("**/api/teacher/exam-templates/1", (route) => {
      patches.push(route.request());
      return route.fulfill({ status: 200, json: DRAFT });
    });
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/exams");

    const card = page.locator(".ex-card").filter({ hasText: "Fase 1 · Grado 8" });
    await expect(card.getByText("1 intento", { exact: true })).toBeVisible();
    await card.getByRole("button", { name: "Editar" }).click();
    await page.getByLabel("Intentos por estudiante").selectOption("2");
    await page.getByLabel(/Peso de las preguntas abiertas/).fill("60");
    await page.getByRole("button", { name: "Guardar cambios" }).click();

    await expect.poll(() => patches.length).toBe(1);
    expect(patches[0].postDataJSON()).toMatchObject({
      max_attempts: 2,
      practice: false,
      open_weight: 60,
    });
  });

  test("el estudiante ve los intentos que le quedan y los simulacros", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await page.route("**/api/student/exam/pending", (route) =>
      route.fulfill({
        status: 200,
        json: [
          {
            template_id: 1,
            title: "Fase 1 · Grado 8",
            course_id: "calculo",
            course_name: "Cálculo Diferencial",
            time_limit_min: 60,
            max_attempts: 2,
            attempts_left: 1,
            practice: false,
          },
          {
            template_id: 2,
            title: "Simulacro fase 1",
            course_id: "calculo",
            course_name: "Cálculo Diferencial",
            time_limit_min: 20,
            max_attempts: 0,
            attempts_left: null,
            practice: true,
          },
        ],
      }),
    );
    await page.goto("/student/exam");

    const assigned = page.getByRole("region", { name: "Exámenes asignados" });
    await expect(assigned.getByText(/te queda 1 intento/)).toBeVisible();
    await expect(assigned.getByText(/Simulacro: no cuenta para la clasificación/)).toBeVisible();
  });
});
