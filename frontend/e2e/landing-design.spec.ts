import { test, expect } from "./fixtures";
import { mockPublicApi } from "./helpers/auth";

/**
 * The public page's redesign rounds after contrast (the team's teacher, 2026-12-26, «Sigue con
 * las tres», applying her Claude Design course's principles in the order the page broke them).
 * Spec 001 UJ (FR-061): one accent, the brand's violet. Spec 001 UN (FR-062): one name for
 * creating an account. The API is mocked.
 */

test.describe("Página pública: un solo acento (spec 001 UJ)", () => {
  test("el acento es el violeta de la marca y no queda turquesa (FR-061)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".lue-home")).toBeVisible();
    const vars = await page.evaluate(() => {
      const css = getComputedStyle(document.querySelector(".lue-home") as HTMLElement);
      return ["--accent", "--accent-2", "--glow-b"].map((v) => css.getPropertyValue(v).trim().toLowerCase());
    });
    expect(vars).toEqual(["#6c63ff", "#a78bfa", "transparent"]);
    // «Sube el tuyo.» was turquoise: it now takes the accent's light violet.
    await expect(page.locator(".hero-h1 .em")).toHaveCSS("color", "rgb(167, 139, 250)");
  });
});

test.describe("Página pública: un nombre por acción (spec 001 UN)", () => {
  test("todos los botones para crear la cuenta se llaman «Crear cuenta» (FR-062)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".lue-home")).toBeVisible();
    const names = await page
      .locator('.lue-home a[href="/login"]')
      .evaluateAll((links) => links.map((a) => (a.textContent ?? "").trim()));
    const signUp = names.filter((n) => !/Iniciar sesión|acceso docente/.test(n));
    expect(signUp.length).toBeGreaterThanOrEqual(4);
    expect(new Set(signUp)).toEqual(new Set(["Crear cuenta"]));
    await expect(page.getByText(/Empezar gratis|Crear mi cuenta/)).toHaveCount(0);
  });
});
