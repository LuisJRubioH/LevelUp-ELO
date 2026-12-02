/**
 * Spec 006 OB (FR-085 … FR-088): the admin creates a read-only account for an institution's
 * teacher; that account signs in to its own view — participation, test results and the grades
 * changed by hand — and never reaches the teacher console.
 */
import type { Request } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth } from "./helpers/auth";

const MOCK_ADMIN = {
  user_id: 3,
  username: "admin",
  role: "admin" as const,
  education_level: null,
  grade: null,
  email: null,
};

const OBSERVER = {
  user_id: 40,
  username: "obs_andes",
  role: "teacher" as const,
  education_level: null,
  grade: null,
  email: null,
  observer_institution: "I. E. Los Andes",
};

const SUMMARY = {
  institution: "I. E. Los Andes",
  participation_days: 30,
  groups: [{ id: 7, name: "I. E. Los Andes · 8.°", grade: 8, students: 2 }],
  students: [
    { user_id: 11, name: "Ana Torres", grade: "8", group_id: 7, answers: 42, last_activity: "2026-12-01" },
    { user_id: 12, name: "Bruno Díaz", grade: "8", group_id: 7, answers: 0, last_activity: null },
  ],
  tests: [
    {
      template_id: 5,
      title: "Fase 1 — 8.°",
      course_id: "olimpiada_8",
      practice: false,
      max_attempts: 2,
      group_ids: [7],
      taking: 2,
      submitted: 1,
      students: [
        { user_id: 11, name: "Ana Torres", group_id: 7, attempts: 1, grade: 82.5, grade_pending: false, submitted_at: "2026-12-01 10:00:00" },
        { user_id: 12, name: "Bruno Díaz", group_id: 7, attempts: 0, grade: null, grade_pending: false, submitted_at: null },
      ],
    },
  ],
  changes: [
    {
      template_id: 5,
      template_title: "Fase 1 — 8.°",
      student: "Ana Torres",
      question_position: 1,
      kind: "short",
      changed_at: "2026-12-01 11:30:00",
      grade_before: { correct: false },
      grade_after: { correct: true },
      reason: "La mesa aceptó la respuesta equivalente.",
    },
  ],
};

test("el observador entra a su vista: participación, resultados y cambios manuales", async ({ page }) => {
  await page.route("**/api/observer/summary", (route) => route.fulfill({ json: SUMMARY }));
  await injectAuth(page, OBSERVER);

  await page.goto("/teacher");

  await expect(page).toHaveURL("/observer");
  await expect(page.getByRole("heading", { name: "I. E. Los Andes" })).toBeVisible();
  const participation = page.getByRole("region", { name: "Participación" });
  await expect(participation.getByRole("row", { name: /Ana Torres/ })).toContainText("42");
  await expect(participation.getByRole("row", { name: /Bruno Díaz/ })).toContainText("sin actividad");

  await page.getByRole("button", { name: "Resultados de las pruebas" }).click();
  const tests = page.getByRole("region", { name: "Resultados de las pruebas" });
  await expect(tests.getByText("1 de 2 presentaron")).toBeVisible();
  await expect(tests.getByRole("row", { name: /Ana Torres/ })).toContainText("82.5");
  await expect(tests.getByRole("row", { name: /Bruno Díaz/ })).toContainText("sin presentar");

  await page.getByRole("button", { name: /Cambios manuales/ }).click();
  const changes = page.getByRole("region", { name: "Cambios manuales" });
  await expect(changes).toContainText("Ana Torres · Fase 1 — 8.° · pregunta abierta 1");
  await expect(changes).toContainText("incorrecta → correcta");
  await expect(changes).toContainText("La mesa aceptó la respuesta equivalente.");

  await expect(page.getByRole("link", { name: /Exportar/ })).toHaveCount(0);
  await expect(page.getByRole("link", { name: /Mi institución/ })).toBeVisible();
});

test("el admin crea un observador de una institución y ve su contraseña temporal", async ({ page }) => {
  const calls: Request[] = [];
  await page.route("**/api/admin/users", (route) =>
    route.fulfill({
      json: {
        users: [
          { id: 2, username: "profesor1", role: "teacher", approved: 1, active: 1, education_level: null, group_name: null },
          {
            id: 40,
            username: "obs_andes",
            role: "teacher",
            approved: 1,
            active: 1,
            education_level: null,
            group_name: null,
            observer_institution: "I. E. Los Andes",
          },
        ],
      },
    }),
  );
  await page.route("**/api/admin/teachers/pending", (route) => route.fulfill({ json: { teachers: [] } }));
  await page.route("**/api/admin/groups", (route) => route.fulfill({ json: { groups: [] } }));
  await page.route("**/api/admin/observers", (route) => {
    calls.push(route.request());
    return route.fulfill({
      status: 201,
      json: { user_id: 41, username: "obs_turbo", institution: "I. E. Turbo", temporary_password: "Tmp-1234-abcd" },
    });
  });
  await injectAuth(page, MOCK_ADMIN);
  await page.goto("/admin");

  await expect(page.getByText("observador · I. E. Los Andes")).toBeVisible();
  const form = page.getByRole("form", { name: "Crear observador (solo lectura)" });
  await form.getByLabel("Usuario del observador").fill("obs_turbo");
  await form.getByLabel("Institución que observa").fill("I. E. Turbo");
  await form.getByRole("button", { name: "Crear observador" }).click();

  await expect(page.getByTestId("temporary-password")).toContainText("Tmp-1234-abcd");
  expect(calls[0].postDataJSON()).toEqual({ username: "obs_turbo", institution: "I. E. Turbo" });
});
