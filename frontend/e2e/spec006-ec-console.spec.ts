import { test, expect } from "./fixtures";
import type { Page } from "@playwright/test";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 EC (FR-133 … FR-135), from the class rehearsal of 2026-12-23: the console says why a
 * student needs attention — stuck on a step, no activity, low accuracy — shows the time of the
 * last answer, marks who is stuck in the group's steps, and asks the server again every minute.
 */

const NOW = new Date("2027-01-18T15:00:00Z");

const row = (user_id: number, name: string, last_answer_at: string | null) => ({
  user_id,
  name,
  education_level: "colegio",
  group_id: 1,
  group_name: "10-1",
  display_rating: last_answer_at ? 1000 : null,
  rank_label: last_answer_at ? "Plata I" : null,
  total_attempts: last_answer_at ? 20 : 0,
  accuracy: 0.5,
  last_activity: last_answer_at ? last_answer_at.slice(0, 10) : null,
  last_answer_at,
});

const FIGURES = {
  n: 4,
  mean: 1000,
  accuracy: 50,
  attempts: 60,
  attention: [6, 7, 8],
  attention_reasons: {
    "6": { reason: "stuck", step: "Grados y radianes" },
    "7": { reason: "inactive", step: null },
    "8": { reason: "low_accuracy", step: null },
  },
  ranking: [],
  histogram: [],
  basis: { kind: "linked_courses" },
};

const DASHBOARD = {
  students: [
    row(5, "Ana", "2027-01-18T14:55:00Z"),
    row(6, "Bea", "2027-01-18T13:30:00Z"),
    row(7, "Caro", null),
    row(8, "Dani", "2027-01-15T14:00:00Z"),
  ],
  groups: [{ group_id: 1, name: "10-1", course_id: "trigonometria", student_count: 4 }],
  summary: { ...FIGURES, groups: { "1": FIGURES } },
};

const GROUP_ROUTE = {
  group_id: 1,
  course_id: "trigonometria",
  total: 3,
  students: [
    { user_id: 5, name: "Ana", done: 2, current: "Arco y sector", stuck: false },
    { user_id: 6, name: "Bea", done: 1, current: "Grados y radianes", stuck: true },
  ],
  steps: [
    { step_id: "T10.A0", unit: "N1", unit_title: "Ángulos", title: "Medir la Tierra", completed: 2, current: 0 },
    { step_id: "T10.A1", unit: "N1", unit_title: "Ángulos", title: "Grados y radianes", completed: 1, current: 1 },
    { step_id: "T10.A2", unit: "N1", unit_title: "Ángulos", title: "Arco y sector", completed: 0, current: 1 },
  ],
};

async function mockConsole(page: Page) {
  const asked: string[] = [];
  await page.clock.install({ time: NOW });
  await page.route("**/api/teacher/**", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
  );
  await page.route("**/api/teacher/metrics*", (route) => route.fulfill({ json: {} }));
  await page.route("**/api/teacher/groups", (route) => route.fulfill({ json: DASHBOARD.groups }));
  await page.route("**/api/teacher/groups/1/route", (route) => {
    asked.push(route.request().url());
    return route.fulfill({ json: GROUP_ROUTE });
  });
  await page.route("**/api/teacher/dashboard*", (route) => {
    asked.push(route.request().url());
    return route.fulfill({ json: DASHBOARD });
  });
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await injectAuth(page, MOCK_TEACHER);
  return asked;
}

test.describe("Consola docente — el ensayo de clase", () => {
  test("cada marca dice por qué y cada fila la hora de la última respuesta (US24-AS1, US24-AS3, FR-134, FR-135)", async ({
    page,
  }) => {
    await mockConsole(page);
    await page.goto("/teacher");

    const line = (name: string) => page.locator(".stu-row").filter({ hasText: name });
    await expect(line("Bea")).toContainText("Trabado en «Grados y radianes»");
    await expect(line("Caro")).toContainText("Sin actividad");
    await expect(line("Dani")).toContainText("Acierto bajo");
    await expect(line("Ana").locator(".flag")).toHaveCount(0);

    await expect(line("Ana")).toContainText("hace 5 min");
    await expect(line("Bea")).toContainText("hoy ");
    await expect(line("Dani")).toContainText("2027-01-15");
  });

  test("el panel se vuelve a pedir cada minuto (US24-AS3, FR-135)", async ({ page }) => {
    const asked = await mockConsole(page);
    await page.goto("/teacher");
    await expect(page.locator(".stu-row").filter({ hasText: "Ana" })).toBeVisible();
    const before = asked.filter((u) => u.includes("/dashboard")).length;

    await page.clock.fastForward(61_000);
    await expect.poll(() => asked.filter((u) => u.includes("/dashboard")).length).toBeGreaterThan(before);
  });

  test("los pasos del grupo marcan a quien está trabado (US24-AS2, FR-133)", async ({ page }) => {
    await mockConsole(page);
    await page.goto("/teacher/groups");
    await page.locator(".grp-card").filter({ hasText: "10-1" }).click();

    const section = page.locator(".gd-section").filter({ hasText: "Pasos del mapa" });
    await expect(section.locator(".gd-route-row").filter({ hasText: "Bea" })).toContainText("Trabado");
    await expect(section.locator(".gd-route-row").filter({ hasText: "Ana" }).locator(".flag")).toHaveCount(0);
  });
});
