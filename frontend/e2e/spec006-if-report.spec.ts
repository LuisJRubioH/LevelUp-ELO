import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 IF (FR-104 … FR-106): the teacher downloads an institution's report; the observer reads
 * its institution's report by thinking and by question, beside the municipality.
 */

const share = (right: number, total: number) => ({ right, total, pct: total ? Math.round((right / total) * 1000) / 10 : null });

test("la docente elige una institución y descarga su informe", async ({ page }) => {
  const asked: string[] = [];
  await page.route("**/api/teacher/institutions", (route) =>
    route.fulfill({ status: 200, json: { institutions: ["I. E. Los Andes", "I. E. Urabá"] } }),
  );
  await page.route("**/api/teacher/institution-report?*", (route) => {
    asked.push(new URL(route.request().url()).search);
    return route.fulfill({ status: 200, body: "%PDF-1.7", contentType: "application/pdf" });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/export");

  const section = page.getByRole("region", { name: "Informe por institución" });
  await section.getByLabel("Institución").selectOption("I. E. Urabá");
  const download = page.waitForEvent("download");
  await section.getByRole("button", { name: "Informe PDF" }).click();
  expect((await download).suggestedFilename()).toBe("informe.pdf");
  expect(asked).toEqual(["?institution=I.%20E.%20Urab%C3%A1&format=pdf"]);
});

test("el observador lee el informe de su institución junto al del municipio", async ({ page }) => {
  await page.route("**/api/observer/summary", (route) =>
    route.fulfill({
      json: {
        institution: "I. E. Los Andes",
        participation_days: 30,
        groups: [{ id: 7, name: "I. E. Los Andes · 8.°", grade: 8, students: 1 }],
        students: [{ user_id: 11, name: "Ana Torres", grade: "8", group_id: 7, answers: 12, active_days: 3, last_activity: "2026-12-01" }],
        tests: [],
        changes: [],
      },
    }),
  );
  await page.route("**/api/observer/report", (route) =>
    route.fulfill({
      json: {
        institution: "I. E. Los Andes",
        usage_days: 90,
        generated_at: "2026-12-02 10:00 UTC",
        tests: [
          {
            template_id: 1,
            title: "Fase 1 · 8.°",
            assigned: 2,
            presented: 2,
            mean_grade: 50,
            municipal_mean_grade: 45.5,
            qualified: 1,
            by_pensamiento: [
              { pensamiento: "Pensamiento numérico", institution: share(3, 4), municipal: share(5, 10) },
            ],
            by_question: [
              { label: "P1", topic: "Fracciones", pensamiento: "Pensamiento numérico", level: "Bajo", institution: share(2, 2), municipal: share(3, 5) },
            ],
          },
        ],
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

  await expect(page.getByRole("region", { name: "Participación" }).getByRole("row", { name: /Ana Torres/ })).toContainText("3");
  await page.getByRole("button", { name: "Informe" }).click();
  const test1 = page.getByRole("article", { name: "Fase 1 · 8.°" });
  await expect(test1.getByText("nota media (municipio 45.5)")).toBeVisible();
  await expect(test1.getByRole("row", { name: /Pensamiento numérico/ }).first()).toContainText("75 %");
  await expect(test1.getByRole("row", { name: /P1/ })).toContainText("100 %");
  await expect(test1.getByRole("row", { name: /P1/ })).toContainText("60 %");
});
