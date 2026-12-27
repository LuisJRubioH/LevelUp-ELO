import { test, expect } from "./fixtures";
import { mockPublicApi } from "./helpers/auth";

/**
 * What the public page says before class (the team's teacher, 2026-12-26, notes on the page's
 * brief: «vamos a actualizar estas cifras», «vamos a ocultar esto de los concursos
 * temporalmente»). Spec 001 UL (FR-055, FR-056): the question count is today's, without
 * «calibradas», and the public contests (DIAN, SENA) are not offered. The API is mocked.
 */

test.describe("Página pública (spec 001 UL)", () => {
  test("la portada da la cifra de preguntas de hoy, sin «calibradas» (FR-055)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".hero-stat").first()).toContainText("+8.100");
    await expect(page.locator(".hero-stat").first()).toContainText("preguntas");
    await expect(page.getByText("+1.900")).toHaveCount(0);
    await expect(page.getByText(/calibradas/i)).toHaveCount(0);
  });

  test("la portada no ofrece los concursos (FR-056)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".hero-stat").first()).toBeVisible();
    await expect(page.locator("body")).not.toContainText(/concursos/i);
  });

  test("la entrada da la misma cifra y el registro no ofrece «Concursos» (FR-055, FR-056)", async ({ page }) => {
    await page.route("**/api/auth/registration", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ enabled: true }) }),
    );
    await page.goto("/login");
    await expect(page.getByText("+8.100")).toBeVisible();
    await page.getByRole("button", { name: "Crear cuenta", exact: true }).first().click();
    await expect(page.getByRole("button", { name: /Universidad/ })).toBeVisible();
    await expect(page.getByRole("button", { name: /Concursos/ })).toHaveCount(0);
  });
});
