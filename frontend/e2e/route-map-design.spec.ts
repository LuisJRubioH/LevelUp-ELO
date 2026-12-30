import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery UR (FR-145 … FR-149): the route of the content map as in the sketch the team's
 * teacher approved (Claude Design, 2026-12-27) — the travelled stretch in solid violet, «Continuar
 * mi ruta» to the current step, an index of the units, the step's sheet beside the map on a wide
 * screen, and KatIA's simplified cat on the button that opens her chat.
 */
const step = (unit: string, unit_title: string, step_id: string, title: string, state: string) => ({
  kind: "subtopic",
  unit,
  unit_title,
  topic: unit_title,
  subtopic: title.toLowerCase(),
  objective: `Resuelve problemas de ${title.toLowerCase()}`,
  prerequisites: [],
  item_count: 6,
  answers: 0,
  correct: 0,
  state,
  ficha: null,
  lesson: null,
  step_id,
  title,
});

const N1 = "Ángulos y resolución de triángulos";
const ROUTE = [
  step("N1", N1, "T10.A1", "Medida de ángulos", "completed"),
  step("N1", N1, "T10.A2", "Grados y radianes", "completed"),
  step("N1", N1, "T10.A3", "Razones trigonométricas", "current"),
  step("N1", N1, "T10.A4", "Triángulos rectángulos", "blocked"),
  step("N1", N1, "T10.A5", "Ángulos de elevación", "blocked"),
  step("N2", "Funciones trigonométricas", "T10.B1", "Círculo unitario", "available"),
  step("N2", "Funciones trigonométricas", "T10.B2", "Gráficas de seno y coseno", "blocked"),
  step("N3", "Identidades y ecuaciones", "T10.C1", "Identidades fundamentales", "available"),
  step("N3", "Identidades y ecuaciones", "T10.C2", "Ecuaciones trigonométricas", "blocked"),
  step("N4", "Ley de senos y cosenos", "T10.D1", "Ley de senos", "available"),
  step("N4", "Ley de senos y cosenos", "T10.D2", "Ley de cosenos", "blocked"),
];

async function openMap(page: Page, width = 1440, height = 900) {
  await page.setViewportSize({ width, height });
  await mockStudentApi(page);
  await page.route("**/api/student/map/*", (route) =>
    route.fulfill({
      json: {
        course_id: "trigonometria",
        course_name: "Trigonometría",
        diagnostic_done: true,
        nodes: [{ topic: N1, label: N1, elo: 1040, rd: 200, item_count: 30, state: "current" }],
        route: ROUTE,
      },
    }),
  );
  await injectAuth(page);
  await page.goto("/student/course/trigonometria/map");
  await expect(page.locator(".map-nodes button.node")).toHaveCount(ROUTE.length);
}

