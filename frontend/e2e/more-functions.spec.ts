import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * The rest of the screens' working parts before class (the team's teacher, 2026-12-26: «ataquemos
 * el funcionamiento»), without touching their look. Spec 001 UG (FR-053, FR-054): the courses
 * screen names a course by its name and only the pressed button waits; the feedback screen's
 * error carries its retry. Spec 004 UG (FR-101, FR-102): no «Recordarme» that did nothing; the new
 * password says its rule first and can be shown. Spec 007 UG (FR-086): the League picks the only
 * subject and its label is tied to its list. The API is mocked.
 */

test.describe("Materias (spec 001 FR-053)", () => {
  test("el código activado nombra la materia por su nombre (FR-053)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/enroll-by-code", (route) =>
      route.fulfill({ status: 201, json: { message: "ok", course_id: "calculo" } }),
    );
    await injectAuth(page);
    await page.goto("/student/courses");
    await page.getByRole("button", { name: "Código", exact: true }).click();
    await page.getByPlaceholder("Ej: K7M2P-QX9RT").fill("K7M2P-QX9RT");
    await page.getByRole("button", { name: "Acceder" }).click();
    await expect(page.getByText("Acceso especial activado para Cálculo Diferencial")).toBeVisible();
  });

  test("al matricularse, solo espera el botón que se tocó (FR-053)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/courses", (route) =>
      route.fulfill({
        json: [
          { id: "calculo", name: "Cálculo Diferencial", block: "Universidad", enrolled: false, enrollable: true },
          { id: "algebra", name: "Álgebra Lineal", block: "Universidad", enrolled: false, enrollable: true },
        ],
      }),
    );
    let release: () => void = () => {};
    const gate = new Promise<void>((r) => (release = r));
    await page.route("**/api/student/enroll", async (route) => {
      await gate;
      await route.fulfill({ json: { message: "ok" } });
    });
    await injectAuth(page);
    await page.goto("/student/courses");

    const buttons = page.getByRole("button", { name: "Matricularme" });
    await expect(buttons).toHaveCount(2);
    await buttons.first().click();
    await expect(buttons.first()).toBeDisabled();
    await expect(buttons.nth(1)).toBeEnabled();
    release();
  });
});

test.describe("Retroalimentación (spec 001 FR-054)", () => {
  test("si no carga, el aviso trae el botón para reintentar (FR-054)", async ({ page }) => {
    await mockStudentApi(page);
    // The server fails until the student retries, however many times the screen asks before.
    let back = false;
    await page.route("**/api/student/procedures", (route) =>
      back
        ? route.fulfill({ json: { submissions: [] } })
        : route.fulfill({ status: 404, json: { detail: "no" } }),
    );
    await injectAuth(page);
    await page.goto("/student/feedback");
    const alert = page.getByRole("alert").filter({ hasText: "No pude cargar tus procedimientos" });
    await expect(alert).toBeVisible();
    back = true;
    await alert.locator("xpath=..").getByRole("button", { name: "Reintentar" }).click();
    await expect(alert).toHaveCount(0);
  });
});

test.describe("Entrada y contraseña (spec 004 FR-101, FR-102)", () => {
  test("la entrada no ofrece un «Recordarme» que no hace nada (FR-101)", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByLabel("Usuario o correo")).toBeVisible();
    await expect(page.getByText("Recordarme")).toHaveCount(0);
  });

  test("la nueva contraseña dice su regla antes y se puede ver (FR-102)", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await page.goto("/cambiar-contrasena");
    const fresh = page.getByLabel("Nueva contraseña", { exact: true });
    await expect(page.getByText("Al menos 6 caracteres.")).toBeVisible();
    await fresh.fill("propia-123");
    await expect(fresh).toHaveAttribute("type", "password");
    await fresh.locator("xpath=following-sibling::button").click();
    await expect(fresh).toHaveAttribute("type", "text");
  });
});

test.describe("Liga (spec 007 FR-086)", () => {
  test("con una sola materia, ya viene elegida y su etiqueta nombra la lista (FR-086)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/courses", (route) =>
      route.fulfill({ json: [{ id: "calculo", name: "Cálculo Diferencial", block: "Universidad", enrolled: true }] }),
    );
    await page.route("**/api/student/pvp/history**", (route) =>
      route.fulfill({ json: { matches: [], has_more: false } }),
    );
    await injectAuth(page);
    await page.goto("/student/league");
    await expect(page.getByLabel("Elige una materia")).toHaveValue("calculo");
  });
});
