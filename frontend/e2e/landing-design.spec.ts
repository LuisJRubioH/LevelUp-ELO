import { test, expect } from "./fixtures";
import { mockPublicApi } from "./helpers/auth";

/**
 * The public page's redesign rounds after contrast (the team's teacher, 2026-12-26, «Sigue con
 * las tres», applying her Claude Design course's principles in the order the page broke them).
 * Spec 001 UJ (FR-061): one accent, the brand's violet. Spec 001 UK (FR-062): one name for
 * creating an account. Spec 001 UT (FR-063): a short, fixed set of type sizes. Spec 001 UV
 * (FR-064): the support hours in the footer. The API is mocked.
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

test.describe("Página pública: un nombre por acción (spec 001 UK)", () => {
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

test.describe("Página pública: pocos tamaños de letra (spec 001 UT)", () => {
  test("los estilos de la portada usan solo los tamaños del catálogo (FR-063)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator(".lue-home")).toBeVisible();
    const sizes = await page.evaluate(() => {
      const found = new Set<string>();
      const walk = (rules: CSSRuleList) => {
        for (const r of Array.from(rules)) {
          if (r instanceof CSSStyleRule && r.selectorText.includes(".lue-home") && r.style.fontSize.endsWith("px")) {
            found.add(r.style.fontSize);
          } else if ("cssRules" in r) {
            walk((r as CSSGroupingRule).cssRules);
          }
        }
      };
      for (const sheet of Array.from(document.styleSheets)) {
        try {
          walk(sheet.cssRules);
        } catch {
          /* a sheet from another origin cannot be read */
        }
      }
      return [...found];
    });
    // 8 px is only the decorative diamond of the subjects strip; 10 px only the pixel labels.
    const catalogue = ["8px", "10px", "12px", "14px", "16px", "20px", "24px", "30px"];
    expect(sizes.length).toBeGreaterThan(0);
    expect(sizes.filter((x) => !catalogue.includes(x))).toEqual([]);
  });
});

test.describe("Página pública: horario de soporte (spec 001 UV)", () => {
  test("el pie muestra el horario de soporte (FR-064)", async ({ page }) => {
    await mockPublicApi(page);
    await page.goto("/");
    await expect(page.locator("footer .foot-support")).toHaveText(
      "Soporte: lunes a viernes, de 7 a. m. a 6 p. m. (hora de Colombia)",
    );
  });
});
