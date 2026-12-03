/**
 * Spec 009 GB (FR-025, FR-026): the admin writes the institutions, picks the grades and a teacher,
 * reviews the plan (what is created and what already exists) and creates the groups in one step.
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

const row = (name: string, action: "create" | "exists", result?: string) => ({
  institution: name.split(" · ")[0],
  grade: Number(name.split(" · ")[1][0]),
  name,
  course_id: `olimpiada_${name.split(" · ")[1][0]}`,
  action,
  ...(result ? { result, message: null } : {}),
});

test("el admin revisa y crea los grupos de la olimpiada en un paso", async ({ page }) => {
  const calls: Request[] = [];
  await page.route("**/api/admin/groups", (route) => route.fulfill({ json: { groups: [] } }));
  await page.route("**/api/admin/users", (route) =>
    route.fulfill({
      json: {
        users: [
          { id: 2, username: "profesor1", role: "teacher", approved: 1, active: 1, education_level: null, group_name: null },
          { id: 9, username: "pendiente", role: "teacher", approved: 0, active: 1, education_level: null, group_name: null },
        ],
      },
    }),
  );
  await page.route("**/api/admin/teachers/2/groups/batch", (route) => {
    calls.push(route.request());
    const dry = route.request().postDataJSON().dry_run;
    return route.fulfill({
      json: dry
        ? {
            dry_run: true,
            to_create: 1,
            rows: [row("I. E. Los Andes · 6.°", "exists"), row("I. E. Los Andes · 7.°", "create")],
          }
        : {
            dry_run: false,
            created: 1,
            rows: [
              row("I. E. Los Andes · 6.°", "exists", "exists"),
              row("I. E. Los Andes · 7.°", "create", "created"),
            ],
          },
    });
  });
  await injectAuth(page, MOCK_ADMIN);
  await page.goto("/admin/groups");

  await page.getByRole("button", { name: "Crear grupos en bloque" }).click();
  const panel = page.getByRole("region", { name: "Crear grupos en bloque" });
  await expect(panel.getByLabel("Docente dueño de los grupos").locator("option")).toHaveText([
    "—",
    "profesor1",
  ]);
  await panel.getByLabel("Docente dueño de los grupos").selectOption("2");
  await panel.getByLabel("Instituciones (una por línea)").fill("I. E. Los Andes");
  for (const grade of ["8.º", "9.º", "10.º", "11.º"]) await panel.getByLabel(grade).uncheck();
  await panel.getByRole("button", { name: "Revisar" }).click();

  await expect(panel.getByRole("status")).toHaveText("Se crearán 1 de 2 grupos.");
  await expect(panel.getByText("Ya existe", { exact: true })).toBeVisible();
  expect(calls[0].postDataJSON()).toEqual({
    institutions: ["I. E. Los Andes"],
    grades: [6, 7],
    olympiad: true,
    dry_run: true,
  });

  await panel.getByRole("button", { name: "Crear 1 grupo" }).click();
  await expect(panel.getByRole("status")).toHaveText("Se creó 1 grupo.");
  expect(calls[1].postDataJSON().dry_run).toBe(false);
});