test.describe("Ruta del mapa — el boceto aprobado (spec 008 UR)", () => {
  test("el tramo recorrido va en violeta sólido y lo que falta, punteado (FR-145)", async ({ page }) => {
    await openMap(page);
    const traveled = page.locator(".trail-stones.traveled").first();
    await expect(traveled).toHaveCSS("stroke", "rgb(167, 139, 250)");
    await expect(traveled).toHaveCSS("stroke-dasharray", "none");
    await expect(page.locator(".trail-stones.upcoming").first()).not.toHaveCSS("stroke-dasharray", "none");
    // the primary button of a step's sheet is the brand's violet, with white text
    await page.locator('button.node[title="Razones trigonométricas"]').click();
    const practice = page.getByRole("dialog").getByRole("button", { name: "Practicar" });
    await expect(practice).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(practice).toHaveCSS("color", "rgb(255, 255, 255)");
    // the sheet's small labels read at 4.5:1 or more, and «Cerrar» is a 44 px target
    await expect(page.getByRole("dialog").getByText("Lo que vas a lograr")).toHaveCSS("color", "rgb(133, 141, 159)");
    const close = await page.getByRole("dialog").getByRole("button", { name: "Cerrar" }).boundingBox();
    expect(close!.height).toBeGreaterThanOrEqual(44);
  });

  test("«Continuar mi ruta» queda abajo y lleva al paso actual (FR-146)", async ({ page }) => {
    await openMap(page, 390, 844);
    const go = page.getByRole("button", { name: "Continuar mi ruta" });
    // FR-167: at the top «Empezar» is the one main button; «Continuar mi ruta» shows once it is gone.
    await expect(page.getByRole("button", { name: "Empezar" })).toBeInViewport();
    await expect(go).toHaveCount(0);
    await page.locator('button.lm-unit[data-unit="N4"]').scrollIntoViewIfNeeded();
    await expect(page.locator('.node-anchor[data-current="true"]')).not.toBeInViewport();
    await expect(go).toBeInViewport();
    await go.click();
    const here = page.locator('.node-anchor[data-current="true"] button.node');
    await expect(here).toBeInViewport();
    await expect(here).toBeFocused();
  });

  test("sin paso actual no aparece «Continuar mi ruta» (FR-146)", async ({ page }) => {
    await mockStudentApi(page);
    await page.route("**/api/student/map/*", (route) =>
      route.fulfill({
        json: {
          course_id: "trigonometria",
          course_name: "Trigonometría",
          diagnostic_done: true,
          nodes: [],
          route: ROUTE.map((s) => ({ ...s, state: "completed" })),
        },
      }),
    );
    await injectAuth(page);
    await page.goto("/student/course/trigonometria/map");
    await expect(page.locator(".map-nodes button.node.completed")).toHaveCount(ROUTE.length);
    await expect(page.getByRole("button", { name: "Continuar mi ruta" })).toHaveCount(0);
  });

  test("el índice de unidades marca la del paso actual y lleva a cada cartel (FR-147)", async ({ page }) => {
    await openMap(page);
    const index = page.getByRole("navigation", { name: "Unidades del curso" });
    const items = index.getByRole("button");
    await expect(items).toHaveCount(4);
    await expect(items.nth(0)).toHaveAttribute("aria-current", "step");
    await expect(items.nth(0)).toHaveAccessibleName(`Unidad 1: ${N1}`);
    await expect(items.nth(3)).not.toHaveAttribute("aria-current", "step");
    await expect(index).toBeInViewport();
    await items.nth(3).click();
    await expect(page.locator('button.lm-unit[data-unit="N4"]')).toBeInViewport();
    // on a wide screen the index stays in view while the route scrolls
    await expect(index).toBeInViewport();
  });

  test("en pantalla ancha la hoja del paso se abre al lado del mapa; en el celular, abajo (FR-148)", async ({ page }) => {
    await openMap(page);
    await page.locator('button.node[title="Círculo unitario"]').click();
    const sheet = page.getByRole("dialog", { name: "Detalle del paso" });
    await expect(sheet).toContainText("Resuelve problemas de círculo unitario");
    const map = await page.locator(".lm-canvas").boundingBox();
    const box = await sheet.boundingBox();
    expect(box!.x).toBeGreaterThanOrEqual(map!.x + map!.width);
    await expect(page.locator(".lm-canvas")).toBeInViewport();
    await sheet.getByRole("button", { name: "Cerrar" }).click();
    await expect(sheet).toHaveCount(0);

    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('button.node[title="Círculo unitario"]').click();
    await expect(sheet).toBeVisible();
    await expect(sheet).not.toHaveClass(/\bside\b/);
  });

  test("el botón para hablar con KatIA lleva la gata simplificada (FR-149)", async ({ page }) => {
    await openMap(page);
    await page.locator(".cd-handle").focus(); // the drawer opens on focus, as on hover
    const katia = page.locator(".rail-katia");
    await expect(katia.locator("svg.katia-icon")).toBeVisible();
    await expect(katia.locator("img")).toHaveCount(0);
  });
});
