/**
 * Spec 009 EA (FR-028 … FR-030): at the olympiad's close the admin ticks the other institutions,
 * writes the last day, reviews how many accounts take it per institution and applies it in one step
 * with the preview's digest.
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

const ANDES = {
  institution: "I. E. Los Andes",
  students: 40,
  observers: 1,
  test_users: 2,
  change: 39,
  kept: 2,
};

test("el admin pone el último día a las cuentas de otras instituciones en un paso", async ({
  page,
}) => {
  const calls: Request[] = [];
  await page.route("**/api/admin/groups", (route) => route.fulfill({ json: { groups: [] } }));
  await page.route("**/api/admin/institutions", (route) =>
    route.fulfill({
      json: {
        institutions: [
          { institution: "Colegio Organizador", groups: 6 },
          { institution: "I. E. Los Andes", groups: 6 },
        ],
      },
    }),
  );
  await page.route("**/api/admin/access-until/batch", (route) => {
    calls.push(route.request());
    const dry = route.request().postDataJSON().dry_run;
    return route.fulfill({
      json: {
        dry_run: dry,
        access_until: "2027-11-30",
        institutions: [ANDES],
        change: 39,
        kept: 2,
        digest: "0123456789abcdef",
        ...(dry ? {} : { changed: 39 }),
      },
    });
  });
  await injectAuth(page, MOCK_ADMIN);
  await page.goto("/admin/groups");

  await page.getByRole("button", { name: "Fin del acceso por institución" }).click();
  const panel = page.getByRole("region", { name: "Fin del acceso por institución" });
  await expect(panel.getByRole("checkbox", { name: /Colegio Organizador/ })).not.toBeChecked();

  await panel.getByRole("button", { name: "Revisar" }).click();
  await expect(panel.getByRole("alert")).toHaveText(
    "Marca al menos una institución y escribe el último día.",
  );
  expect(calls).toHaveLength(0);

  await panel.getByRole("checkbox", { name: /I\. E\. Los Andes/ }).check();
  await panel.getByLabel("Último día de acceso (incluido, hora de Colombia)").fill("2027-11-30");
  await panel.getByRole("button", { name: "Revisar" }).click();

  await expect(panel.getByRole("status")).toHaveText(
    "Tomarán el 2027-11-30: 39 cuentas. Conservan un día anterior: 2.",
  );
  await expect(panel.getByRole("row", { name: /I\. E\. Los Andes/ })).toContainText("40");
  expect(calls[0].postDataJSON()).toEqual({
    institutions: ["I. E. Los Andes"],
    access_until: "2027-11-30",
    include_observers: true,
    dry_run: true,
  });

  await panel.getByRole("button", { name: "Poner el último día a 39 cuentas" }).click();
  await expect(panel.getByRole("status")).toHaveText("Listo: 39 cuentas terminan el 2027-11-30.");
  expect(calls[1].postDataJSON()).toEqual({
    institutions: ["I. E. Los Andes"],
    access_until: "2027-11-30",
    include_observers: true,
    dry_run: false,
    digest: "0123456789abcdef",
  });
  await expect(panel.getByRole("button", { name: /Poner el último día/ })).toHaveCount(0);
});
