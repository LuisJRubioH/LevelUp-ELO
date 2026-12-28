import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 CO (FR-082, FR-083): the procedure question shows the code the student writes on the
 * sheet; the teacher's queue warns when two answers carry the same photo.
 */

test("el estudiante ve el código que escribe en su hoja", async ({ page }) => {
  await mockStudentApi(page);
  await injectAuth(page);
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/student/exam/templates*", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/student/exam/start", (route) =>
    route.fulfill({
      status: 200,
      json: {
        session_id: "s-co",
        items: [
          {
            id: "co-uno",
            content: "Pregunta uno",
            difficulty: 900,
            topic: "Límites",
            options: ["A", "B"],
            image_url: null,
            tags: [],
          },
        ],
        n_questions: 1,
        time_limit_seconds: 900,
        course_id: "calculo",
        open_questions: [
          {
            id: 72,
            statement: "Demuestra que la suma de dos pares es par.",
            kind: "procedure",
            has_photo: false,
            code: "R-000072",
          },
        ],
      },
    }),
  );

  await page.goto("/student/exam?course=calculo&n=1&t=15");
  await page.getByRole("button", { name: "A", exact: true }).click();
  await page.getByRole("button", { name: "Siguiente", exact: true }).click();

  await expect(page.getByText("Escribe en tu hoja este código")).toBeVisible();
  await expect(page.getByLabel("Código para tu hoja: R-000072")).toHaveText("R-000072");
});

test("el docente ve cuando dos respuestas traen la misma foto", async ({ page }) => {
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ status: 200, json: [{ id: "calculo", name: "Cálculo", block: "Universidad" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) =>
    route.fulfill({
      status: 200,
      json: [
        {
          id: 1,
          teacher_id: 1,
          course_id: "calculo",
          title: "Fase 1 · Grado 8",
          time_limit_min: 60,
          item_ids: ["a"],
          archived: false,
          created_at: "2026-12-02",
          assigned: true,
          locked: true,
          open_questions: [
            { kind: "procedure", statement: "Demuestra…", accepted_answers: [], reference_solution: "x" },
          ],
        },
      ],
    }),
  );
  await page.route("**/api/teacher/exam-templates/1/open-answers", (route) =>
    route.fulfill({
      status: 200,
      json: [
        {
          id: 8,
          code: "R-000008",
          question_id: 1,
          position: 0,
          kind: "procedure",
          statement: "Demuestra…",
          accepted_answers: [],
          reference_solution: "x",
          answer_text: "",
          has_photo: false,
          same_photo_as: ["R-000011"],
          auto_correct: null,
          ai_status: "no_key",
          ai_levels: null,
          ai_feedback: null,
          grade: null,
          manual: false,
          changes: [],
        },
      ],
    }),
  );
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");
  await page
    .locator(".ex-card")
    .filter({ hasText: "Fase 1 · Grado 8" })
    .getByRole("button", { name: "Revisar abiertas" })
    .click();

  const card = page.getByRole("article", { name: "Respuesta R-000008" });
  await expect(card.getByRole("alert")).toContainText("Misma foto que R-000011");
});
