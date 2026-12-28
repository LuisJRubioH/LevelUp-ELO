import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 006 delivery UW (FR-142 … FR-145): the teacher console with the team's teacher's design
 * rules and the measured review of 2026-12-27 — one accent, one type scale, line icons and plain
 * button text, 44 px targets.
 */
const student = (user_id: number, name: string, display_rating: number | null, accuracy: number) => ({
  user_id,
  name,
  education_level: "colegio",
  group_id: 1,
  group_name: "10A",
  display_rating, // the «Todos» rating (FR-041c)
  rank_label: display_rating == null ? null : "Oro I",
  total_attempts: 4,
  accuracy,
  last_activity: "2026-10-19",
});

const FIGURES = {
  n: 3,
  mean: 1234, // the server's figure: no arithmetic on the rows below gives it
  accuracy: 71,
  attempts: 12,
  attention: [7], // only the server decides who needs attention
  ranking: [
    { user_id: 5, rank: 1, display_rating: 1200, rank_label: "Oro I" },
    { user_id: 6, rank: 1, display_rating: 1200, rank_label: "Oro I" },
    { user_id: 7, rank: null, display_rating: null, rank_label: null },
  ],
  histogram: [{ label: "1100", count: 2 }],
  basis: { kind: "linked_courses" },
};

const DASHBOARD = {
  students: [
    student(5, "Ana", 1200, 0.9),
    student(6, "Bea", 1200, 0.2),
    student(7, "Caro", null, 0.95),
  ],
  groups: [{ group_id: 1, name: "10A", course_id: "calculo", course_name: "Cálculo", student_count: 3 }],
  summary: { ...FIGURES, groups: { "1": FIGURES } },
};


const SCALE = new Set(["8px", "10px", "12px", "14px", "16px", "20px", "24px", "30px", "40px"]);

async function open(page: Page, url: string) {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.route("**/api/teacher/**", (route) => route.fulfill({ json: [] }));
  await page.route("**/api/teacher/groups", (route) => route.fulfill({ json: DASHBOARD.groups }));
  await page.route("**/api/teacher/metrics*", (route) => route.fulfill({ json: {} }));
  await page.route("**/api/teacher/dashboard*", (route) => route.fulfill({ json: DASHBOARD }));
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await injectAuth(page, MOCK_TEACHER);
  await page.goto(url);
  await expect(page.locator(".tc-nav .nav-item").first()).toBeVisible();
  await page.waitForLoadState("networkidle");
}

test.describe("Consola docente — reglas de diseño (spec 006 UW)", () => {
  test("un solo acento: el violeta de la marca, sin turquesa (FR-142)", async ({ page }) => {
    await open(page, "/teacher");
    await expect(page.locator(".tc-nav .nav-item.on")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(page.locator(".view-tabs button.on")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(page.locator(".tc-user .role")).toHaveCSS("color", "rgb(167, 139, 250)");
    const teal = await page.evaluate(() => {
      const hits: string[] = [];
      document.querySelectorAll(".lue-tc *").forEach((el) => {
        if ((el as HTMLElement).closest(".stu-id, .av, .gc-ic, .gd-ic")) return; // a student's or group's own colour
        const c = getComputedStyle(el);
        for (const v of [c.color, c.backgroundColor, c.borderTopColor, c.backgroundImage]) {
          if (/rgba?\(45, 212, 191|rgba?\(94, 234, 212/.test(v)) hits.push(el.className.toString());
        }
      });
      return hits;
    });
    expect(teal).toEqual([]);
    await expect(page.locator(".tc-logout").first()).toHaveCSS("color", "rgb(169, 176, 192)");
  });

  test("una sola escala de tamaños de letra (FR-143)", async ({ page }) => {
    test.setTimeout(90_000);
    for (const url of ["/teacher", "/teacher/groups", "/teacher/exams", "/teacher/export", "/teacher/procedures"]) {
      await open(page, url);
      const off = await page.evaluate((scale) => {
        const out = new Set<string>();
        const walker = document.createTreeWalker(document.querySelector(".lue-tc")!, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) {
          const n = walker.currentNode as Text;
          if (!n.textContent!.trim()) continue;
          const el = n.parentElement!;
          const r = el.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) continue;
          const s = getComputedStyle(el).fontSize;
          if (!scale.includes(s)) out.add(s);
        }
        return [...out];
      }, [...SCALE]);
      expect(off, url).toEqual([]);
    }
  });

  test("el menú lleva íconos de línea y los botones, texto sin emojis (FR-144)", async ({ page }) => {
    test.setTimeout(90_000);
    await open(page, "/teacher");
    const items = page.locator(".tc-nav .nav-item");
    await expect(items).toHaveCount(5);
    for (const item of await items.all()) {
      await expect(item.locator(".ic svg.nav-svg")).toHaveCount(1);
      await expect(item.locator(".ic")).toHaveText("");
    }
    await expect(page.locator(".view-tabs button").first()).toHaveText("Estudiantes");
    // no pictographic emoji is left in the console: icons come from one line set
    for (const url of ["/teacher", "/teacher/groups", "/teacher/exams", "/teacher/export", "/teacher/procedures"]) {
      await page.goto(url);
      await page.waitForLoadState("networkidle");
      const text = await page.locator(".lue-tc").innerText();
      expect(text.match(/\p{Extended_Pictographic}(?!\uFE0E)/gu) ?? [], url).toEqual([]);
    }
    await expect(page.locator(".tc-brand .tag")).toHaveText("Consola docente");
  });

  test("menú, pestañas, filtros y botones miden al menos 44 px (FR-145)", async ({ page }) => {
    await open(page, "/teacher");
    const targets = [
      page.getByRole("button", { name: "Cerrar sesión" }),
      page.locator(".tc-tog").first(),
      page.locator(".view-tabs button").first(),
      page.locator(".tc-range button").first(),
      page.locator(".topic-chip").first(),
      page.locator(".sort-sel"),
      page.locator(".stu-go").first(),
    ];
    for (const t of targets) {
      const box = await t.boundingBox();
      expect(box!.height).toBeGreaterThanOrEqual(44);
      expect(box!.width).toBeGreaterThanOrEqual(44);
    }
  });
});
