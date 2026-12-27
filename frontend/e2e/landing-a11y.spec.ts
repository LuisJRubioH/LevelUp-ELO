import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { mockPublicApi } from "./helpers/auth";

/**
 * Contrast and accessibility of the public page, the first round of its redesign (the team's
 * teacher, 2026-12-26, «Preparar la PR», after ranking the course's design principles and finding
 * contrast and accessibility the one the page broke most). Spec 001 UA (FR-057 … FR-060).
 * The API is mocked.
 */

/** WCAG contrast ratio between the page's two CSS colours `fg` and `bg` (custom properties). */
async function contrast(page: Page, fg: string, bg: string): Promise<number> {
  return page.evaluate(
    ([fgVar, bgVar]) => {
      const root = document.querySelector(".lue-home") as HTMLElement;
      const css = getComputedStyle(root);
      const lum = (hex: string) => {
        const h = hex.trim().replace("#", "");
        const c = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
        const f = (v: number) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
      };
      const [a, b] = [lum(css.getPropertyValue(fgVar)), lum(css.getPropertyValue(bgVar))].sort((x, y) => y - x);
      return (a + 0.05) / (b + 0.05);
    },
    [fg, bg],
  );
}

test.describe("Página pública accesible (spec 001 UA)", () => {
  test("el texto secundario se lee en tema oscuro (FR-057)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".lue-home")).toBeVisible();
    for (const bg of ["--canvas", "--surface", "--surface-2", "--surface-3"]) {
      expect(await contrast(page, "--mute", bg)).toBeGreaterThanOrEqual(4.5);
    }
  });

  test("el texto secundario y los acentos se leen en tema claro (FR-057)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".lue-home")).toBeVisible();
    // The public page reads the theme the app's other screens saved; here it is set directly.
    await page.evaluate(() => document.documentElement.classList.add("light"));
    await expect(page.locator("html")).toHaveClass(/light/);
    for (const bg of ["--canvas", "--surface", "--surface-2", "--surface-3"]) {
      expect(await contrast(page, "--mute", bg)).toBeGreaterThanOrEqual(4.5);
      expect(await contrast(page, "--accent-2", bg)).toBeGreaterThanOrEqual(4.5);
      expect(await contrast(page, "--accent-soft", bg)).toBeGreaterThanOrEqual(3);
    }
  });

  test("ningún texto de la portada queda por debajo de 10 px (FR-058)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".hero-stat").first()).toBeVisible();
    const tiny = await page.evaluate(() =>
      Array.from(document.querySelectorAll(".lue-home *"))
        .filter((el) => {
          const own = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent!.trim().length > 1);
          return own && parseFloat(getComputedStyle(el).fontSize) < 10;
        })
        .map((el) => `${el.className}: ${el.textContent!.trim().slice(0, 30)}`),
    );
    expect(tiny).toEqual([]);
  });

  test("con menos movimiento, la cinta y los chips quedan quietos (FR-059)", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".marquee-track")).toHaveCSS("animation-name", "none");
    await expect(page.locator(".chip-elo")).toHaveCSS("animation-name", "none");
  });

  test("el selector de idioma dice cuál está elegido (FR-060)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    const group = page.getByRole("group", { name: "Idioma" });
    await expect(group.getByRole("button", { name: "ES" })).toHaveAttribute("aria-pressed", "true");
    await group.getByRole("button", { name: "EN" }).click();
    await expect(page.getByRole("button", { name: "EN" }).first()).toHaveAttribute("aria-pressed", "true");
  });
});
