import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 OR (FR-112 … FR-116): the author adds a colleague as co-organiser of two tests; a
 * co-organiser sees whose test it is, can grade and read it, never edit it, and can leave.
 */

const BASE = {
  teacher_id: 1,
  course_id: "olimpiada_8",
  time_limit_min: 60,
  item_ids: ["a", "b"],
  archived: false,
  created_at: "2026-12-01",
  assigned: true,
  locked: false,
  open_questions: [],
  max_attempts: 1,
  practice: false,
  open_weight: 0,
  draw_count: 0,
  quota: 3,
  tie_rule: "all",
  previous_template_id: null,
};

const PHASE = { ...BASE, id: 1, title: "Fase 1 · 8.°", role: "author", author_name: null };
const FINAL = { ...BASE, id: 2, title: "Final · 8.°", role: "author", author_name: null };

async function mockConsole(page, templates: unknown[]) {
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/exam-templates?*", (route) => route.fulfill({ json: templates }));
}

test("la autora agrega una coorganizadora a dos pruebas y la quita", async ({ page }) => {
  let organizers: { teacher_id: number; name: string; added_at: string }[] = [];
  const added: unknown[] = [];
  const removed: string[] = [];
  await mockConsole(page, [PHASE, FINAL]);
  await page.route("**/api/teacher/colleagues", (route) =>
    route.fulfill({ json: [{ teacher_id: 7, name: "Marta Ríos" }, { teacher_id: 8, name: "Luis Peña" }] }),
  );
  await page.route("**/api/teacher/exam-templates/1/organizers", (route) => route.fulfill({ json: organizers }));
  await page.route("**/api/teacher/exam-templates/organizers", (route) => {
    added.push(route.request().postDataJSON());
    organizers = [{ teacher_id: 7, name: "Marta Ríos", added_at: "2026-12-05 10:00:00" }];
    return route.fulfill({ json: { added: 2 } });
  });
  await page.route("**/api/teacher/exam-templates/1/organizers/7", (route) => {
    removed.push(route.request().method());
    organizers = [];
    return route.fulfill({ status: 204 });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");

  // The author's card carries six actions: they wrap inside the card instead of running under
  // the next card (where a narrower font metric left «Coorganizadores» unclickable).
  const card = page.locator(".ex-card").filter({ hasText: "Fase 1 · 8.°" });
  const cardBox = await card.boundingBox();
  for (const button of await card.locator(".ex-actions button").all()) {
    const box = await button.boundingBox();
    expect(box!.x + box!.width).toBeLessThanOrEqual(cardBox!.x + cardBox!.width);
  }
  await card.getByRole("button", { name: "Coorganizadores" }).click();
  const dialog = page.getByRole("dialog", { name: "Coorganizadores" });
  await expect(dialog.getByText("Solo tú.")).toBeVisible();
  await dialog.getByLabel("Buscar docente").fill("marta");
  await expect(dialog.getByLabel("Docentes").getByRole("checkbox")).toHaveCount(1);
  await dialog.getByLabel("Docentes").getByLabel("Marta Ríos").check();
  await dialog.getByLabel("Otras pruebas").getByLabel("Final · 8.°").check();
  await dialog.getByRole("button", { name: "Agregar" }).click();

  await expect(dialog.getByText("Agregados a esta prueba y a 1 más.")).toBeVisible();
  await expect(dialog.getByLabel("Coorganizadores actuales").getByText("Marta Ríos")).toBeVisible();
  expect(added).toEqual([{ template_ids: [1, 2], teacher_ids: [7] }]);
  await dialog.getByRole("button", { name: "Quitar a Marta Ríos" }).click();
  await expect(dialog.getByText("Solo tú.")).toBeVisible();
  expect(removed).toEqual(["DELETE"]);
});

test("una coorganizadora ve de quién es la prueba, la revisa sin editarla y puede dejarla", async ({ page }) => {
  const left: string[] = [];
  const shared = { ...FINAL, teacher_id: 9, role: "organizer", author_name: "Autora Olimpiada" };
  await mockConsole(page, [shared]);
  await page.route(`**/api/teacher/exam-templates/2/organizers/${MOCK_TEACHER.user_id}`, (route) => {
    left.push(route.request().method());
    return route.fulfill({ status: 204 });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");

  const card = page.locator(".ex-card").filter({ hasText: "Final · 8.°" });
  await expect(card.getByText("Coorganizas · de Autora Olimpiada")).toBeVisible();
  await expect(card.getByRole("button", { name: "Resultados" })).toBeVisible();
  await expect(card.getByRole("button", { name: "Clasificación" })).toBeVisible();
  for (const hidden of ["Editar", "Asignar", "Archivar", "Coorganizadores"]) {
    await expect(card.getByRole("button", { name: hidden, exact: true })).toHaveCount(0);
  }
  page.once("dialog", (d) => d.accept());
  await card.getByRole("button", { name: "Dejar de coorganizar" }).click();
  await expect(page.locator(".ex-card")).toHaveCount(0);
  expect(left).toEqual(["DELETE"]);
});
