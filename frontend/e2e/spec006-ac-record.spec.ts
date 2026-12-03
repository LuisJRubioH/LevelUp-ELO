import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 AC (FR-099, FR-102): the teacher downloads a test's record from its classification;
 * the admin picks any test and downloads its record with the identifications.
 */

const TEMPLATE = {
  id: 1,
  teacher_id: 1,
  course_id: "olimpiada_8",
  title: "Fase 1 · 8.°",
  time_limit_min: 60,
  item_ids: ["a", "b"],
  archived: false,
  created_at: "2026-12-01",
  assigned: true,
  locked: true,
  open_questions: [],
  max_attempts: 2,
  practice: false,
  open_weight: 60,
  draw_count: 0,
  quota: 3,
  tie_rule: "all",
  previous_template_id: null,
};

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
      closed: true,
      unresolved: false,
      rows: [
        { user_id: 11, name: "Ana Torres", grade: 92.5, pending: false, open_score: 50, top_score: 100, previous: null, attempts: 1, rank: 1, status: "qualifies" },
      ],
    },
  ],
};

test("la docente descarga el acta en PDF y en Excel desde la clasificación", async ({ page }) => {
  const asked: string[] = [];
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ status: 200, json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) => route.fulfill({ status: 200, json: [TEMPLATE] }));
  await page.route("**/api/teacher/exam-templates/1/classification", (route) =>
    route.fulfill({ status: 200, json: CLASSIFICATION }),
  );
  await page.route("**/api/teacher/exam-templates/1/record?*", (route) => {
    asked.push(new URL(route.request().url()).search);
    return route.fulfill({ status: 200, body: "%PDF-1.7", contentType: "application/pdf" });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");

  await page.locator(".ex-card").filter({ hasText: "Fase 1 · 8.°" }).getByRole("button", { name: "Clasificación" }).click();
  const record = page.getByRole("dialog", { name: "Clasificación" }).getByLabel("Acta");
  const pdf = page.waitForEvent("download");
  await record.getByRole("button", { name: "Acta PDF" }).click();
  expect((await pdf).suggestedFilename()).toBe("acta-1.pdf");
  const xlsx = page.waitForEvent("download");
  await record.getByRole("button", { name: "Acta Excel" }).click();
  expect((await xlsx).suggestedFilename()).toBe("acta-1.xlsx");
  expect(asked).toEqual(["?format=pdf", "?format=xlsx"]);
});

test("el administrador elige una prueba y descarga su acta", async ({ page }) => {
  const asked: string[] = [];
  await page.route("**/api/admin/exam-templates", (route) =>
    route.fulfill({
      json: {
        templates: [
          { id: 1, title: "Fase 1 · 8.°", course_id: "olimpiada_8", teacher: "profesor1", created_at: "2026-12-01" },
          { id: 2, title: "Fase 2 · 8.°", course_id: "olimpiada_8", teacher: "profesor1", created_at: "2026-12-02" },
        ],
      },
    }),
  );
  await page.route("**/api/admin/exam-templates/2/record?*", (route) => {
    asked.push(new URL(route.request().url()).search);
    return route.fulfill({ status: 200, body: "%PDF-1.7", contentType: "application/pdf" });
  });
  await injectAuth(page, { user_id: 3, username: "admin", role: "admin" as const, education_level: null, grade: null, email: null });
  await page.goto("/admin/records");

  await page.getByLabel("Buscar prueba").fill("fase 2");
  const list = page.getByRole("list", { name: "Pruebas" });
  await expect(list.getByRole("listitem")).toHaveCount(1);
  const download = page.waitForEvent("download");
  await list.getByRole("button", { name: "Acta PDF" }).click();
  expect((await download).suggestedFilename()).toBe("acta-2.pdf");
  expect(asked).toEqual(["?format=pdf"]);
});
