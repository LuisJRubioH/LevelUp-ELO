import { test, expect } from "./fixtures";
import type { Request } from "@playwright/test";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 AB3 (FR-065, FR-066): the template's teacher reviews its open answers by code — a short
 * answer with its automatic grade, a procedure with its photo and the AI's proposal — and every
 * grade they set carries a reason; the student sees that a grade was set by hand, when and why.
 */

const TEMPLATE = {
  id: 1,
  teacher_id: 1,
  course_id: "calculo",
  title: "Fase 1 · Grado 8",
  time_limit_min: 60,
  item_ids: ["a"],
  archived: false,
  created_at: "2026-11-26",
  assigned: true,
  locked: true,
  open_questions: [
    { kind: "short", statement: "¿Cuánto es 10 ÷ 4?", accepted_answers: ["5/2"], reference_solution: "" },
    { kind: "procedure", statement: "Demuestra que la suma de dos pares es par.", accepted_answers: [], reference_solution: "2a + 2b = 2(a + b)" },
  ],
};
const LEVELS = { comprension: 3, estrategia: 2, ejecucion: 2, justificacion: 1 };
const ANSWERS = [
  {
    id: 7,
    code: "R-000007",
    kind: "short",
    statement: "¿Cuánto es 10 ÷ 4?",
    accepted_answers: ["5/2"],
    reference_solution: "",
    answer_text: "2,5",
    auto_correct: true,
    has_photo: false,
    ai_status: "auto",
    ai_levels: null,
    ai_feedback: null,
    grade: { correct: true },
    manual: false,
    changes: [],
  },
  {
    id: 8,
    code: "R-000008",
    kind: "procedure",
    statement: "Demuestra que la suma de dos pares es par.",
    accepted_answers: [],
    reference_solution: "2a + 2b = 2(a + b)",
    answer_text: "",
    auto_correct: null,
    has_photo: true,
    ai_status: "proposed",
    ai_levels: LEVELS,
    ai_feedback: "Plantea bien la suma.",
    grade: null,
    manual: false,
    changes: [],
  },
];
// A 1×1 PNG.
const PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==",
  "base64",
);

test.describe("Preguntas abiertas — revisión docente", () => {
  test("cada respuesta aparece por su código y la calificación pide un motivo", async ({ page }) => {
    const grades: Request[] = [];
    await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
    await page.route("**/api/teacher/courses", (route) =>
      route.fulfill({ status: 200, json: [{ id: "calculo", name: "Cálculo", block: "Universidad" }] }),
    );
    await page.route("**/api/teacher/exam-templates?*", (route) =>
      route.fulfill({ status: 200, json: [TEMPLATE] }),
    );
    await page.route("**/api/teacher/exam-templates/1/open-answers", (route) =>
      route.fulfill({ status: 200, json: ANSWERS }),
    );
    await page.route("**/api/teacher/open-answers/8/photo", (route) =>
      route.fulfill({ status: 200, contentType: "image/png", body: PNG }),
    );
    await page.route("**/api/teacher/open-answers/8/grade", (route) => {
      grades.push(route.request());
      return route.fulfill({ status: 200, json: { ok: true } });
    });
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/exams");

    await page
      .locator(".ex-card")
      .filter({ hasText: "Fase 1 · Grado 8" })
      .getByRole("button", { name: "Revisar abiertas" })
      .click();
    const drawer = page.getByRole("dialog", { name: "Revisión de preguntas abiertas" });
    await expect(drawer.getByText("1 pendiente")).toBeVisible();

    const short = drawer.getByRole("article", { name: "Respuesta R-000007" });
    await expect(short.getByText("2,5")).toBeVisible();
    await expect(short.getByText("correcta · automática")).toBeVisible();

    const proc = drawer.getByRole("article", { name: "Respuesta R-000008" });
    await expect(proc.getByRole("img", { name: "Foto del procedimiento" })).toBeVisible();
    await expect(proc.getByText(/Propuesta de la IA: 8\/12 — Plantea bien la suma\./)).toBeVisible();

    await proc.getByLabel("Justificación de R-000008").selectOption("3");
    await proc.getByRole("button", { name: "Guardar calificación de R-000008" }).click();
    await expect(proc.getByRole("alert")).toContainText("Escribe el motivo");
    expect(grades).toHaveLength(0);

    await proc
      .getByLabel(/Motivo de la calificación de R-000008/)
      .fill("La justificación está completa en la foto.");
    await proc.getByRole("button", { name: "Guardar calificación de R-000008" }).click();
    await expect.poll(() => grades.length).toBe(1);
    expect(grades[0].method()).toBe("PUT");
    expect(grades[0].postDataJSON()).toEqual({
      grade: { ...LEVELS, justificacion: 3 },
      reason: "La justificación está completa en la foto.",
    });
  });
});

test.describe("Preguntas abiertas — lo que ve el estudiante", () => {
  test("ve su calificación y cuándo y por qué se cambió a mano", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await page.route("**/api/student/exam/pending", (route) => route.fulfill({ status: 200, json: [] }));
    await page.route("**/api/student/exam/open-results", (route) =>
      route.fulfill({
        status: 200,
        json: [
          {
            template_id: 1,
            title: "Fase 1 · Grado 8",
            questions: [
              {
                position: 0,
                kind: "short",
                statement: "¿Cuánto es 10 ÷ 4?",
                answer_text: "2.50",
                has_photo: false,
                status: "decided",
                grade: { correct: true },
                points: 1,
                max: 1,
                manual: true,
                changes: [
                  { changed_at: "2026-11-30T15:20:00", reason: "2.50 es el mismo valor que 5/2." },
                ],
              },
              {
                position: 1,
                kind: "procedure",
                statement: "Demuestra que la suma de dos pares es par.",
                answer_text: "",
                has_photo: true,
                status: "pending",
                grade: null,
                points: null,
                max: 12,
                manual: false,
                changes: [],
              },
            ],
          },
        ],
      }),
    );
    await page.goto("/student/exam");

    const review = page.getByRole("region", { name: "Tus preguntas abiertas" });
    await expect(review.getByText("Fase 1 · Grado 8")).toBeVisible();
    await expect(review.getByText("Tu respuesta: 2.50")).toBeVisible();
    await expect(review.getByText("Correcta", { exact: true })).toBeVisible();
    await expect(review.getByText("Calificada a mano por una docente")).toBeVisible();
    await expect(
      review.getByText("2026-11-30 15:20 · 2.50 es el mismo valor que 5/2."),
    ).toBeVisible();
    await expect(review.getByText("En revisión")).toBeVisible();
  });
});
