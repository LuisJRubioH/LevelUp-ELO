import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";
import type { Page } from "@playwright/test";

/**
 * Spec 008 PD (FR-131): the teacher's student panel shows the student's steps of the 10.° and
 * 11.° route — steps done of the total, the step they are on, each step's state by unit and its
 * right answers of all. A course without a route shows no such section.
 */

async function json(page: Page, url: string, body: unknown) {
  await page.route(url, (route) => route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) }));
}

test("el panel del estudiante muestra sus pasos del mapa de 10.° y 11.° (spec 008 FR-131)", async ({ page }) => {
  await page.route("**/api/teacher/**", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
  );
  await json(page, "**/api/teacher/metrics*", {});
  await json(page, "**/api/teacher/dashboard*", {
    students: [
      { user_id: 7, name: "camila", education_level: "colegio", group_id: 2, group_name: "11A", global_elo: 1000, display_rating: 1000, rank_label: "Plata I", overall_status: "rated", total_attempts: 6, accuracy: 0.8, last_activity: "2027-01-18" },
    ],
    groups: [{ group_id: 2, name: "11A", course_id: "precalculo_calculo", student_count: 1 }],
  });
  await page.route("**/api/teacher/student/7/path/**", (route) =>
    route.fulfill({ status: 404, contentType: "application/json", body: JSON.stringify({ detail: "Esta materia no tiene ruta de aprendizaje" }) }),
  );
  await json(page, "**/api/teacher/student/7/route/precalculo_calculo", {
    student_id: 7,
    course_id: "precalculo_calculo",
    done: 2,
    total: 4,
    steps: [
      { step_id: "C11.R0", kind: "lesson", unit: "N1", unit_title: "Números reales", title: "Los números de la recta", answers: 0, correct: 0, state: "completed" },
      { step_id: "C11.R1", kind: "subtopic", unit: "N1", unit_title: "Números reales", title: "Sistemas numéricos", answers: 5, correct: 4, state: "completed" },
      { step_id: "C11.R2", kind: "subtopic", unit: "N1", unit_title: "Números reales", title: "Intervalos", answers: 2, correct: 1, state: "current" },
      { step_id: "C11.L1", kind: "subtopic", unit: "N3", unit_title: "Límites", title: "Continuidad", answers: 0, correct: 0, state: "available" },
    ],
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher");
  await page.getByTitle("Ver perfil").click();

  const section = page.locator(".sd-section").filter({ hasText: "Pasos del mapa" });
  await expect(section.getByRole("heading", { name: "Pasos del mapa · 2 de 4" })).toBeVisible();
  await expect(section.getByText("Va en: Intervalos.", { exact: false })).toBeVisible();
  await expect(section.getByText("Límites")).toBeVisible();
  const rows = section.locator(".sd-route-row");
  await expect(rows).toHaveCount(4);
  await expect(rows.nth(1)).toContainText("Completado");
  await expect(rows.nth(1)).toContainText("4/5");
  await expect(rows.nth(2)).toContainText("En este paso");
  await expect(page.locator(".sd-section").filter({ hasText: "Ruta de aprendizaje" })).toHaveCount(0);
});
