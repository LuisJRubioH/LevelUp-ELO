import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery RM (FR-096): the 10.° and 11.° courses walk the content map's route on the
 * trail — a banner per unit, a step per subtopic or entry lesson, nothing locked — and a subtopic
 * step opens a sheet whose «Practicar» asks practice for that subtopic.
 */
const json = (page: Page, url: string, body: unknown) =>
  page.route(url, (route) => route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) }));

const step = (over: Record<string, unknown>) => ({
  kind: "subtopic",
  unit: "N1",
  unit_title: "Números reales y desigualdades",
  topic: "Números reales y desigualdades",
  subtopic: "",
  objective: "",
  prerequisites: [],
  item_count: 6,
  answers: 0,
  correct: 0,
  state: "available",
  ficha: null,
  lesson: null,
  ...over,
});

const ROUTE = [
  step({
    step_id: "C11.R0",
    kind: "lesson",
    title: "Repaso de expresiones algebraicas",
    state: "completed",
    item_count: 0,
    lesson: { id: "C11.R0", title: "Repaso de expresiones algebraicas", subtopic: "", kind: "lesson" },
  }),
  step({
    step_id: "C11.R1",
    title: "Intervalos",
    subtopic: "intervalos",
    objective: "Escribe y opera conjuntos como intervalos",
    state: "current",
    answers: 2,
    correct: 1,
  }),
  step({
    step_id: "C11.F6",
    unit: "N2",
    unit_title: "Funciones y modelos",
    topic: "Funciones",
    title: "Coordenadas polares",
    subtopic: "coordenadas polares",
    objective: "Pasa puntos entre coordenadas cartesianas y polares",
    prerequisites: ["Círculo unitario y signos (10.°)"],
    ficha: { id: "C11.F6", title: "Coordenadas polares", subtopic: "coordenadas polares", kind: "ficha" },
  }),
];

test.describe("Mapa de 10.° y 11.° — la ruta del mapa de contenido", () => {
  test("dibuja la ruta de 11.° por unidades y abre la hoja de un paso (spec 008 FR-096)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/map/*", {
      course_id: "precalculo_calculo",
      course_name: "Precálculo y cálculo",
      diagnostic_done: true,
      nodes: [
        { topic: "Funciones", label: "Funciones", elo: null, rd: null, item_count: 30, state: "available" },
        { topic: "Números reales y desigualdades", label: "Números reales y desigualdades", elo: 1059, rd: 200, item_count: 30, state: "current" },
      ],
      route: ROUTE,
    });
    const asked: Record<string, unknown>[] = [];
    await page.route("**/api/student/next-question", async (route) => {
      asked.push(route.request().postDataJSON());
      await route.fulfill({ json: { item: null, status: "empty" } });
    });
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/map");

    const units = page.locator(".lm-unit");
    await expect(units).toHaveCount(2);
    await expect(units.nth(0)).toContainText("Unidad 1");
    await expect(units.nth(1)).toContainText("Funciones y modelos");
    const trail = page.locator(".map-nodes");
    await expect(trail.locator("button.node")).toHaveCount(3);
    await expect(trail.locator("button.node.blocked")).toHaveCount(0);
    await expect(page.locator(".here-flag")).toHaveCount(1);
    await expect(page.locator(".lm-prog-top")).toContainText("1 de 3 pasos");
    await expect(trail).not.toContainText("C11.");

    // a lesson step opens its lesson
    await trail.locator('button.node[title="Repaso de expresiones algebraicas"]').click();
    await expect(page).toHaveURL(/\/student\/course\/precalculo_calculo\/leccion\/C11\.R0$/);
    await page.goBack();

    // a subtopic step opens its sheet: objective, prerequisites, card, practice of the subtopic
    await trail.locator('button.node[title="Coordenadas polares"]').click();
    const sheet = page.getByRole("dialog");
    await expect(sheet).toContainText("Pasa puntos entre coordenadas cartesianas y polares");
    await expect(sheet).toContainText("Círculo unitario y signos (10.°)");
    await expect(sheet.getByRole("button", { name: "Leer la ficha" })).toBeVisible();
    await sheet.getByRole("button", { name: "Practicar" }).click();
    await expect.poll(() => asked.length).toBeGreaterThan(0);
    expect(asked[0]).toMatchObject({
      course_id: "precalculo_calculo",
      topic: "Funciones",
      subtopic: "coordenadas polares",
    });
  });
});
