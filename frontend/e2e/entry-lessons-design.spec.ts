import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery UY (FR-155 … FR-158): the screens the student app's design round left out —
 * signing in, signing up and the lessons — with the same rules: one accent, the brand's violet;
 * one type scale; line icons, not emojis; 44 px controls.
 */
const SCALE = new Set(["8px", "10px", "12px", "14px", "16px", "20px", "24px", "30px", "40px"]);
const TEAL = /rgba?\(45, 212, 191|rgba?\(94, 234, 212|rgba?\(20, 184, 166/;
const EMOJI = /\p{Extended_Pictographic}(?!\uFE0E)/u;
const TYPOGRAPHIC = new Set(["✓", "✗", "✕", "⚠", "↻", "★", "▾"]);

async function openLogin(page: Page, width = 1440, height = 900) {
  await page.setViewportSize({ width, height });
  await page.route("**/api/auth/registration", (route) => route.fulfill({ json: { enabled: true } }));
  await page.goto("/login");
  await expect(page.locator(".auth-submit")).toBeVisible();
}

async function openSignup(page: Page, width = 1440, height = 900) {
  await openLogin(page, width, height);
  await page.locator(".auth-tabs button", { hasText: "Crear cuenta" }).click();
  await expect(page.locator(".role-seg")).toBeVisible();
}

const COURSE = "algebra_basica";
const NODE = "ALG-N1-O01-SEMEJANTES";
const LESSON = {
  node_id: NODE, node_type: "concept", course_id: COURSE, i18n_prefix: "", next_node_id: null, state: "current",
  presentation: "basico", explored_complex_branch: false, affects_elo: false, is_safe_zone: true, optional_branch: false,
  objectives: [], optional_objectives: [], unlock_after: null, interactions: [],
  progress: { state: "current", objectives_viewed: false, math_convention_viewed: false, viewed_at: null, completed_at: null, responses: {} },
  content: {
    kind: "eleven_block_node", title: "La rampa", intro: "Términos semejantes.",
    katia: { eyebrow: "KatIA", title: "Antes de empezar", body: "Mira los bloques.", question: "¿Cuáles se pueden juntar?",
      attempt: { prompt: "Intenta antes de leer.", options: [{ id: "x", text: "Los de la misma letra" }], response: "Lo vemos enseguida." } },
    discovery: { eyebrow: "Descubre", title: "Juntar", body: "Cada trineo lleva una carga.", cases: [], resolution: "Solo los de la misma carga." },
    definition_title: "Términos semejantes", definition_katex: "5m + 2m = 7m", definition_symbols: [], definition: "Misma parte literal.",
    practice: [],
    feedback: { correct: "Exacto.", default: "Revisa la parte literal." },
    footer: { label: "Dominio", states: { sin_ayuda: "Sin ayuda", consolidacion: "Con ayuda", repasar: "Repasar" } },
    finish_label: "Terminar el nodo",
  },
};

async function openLesson(page: Page, width = 1440, height = 900) {
  await page.setViewportSize({ width, height });
  const url = `**/api/student/lessons/${COURSE}/${NODE}`;
  await page.route(url, (route) => route.fulfill({ json: LESSON }));
  await page.route(`${url}/events`, (route) => route.fulfill({ json: LESSON }));
  await mockStudentApi(page);
  await injectAuth(page);
  await page.goto(`/student/course/${COURSE}/lesson/${NODE}`);
  await expect(page.locator(".lesson-page h1")).toBeVisible();
  await page.waitForLoadState("networkidle");
}

/** Visible text's font sizes inside `root`. */
const textSizes = (page: Page, root: string) =>
  page.evaluate((sel) => {
    const out = new Set<string>();
    const walker = document.createTreeWalker(document.querySelector(sel)!, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const n = walker.currentNode as Text;
      if (!n.textContent!.trim()) continue;
      const el = n.parentElement!;
      if (el.closest(".katex")) continue; // the formula's own sizes follow its text
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || getComputedStyle(el).visibility === "hidden") continue;
      out.add(getComputedStyle(el).fontSize);
    }
    return [...out];
  }, root);

const tealIn = (page: Page, root: string) =>
  page.evaluate(
    ([sel, re]) => {
      const rx = new RegExp(re);
      const hits: string[] = [];
      document.querySelectorAll(`${sel}, ${sel} *`).forEach((el) => {
        if ((el as HTMLElement).closest("[class*='zone-']")) return; // the lesson zones keep their colour code
        const c = getComputedStyle(el);
        for (const v of [c.color, c.backgroundColor, c.borderTopColor, c.borderLeftColor, c.backgroundImage]) {
          if (rx.test(v)) hits.push(el.className.toString());
        }
      });
      return hits;
    },
    [root, TEAL.source] as const,
  );

const emojisIn = (page: Page, root: string) =>
  page.locator(root).evaluate((el, re) => {
    const rx = new RegExp(re, "gu");
    return (el as HTMLElement).innerText.match(rx) ?? [];
  }, EMOJI.source);

test.describe("Entrada, registro y lecciones — reglas de diseño (spec 008 UY)", () => {
  test("la entrada y el registro llevan un solo acento, el violeta de la marca (FR-155)", async ({ page }) => {
    await openLogin(page);
    await expect(page.locator(".auth-submit")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(page.locator(".auth-lang button.on")).toHaveCSS("background-color", "rgb(91, 82, 230)");
    expect(await tealIn(page, ".lue-auth")).toEqual([]);
    await openSignup(page);
    expect(await tealIn(page, ".lue-auth")).toEqual([]);
    // the small grey text reads at 4.5:1 on the dark panel
    await expect(page.locator(".level-seg button .d").first()).toHaveCSS("color", "rgb(133, 141, 159)");
  });

  test("la entrada, el registro y la lección usan una sola escala de letra (FR-156)", async ({ page }) => {
    test.setTimeout(90_000);
    for (const [w, h] of [[1440, 900], [390, 844]] as const) {
      await openSignup(page, w, h);
      expect((await textSizes(page, ".lue-auth")).filter((s) => !SCALE.has(s)), `registro a ${w}px`).toEqual([]);
      await openLesson(page, w, h);
      expect((await textSizes(page, ".lesson-page")).filter((s) => !SCALE.has(s)), `lección a ${w}px`).toEqual([]);
    }
  });

  test("la entrada y el registro llevan íconos de línea, no emojis, y botones de 44 px (FR-157)", async ({ page }) => {
    await openSignup(page);
    const left = (await emojisIn(page, ".lue-auth")).filter((c) => !TYPOGRAPHIC.has(c));
    expect(left).toEqual([]);
    await expect(page.locator(".role-seg button .ico svg")).toHaveCount(2);
    await expect(page.locator(".input-wrap .lead svg").first()).toBeVisible();
    await expect(page.locator(".auth-submit")).not.toContainText("→");
    const short = await page.locator(".lue-auth button:visible, .lue-auth input:visible").evaluateAll((els) =>
      els.filter((e) => e.getBoundingClientRect().height < 44 && (e as HTMLInputElement).type !== "checkbox").map((e) => e.outerHTML.slice(0, 60)),
    );
    expect(short).toEqual([]);
  });

  test("la lección lleva el violeta de la marca y títulos de la escala (FR-158)", async ({ page }) => {
    await openLesson(page);
    expect(await tealIn(page, ".lesson-page")).toEqual([]);
    await expect(page.locator(".lesson-safe")).toHaveCSS("color", "rgb(167, 139, 250)");
    await expect(page.locator(".lesson-page h1").first()).toHaveCSS("font-size", "40px");
    const h2 = await page.locator(".lesson-page h2:visible").evaluateAll((els) => els.map((e) => getComputedStyle(e).fontSize));
    expect(h2.filter((s) => parseFloat(s) > 30)).toEqual([]);
  });
});
