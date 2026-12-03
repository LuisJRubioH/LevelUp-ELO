import { test, expect } from "./fixtures";
import type { Request } from "@playwright/test";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 CL (FR-092 … FR-097): the teacher sets each phase's quota, tie rule and previous
 * phase, and reads the classification per institution and grade; the observer sees where each of
 * its students stands.
 */

const base = {
  teacher_id: 1,
  course_id: "olimpiada_8",
  time_limit_min: 60,
  item_ids: ["a", "b", "c"],
  archived: false,
  created_at: "2026-12-01",
  assigned: true,
  locked: true,
  open_questions: [],
  max_attempts: 2,
  practice: false,
  open_weight: 60,
  draw_count: 0,
};
const PHASE1 = { ...base, id: 1, title: "Fase 1 · 8.°", quota: 3, tie_rule: "all", previous_template_id: null };
const PHASE2 = { ...base, id: 2, title: "Fase 2 · 8.°", quota: 0, tie_rule: "all", previous_template_id: null };

const row = (user_id: number, name: string, grade: number | null, rank: number | null, status: string) => ({
  user_id,
  name,
  grade,
  pending: false,
  open_score: grade === null ? null : 50,
  top_score: grade === null ? null : 100,
  previous: null,
  attempts: grade === null ? 0 : 1,
  rank,
  status,
});

const CLASSIFICATION = {
  template_id: 1,
  title: "Fase 1 · 8.°",
  practice: false,
  quota: 3,
  tie_rule: "all",
  previous_template_id: null,
  blocks: [
    {
      institution: "I. E. Los Andes",
      level: 8,
      closed: false,
      unresolved: false,
      rows: [
        row(11, "Ana Torres", 92.5, 1, "qualifies"),
        row(12, "Bruno Díaz", 80, 2, "qualifies"),
        row(13, "Carla Ruiz", 41, 4, "out"),
        row(14, "Diego Mora", null, null, "absent"),
      ],
    },
  ],
};

test("el docente fija el cupo y la fase anterior y lee la clasificación", async ({ page }) => {
  const patches: Request[] = [];
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ status: 200, json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) =>
    route.fulfill({ status: 200, json: [PHASE1, PHASE2] }),
  );
  await page.route("**/api/teacher/exam-templates/2", (route) => {
    patches.push(route.request());
    return route.fulfill({ status: 200, json: PHASE2 });
  });
  await page.route("**/api/teacher/exam-templates/1/classification", (route) =>
    route.fulfill({ status: 200, json: CLASSIFICATION }),
  );
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");

  const phase2 = page.locator(".ex-card").filter({ hasText: "Fase 2 · 8.°" });
  await phase2.getByRole("button", { name: "Editar" }).click();
  const rules = page.getByRole("group", { name: "Clasificación" });
  await rules.getByLabel(/Clasifican por institución y grado/).fill("1");
  await rules.getByLabel("Empate en el último cupo").selectOption("break");
  await rules.getByLabel(/Fase anterior/).selectOption({ label: "Fase 1 · 8.°" });
  await page.getByRole("button", { name: "Guardar cambios" }).click();
  await expect.poll(() => patches.length).toBe(1);
  expect(patches[0].postDataJSON()).toMatchObject({
    quota: 1,
    tie_rule: "break",
    previous_template_id: 1,
  });

  const phase1 = page.locator(".ex-card").filter({ hasText: "Fase 1 · 8.°" });
  await phase1.getByRole("button", { name: "Clasificación" }).click();
  const drawer = page.getByRole("dialog", { name: "Clasificación" });
  await expect(drawer.getByText("Clasifican 3 por institución y grado.")).toBeVisible();
  const block = drawer.getByRole("region", { name: "I. E. Los Andes · 8.°" });
  await expect(block.getByText(/Provisional/)).toBeVisible();
  await expect(block.getByRole("row", { name: /Ana Torres/ })).toContainText("Clasifica");
  await expect(block.getByRole("row", { name: /Carla Ruiz/ })).toContainText("No clasifica");
  await expect(block.getByRole("row", { name: /Diego Mora/ })).toContainText("No presentó");
});

test("el observador ve dónde queda cada estudiante en la clasificación", async ({ page }) => {
  await page.route("**/api/observer/summary", (route) =>
    route.fulfill({
      json: {
        institution: "I. E. Los Andes",
        participation_days: 30,
        groups: [{ id: 7, name: "I. E. Los Andes · 8.°", grade: 8, students: 2 }],
        students: [],
        tests: [
          {
            template_id: 1,
            title: "Fase 1 · 8.°",
            course_id: "olimpiada_8",
            practice: false,
            max_attempts: 2,
            group_ids: [7],
            taking: 2,
            submitted: 2,
            students: [
              { user_id: 11, name: "Ana Torres", group_id: 7, attempts: 1, grade: 92.5, grade_pending: false, submitted_at: "2026-12-01" },
              { user_id: 13, name: "Carla Ruiz", group_id: 7, attempts: 1, grade: 41, grade_pending: false, submitted_at: "2026-12-01" },
            ],
            quota: 3,
            classification: CLASSIFICATION.blocks,
          },
        ],
        changes: [],
      },
    }),
  );
  await injectAuth(page, {
    user_id: 40,
    username: "obs_andes",
    role: "teacher" as const,
    education_level: null,
    grade: null,
    email: null,
    observer_institution: "I. E. Los Andes",
  } as typeof MOCK_TEACHER);
  await page.goto("/observer");

  await page.getByRole("button", { name: "Resultados de las pruebas" }).click();
  const tests = page.getByRole("region", { name: "Resultados de las pruebas" });
  await expect(tests.getByRole("row", { name: /Ana Torres/ })).toContainText("Clasifica (provisional)");
  await expect(tests.getByRole("row", { name: /Carla Ruiz/ })).toContainText("No clasifica (provisional)");
});
