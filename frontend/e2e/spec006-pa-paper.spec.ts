import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 PA (FR-117 … FR-121): the final's sheets on paper. The organiser prepares one sheet per
 * finalist and prints them — code, lettered options, each procedure on its own page with only its
 * code — then captures a sheet after the test and corrects a typing mistake with a reason.
 */

const FINAL = {
  id: 9,
  teacher_id: 1,
  course_id: "olimpiada_8",
  title: "Final · 8.°",
  time_limit_min: 120,
  item_ids: ["a", "b"],
  archived: false,
  created_at: "2026-12-01",
  assigned: true,
  locked: true,
  open_questions: [],
  max_attempts: 1,
  practice: false,
  open_weight: 60,
  draw_count: 0,
  quota: 3,
  tie_rule: "break",
  previous_template_id: null,
  role: "author",
  author_name: null,
};

const SHEET = {
  session_id: "s-ana",
  user_id: 11,
  name: "Ana Ruiz",
  institution: "I. E. Los Andes",
  code: "KMT4",
  captured: false,
  items: [
    { number: 1, item_id: "a", content: "¿Cuánto es $2+3$?", image_url: null, options: ["4", "5", "6", "7"] },
    { number: 2, item_id: "b", content: "¿Cuánto es $3\\cdot 3$?", image_url: null, options: ["6", "9", "12"] },
  ],
  short_questions: [{ id: 31, statement: "¿Cuánto es 10 ÷ 4?" }],
  procedures: [{ id: 32, statement: "Demuestra que 2a + 2b es par.", code: "R-000045", has_photo: false }],
};

function overview(state: "available" | "sheet" | "done", captured = false) {
  return {
    template_id: 9,
    title: FINAL.title,
    time_limit_min: 120,
    finalists: [
      {
        user_id: 11,
        name: "Ana Ruiz",
        institution: "I. E. Los Andes",
        code: "KMT4",
        state,
        attempts_used: captured ? 1 : 0,
        sheets:
          state === "available"
            ? []
            : [
                {
                  session_id: "s-ana",
                  captured,
                  printed_at: "2026-12-05 09:00:00",
                  log: captured ? [{ kind: "capture", by: "Marta Ríos", at: "2026-12-05 12:00:00", reason: null }] : [],
                },
              ],
      },
      { user_id: 12, name: "Bruno Gil", institution: "I. E. Urabá", code: "PXA7", state: "done", attempts_used: 1, sheets: [] },
    ],
  };
}

async function mockConsole(page) {
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) => route.fulfill({ json: [FINAL] }));
}

test("prepara la hoja de una finalista y la imprime con su código y sus opciones con letra", async ({ page }) => {
  let prepared: unknown = null;
  let state: "available" | "sheet" = "available";
  await mockConsole(page);
  await page.route("**/api/teacher/exam-templates/9/paper", (route) => route.fulfill({ json: overview(state) }));
  await page.route("**/api/teacher/exam-templates/9/paper/sheets", (route) => {
    prepared = route.request().postDataJSON();
    state = "sheet";
    return route.fulfill({ json: { sheets: [{ user_id: 11, session_id: "s-ana", made: "new" }], refused: [] } });
  });
  await page.route("**/api/teacher/exam-templates/9/paper/print?*", (route) =>
    route.fulfill({ json: { template_id: 9, title: FINAL.title, time_limit_min: 120, sheets: [SHEET] } }),
  );
  await injectAuth(page, MOCK_TEACHER);
  // The sheets open in a tab of their own: record where, then follow it in this page.
  await page.addInitScript(() => {
    (window as unknown as { opened: string[] }).opened = [];
    window.open = ((url: string) => {
      (window as unknown as { opened: string[] }).opened.push(url);
      return null;
    }) as typeof window.open;
  });
  await page.goto("/teacher/exams");

  await page.locator(".ex-card").filter({ hasText: FINAL.title }).getByRole("button", { name: "Hojas en papel" }).click();
  const drawer = page.getByRole("dialog", { name: "Hojas en papel" });
  await expect(drawer.getByText("Presentada")).toBeVisible();
  await expect(drawer.getByLabel("Elegir a Bruno Gil")).toHaveCount(0);
  await drawer.getByLabel("Elegir a Ana Ruiz").check();
  await drawer.getByRole("button", { name: /Preparar e imprimir 1 hoja/ }).click();

  await expect(drawer.getByText("1 hoja lista.")).toBeVisible();
  expect(prepared).toEqual({ student_ids: [11] });
  await expect(drawer.getByText("Hoja por digitar")).toBeVisible();
  const opened = await page.evaluate(() => (window as unknown as { opened: string[] }).opened);
  expect(opened).toEqual(["/teacher/paper-print?template=9&sessions=s-ana"]);
  await page.goto(opened[0]);
  const sheet = page.getByRole("article", { name: "Hoja de Ana Ruiz" });
  await expect(sheet.getByLabel("Código del finalista")).toContainText("KMT4");
  await expect(sheet.locator(".pp-item").first().locator(".pp-letter")).toHaveText(["A", "B", "C", "D"]);
  const procedure = sheet.getByLabel("Procedimiento R-000045");
  await expect(procedure.getByText("No escribas tu nombre.")).toBeVisible();
  await expect(procedure).not.toContainText("Ana Ruiz");
});

