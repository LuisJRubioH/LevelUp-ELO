import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery UX (FR-150 … FR-154): the student app with the team's teacher's design rules
 * (her Claude Design course) and the measured review of 2026-12-27 — one accent, the brand's violet;
 * one type scale; line icons in the navigation; 44 px targets; button text without arrows.
 */
const SCALE = new Set(["8px", "10px", "12px", "14px", "16px", "20px", "24px", "30px", "40px"]);

async function open(page: Page, url: string, width = 1440, height = 900) {
  await page.setViewportSize({ width, height });
  await mockStudentApi(page);
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await injectAuth(page);
  await page.goto(url);
  await expect(page.locator(".lue-student .tc-main-inner")).toBeVisible();
  await page.waitForLoadState("networkidle");
}

/** Visible text's font sizes inside the student shell. */
const textSizes = (page: Page) =>
  page.evaluate(() => {
    const out = new Set<string>();
    const walker = document.createTreeWalker(document.querySelector(".lue-student")!, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const n = walker.currentNode as Text;
      if (!n.textContent!.trim()) continue;
      const el = n.parentElement!;
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || getComputedStyle(el).visibility === "hidden") continue;
      out.add(getComputedStyle(el).fontSize);
    }
    return [...out];
  });

test.describe("App del estudiante — reglas de diseño (spec 008 UX)", () => {
  test("un solo acento: el violeta de la marca, sin turquesa (FR-150)", async ({ page }) => {
    await open(page, "/student/courses");
    await expect(page.locator(".tc-nav .nav-item.on")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(page.locator(".view-tabs button.on")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(page.locator(".tc-user .role")).toHaveCSS("color", "rgb(167, 139, 250)");
    const teal = await page.evaluate(() => {
      const hits: string[] = [];
      document.querySelectorAll(".lue-student *").forEach((el) => {
        const c = getComputedStyle(el);
        for (const v of [c.color, c.backgroundColor, c.borderTopColor, c.backgroundImage]) {
          if (/rgba?\(45, 212, 191|rgba?\(94, 234, 212|rgba?\(20, 184, 166/.test(v)) hits.push(el.className.toString());
        }
      });
      return hits;
    });
    expect(teal).toEqual([]);
    // the small grey text reads at 4.5:1 on the menu
    await expect(page.locator(".tc-logout").first()).toHaveCSS("color", "rgb(169, 176, 192)");
  });

  test("una sola escala de tamaños de letra (FR-151)", async ({ page }) => {
    test.setTimeout(90_000); // five screens, each loaded and measured
    for (const [url, w, h] of [
      ["/student", 1440, 900],
      ["/student/courses", 1440, 900],
      ["/student/stats", 1440, 900],
      ["/student/exam", 1440, 900],
      ["/student/courses", 390, 844],
    ] as const) {
      await open(page, url, w, h);
      await page.waitForTimeout(300);
      const off = (await textSizes(page)).filter((s) => !SCALE.has(s));
      expect(off, `${url} at ${w}px`).toEqual([]);
    }
  });

  test("la navegación lleva íconos de línea, no emojis (FR-152)", async ({ page }) => {
    test.setTimeout(90_000);
    await open(page, "/student");
    const items = page.locator(".tc-nav .nav-item");
    await expect(items).toHaveCount(6);
    for (const item of await items.all()) {
      await expect(item.locator(".ic svg.nav-svg")).toHaveCount(1);
      await expect(item.locator(".ic")).toHaveText("");
    }
    // no pictographic emoji is left in the student screens: icons come from one line set
    for (const url of ["/student", "/student/courses", "/student/stats", "/student/exam", "/student/course/calculo"]) {
      await page.goto(url);
      await page.waitForLoadState("networkidle");
      const text = await page.locator(".lue-student").innerText();
      expect(text.match(/\p{Extended_Pictographic}/gu) ?? [], url).toEqual([]);
    }
    await page.goto("/student");
    await page.setViewportSize({ width: 390, height: 844 });
    await expect(page.locator(".tc-mobnav a .ic svg.nav-svg").first()).toBeVisible();
    await expect(page.locator(".tc-mobnav a").first()).toHaveCSS("font-size", "12px");
  });

  test("los botones del menú y de las tarjetas miden al menos 44 px (FR-153)", async ({ page }) => {
    await open(page, "/student/courses");
    const targets = [
      page.getByRole("button", { name: "Cerrar sesión" }),
      page.getByRole("button", { name: "Cambiar contraseña" }),
      page.getByRole("button", { name: "Reportar un problema" }),
      page.locator(".tc-tog").first(),
      page.locator(".view-tabs button").first(),
      page.locator("article").first().getByRole("button", { name: "Practicar" }),
    ];
    for (const t of targets) {
      const box = await t.boundingBox();
      expect(box!.height).toBeGreaterThanOrEqual(44);
    }
  });

  test("el texto de botones y enlaces no lleva flechas ni etiquetas en mayúsculas (FR-154)", async ({ page }) => {
    await open(page, "/student/courses");
    await expect(page.getByRole("button", { name: "Cerrar sesión", exact: true })).toBeVisible();
    const arrows = await page.locator("button, a").evaluateAll((els) =>
      els.map((e) => (e as HTMLElement).innerText).filter((t) => /→|←/.test(t)),
    );
    expect(arrows).toEqual([]);
    const card = page.locator("article").first();
    await expect(card.getByText("Universidad", { exact: true })).not.toHaveCSS("text-transform", "uppercase");
  });
});
