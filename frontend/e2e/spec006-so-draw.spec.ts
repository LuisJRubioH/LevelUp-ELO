import { test, expect } from "./fixtures";
import type { Request } from "@playwright/test";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 SO (FR-074, FR-077): the teacher sets how many questions each attempt draws from the
 * template; the card says it, and the form warns when the bank is under three times the draw.
 */

const ITEMS = Array.from({ length: 6 }, (_, n) => `item-${n}`);
const DRAFT = {
  id: 1,
  teacher_id: 1,
  course_id: "calculo",
  title: "Fase 1 · Grado 8",
  time_limit_min: 60,
  item_ids: ITEMS,
  archived: false,
  created_at: "2026-12-01",
  assigned: false,
  locked: false,
  open_questions: [],
  max_attempts: 2,
  practice: false,
  open_weight: 0,
  draw_count: 3,
};

test("el docente fija cuántas preguntas sortea cada intento", async ({ page }) => {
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
  await expect(card.getByText("Sortea 3 de 6 preguntas")).toBeVisible();
  await card.getByRole("button", { name: "Editar" }).click();

  const draw = page.getByLabel(/Preguntas de opción múltiple por intento/);
  await expect(draw).toHaveValue("3");
  await draw.fill("4");
  await expect(page.getByText(/selecciona al menos 12/)).toBeVisible();
  await page.getByRole("button", { name: "Guardar cambios" }).click();

  await expect.poll(() => patches.length).toBe(1);
  expect(patches[0].postDataJSON()).toMatchObject({ draw_count: 4, max_attempts: 2 });
});