test("digita la hoja con un procedimiento en blanco y luego corrige una letra con su motivo", async ({ page }) => {
  let captured = false;
  const sent: { capture?: unknown; correction?: unknown } = {};
  await mockConsole(page);
  await page.route("**/api/teacher/exam-templates/9/paper", (route) =>
    route.fulfill({ json: overview(captured ? "done" : "sheet", captured) }),
  );
  await page.route("**/api/teacher/paper-sheets/s-ana", (route) =>
    route.fulfill({
      json: {
        ...SHEET,
        captured,
        title: FINAL.title,
        prefill: captured
          ? { items: { a: "5", b: null }, open: { "31": "5/2" } }
          : { items: {}, open: {} },
        prefill_source: captured ? "capture" : null,
      },
    }),
  );
  await page.route("**/api/teacher/paper-sheets/s-ana/capture", (route) => {
    sent.capture = route.request().postDataJSON();
    captured = true;
    return route.fulfill({ json: { correct_count: 1, total_questions: 2, score_pct: 50, open_pending: 0 } });
  });
  await page.route("**/api/teacher/paper-sheets/s-ana/correction", (route) => {
    sent.correction = route.request().postDataJSON();
    return route.fulfill({ json: { correct_count: 2, total_questions: 2, score_pct: 100 } });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");
  await page.locator(".ex-card").filter({ hasText: FINAL.title }).getByRole("button", { name: "Hojas en papel" }).click();
  const drawer = page.getByRole("dialog", { name: "Hojas en papel" });

  await drawer.getByRole("button", { name: "Digitar" }).click();
  const form = drawer.getByLabel("Digitar hoja");
  await expect(form.getByRole("button", { name: "Revisar" })).toBeDisabled();
  await form.getByLabel("1 B").check({ force: true });
  await form.getByLabel("Respuesta corta 1").fill("5/2");
  await form.getByLabel("R-000045 en blanco").check();
  await form.getByRole("button", { name: "Revisar" }).click();
  const review = form.getByLabel("Revisión");
  await expect(review.locator("li")).toHaveText(["1B", "2—"]);
  await expect(review.getByText("R-000045: en blanco")).toBeVisible();
  await review.getByRole("button", { name: "Guardar hoja" }).click();

  await expect(drawer.getByText("Ana Ruiz: 1 de 2 de opción múltiple (digitada).")).toBeVisible();
  expect(sent.capture).toEqual({
    answers: [
      { item_id: "a", selected_option: "5" },
      { item_id: "b", selected_option: null },
    ],
    open_answers: [{ question_id: 31, text: "5/2" }],
    blank_procedures: [32],
  });
  await expect(drawer.getByText(/Digitada por Marta Ríos/)).toBeVisible();

  await drawer.getByRole("button", { name: "Corregir" }).click();
  const fix = drawer.getByLabel("Corregir hoja");
  await expect(fix.getByLabel("1 B")).toBeChecked();
  await fix.getByLabel("2 B").check({ force: true });
  await expect(fix.getByRole("button", { name: "Revisar" })).toBeDisabled();
  await fix.getByLabel("Motivo de la corrección").fill("La 2 se digitó en blanco");
  await fix.getByRole("button", { name: "Revisar" }).click();
  await fix.getByRole("button", { name: "Guardar corrección" }).click();

  await expect(drawer.getByText("Ana Ruiz: 2 de 2 de opción múltiple (corregida).")).toBeVisible();
  expect(sent.correction).toEqual({
    answers: [
      { item_id: "a", selected_option: "5" },
      { item_id: "b", selected_option: "9" },
    ],
    open_answers: [{ question_id: 31, text: "5/2" }],
    reason: "La 2 se digitó en blanco",
  });
});
