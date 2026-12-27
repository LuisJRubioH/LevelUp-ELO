import { test, expect } from "./fixtures";
import { mockPublicApi } from "./helpers/auth";

/**
 * The public page's redesign rounds after contrast (the team's teacher, 2026-12-26, «Sigue con
 * las tres», applying her Claude Design course's principles in the order the page broke them).
 * Spec 001 UJ (FR-061): one accent, the brand's violet. The API is mocked.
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
