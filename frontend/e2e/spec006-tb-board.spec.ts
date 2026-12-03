import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 TB (FR-107 … FR-111): the final's board, projected from the teacher's panel — live by
 * code, then the awards once every grade is decided.
 */

const live = (right: number) => ({
  generated_at: "2027-09-20T15:00:00Z",
  tests: [
    { template_id: 1, title: "Final · 8.°", weights: { multiple_choice: 40, open: 60, open_kinds: ["short", "procedure"] } },
  ],
  institutions: [
    {
      institution: "I. E. Los Andes",
      finalists: [
        { code: "KXP3", template_id: 1, right, answered: right, total: 15, status: "answering" },
        { code: "MAT7", template_id: 1, right: 0, answered: 0, total: 0, status: "not_started" },
      ],
    },
    { institution: "I. E. Urabá", finalists: [{ code: "RVD1", template_id: 1, right: 12, answered: 15, total: 15, status: "submitted" }] },
  ],
});

test("el tablero en vivo muestra a cada finalista por código y se actualiza solo", async ({ page }) => {
  let calls = 0;
  await page.clock.install({ time: new Date("2027-09-20T15:00:00Z") });
  await page.route("**/api/teacher/board/live?*", (route) => {
    calls += 1;
    return route.fulfill({ json: live(calls === 1 ? 3 : 5) });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/board?templates=1");

  await expect(page.getByLabel("Peso de cada tipo de pregunta")).toContainText("opción múltiple 40 %");
  await expect(page.getByLabel("Peso de cada tipo de pregunta")).toContainText("abiertas 60 %");
  const andes = page.getByRole("region", { name: "I. E. Los Andes" });
  await expect(andes.getByRole("listitem").filter({ hasText: "KXP3" })).toContainText("3 aciertos");
  await expect(page.getByRole("region", { name: "I. E. Urabá" })).toContainText("12 aciertos · entregó");

  await page.clock.fastForward(6_000);
  await expect(andes.getByRole("listitem").filter({ hasText: "KXP3" })).toContainText("5 aciertos");
});

test("la premiación espera las notas y luego revela el podio y el premio mayor", async ({ page }) => {
  const asked: string[] = [];
  let ready = false;
  await page.route("**/api/teacher/board/live?*", (route) => route.fulfill({ json: live(3) }));
  await page.route("**/api/teacher/board/awards?*", (route) => {
    asked.push(new URL(route.request().url()).searchParams.get("criterion") ?? "");
    return route.fulfill({
      json: ready
        ? {
            ready: true,
            pending: 0,
            criterion: "standardized",
            grades: [
              {
                template_id: 1,
                title: "Final · 8.°",
                level: 8,
                podium: [
                  { position: 1, name: "Ana Torres", institution: "I. E. Los Andes", grade: 91, tied: false },
                  { position: 2, name: "Eva Mena", institution: "I. E. Urabá", grade: 88, tied: false },
                  { position: 3, name: "Bruno Díaz", institution: "I. E. Los Andes", grade: 80, tied: false },
                ],
              },
            ],
            prize: [{ name: "Ana Torres", institution: "I. E. Los Andes", grade: 91, score: 1.4, title: "Final · 8.°" }],
          }
        : { ready: false, pending: 2, criterion: "standardized", grades: [], prize: [] },
    });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/board?templates=1");

  await page.getByRole("button", { name: "Premiación" }).click();
  await page.getByLabel("Criterio del premio mayor").selectOption("standardized");
  await page.getByRole("button", { name: "Revelar resultados" }).click();
  await expect(page.getByRole("status")).toContainText("Faltan 2 notas por verificar");
  await expect(page.getByText("Ana Torres")).toHaveCount(0);

  ready = true;
  await page.getByRole("button", { name: "Volver a comprobar" }).click();
  const podium = page.getByRole("region", { name: "Final · 8.°" });
  await expect(podium.getByRole("listitem").first()).toContainText("1.er puesto");
  await expect(podium).toContainText("Ana Torres");
  await expect(podium).toContainText("Bruno Díaz");
  await expect(page.getByRole("region", { name: "Premio mayor" })).toContainText("Ana Torres · I. E. Los Andes");
  expect(asked.every((c) => c === "standardized")).toBe(true);
});

test("la docente elige las pruebas de la final y abre el tablero", async ({ page }) => {
  const template = (id: number, title: string, practice = false) => ({
    id, teacher_id: 1, course_id: "olimpiada_8", title, time_limit_min: 120, item_ids: ["a"], archived: false,
    created_at: "2027-09-01", assigned: true, locked: false, open_questions: [], max_attempts: 1, practice,
    open_weight: 60, draw_count: 0, quota: 0, tie_rule: "break", previous_template_id: null,
  });
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) =>
    route.fulfill({ json: [template(1, "Final · 8.°"), template(2, "Final · 9.°"), template(3, "Simulacro", true)] }),
  );
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");

  await page.getByRole("button", { name: /Tablero de la final/ }).click();
  const picker = page.getByRole("region", { name: "Tablero de la final" });
  await expect(picker.getByLabel("Simulacro")).toHaveCount(0);
  await picker.getByLabel("Final · 8.°").check();
  await picker.getByLabel("Final · 9.°").check();
  await expect(picker.getByRole("link", { name: "Abrir tablero" })).toHaveAttribute(
    "href",
    "/teacher/board?templates=1,2",
  );
});
