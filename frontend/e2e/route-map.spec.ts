import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery RM (FR-096): the 10.° and 11.° courses walk the content map's route on the
 * trail — a banner per unit, a step per subtopic or entry lesson — and a subtopic step opens a
 * sheet whose «Practicar» asks practice for that subtopic. Delivery EU (FR-117, FR-119): a step the
 * server sends `blocked` cannot be opened, and a unit's banner opens its scene. Delivery HN
 * (FR-123, FR-124): a unit's scene opens with its story and closes with it when the unit is done.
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
    // «¡Aquí!» va en la etiqueta del paso actual, no flotando sobre la del paso anterior
    await expect(page.locator(".here-flag")).toHaveCount(0);
    await expect(trail.locator(".node-anchor", { has: page.locator(".here-tag") })).toContainText("Intervalos");
    await expect(page.locator(".lm-prog-top")).toContainText("1 de 3 pasos");
    await expect(trail).not.toContainText("C11.");
    // each unit sits on its own place (encargo 12-fondos-mapa)
    const bands = page.locator(".lm-band");
    await expect(bands).toHaveCount(2);
    await expect(bands.nth(0)).toHaveAttribute("data-bg", "c11-n1");
    await expect(bands.nth(1)).toHaveAttribute("data-bg", "c11-n2");
    await expect(bands.nth(0)).toHaveCSS("background-image", /\/mapa\/m-c11-n1-(oscuro|claro)\.webp/);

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

  test("el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/map/*", {
      course_id: "precalculo_calculo",
      course_name: "Precálculo y cálculo",
      diagnostic_done: true,
      nodes: [],
      route: [
        ROUTE[0],
        ROUTE[1],
        step({
          step_id: "C11.R3",
          title: "Valor absoluto",
          subtopic: "valor absoluto",
          objective: "Resuelve ecuaciones con valor absoluto",
          state: "blocked",
        }),
      ],
    });
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/map");

    const trail = page.locator(".map-nodes");
    const locked = trail.locator('button.node[title="Valor absoluto"]');
    await expect(locked).toHaveClass(/blocked/);
    await expect(locked).toBeDisabled();
    // FR-166: no route note; the locked node says which step opens it.
    await expect(locked).toHaveAttribute("aria-label", /Se abre cuando completes «Intervalos»\./);

    // the banner opens the unit's scene: one card per step, in order, the lesson with its picture
    await page.locator("button.lm-unit").first().click();
    const scene = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(scene).toContainText("1 de 3 pasos");
    const cards = scene.locator(".lm-scene-card");
    await expect(cards).toHaveCount(3);
    await expect(cards.nth(0).locator("img")).toHaveAttribute("src", "/leccion/09-pc11/c11-r0-baul-katia.webp");
    await expect(cards.nth(2)).toBeDisabled();
    await expect(cards.nth(2)).toContainText("Se abre al completar «Intervalos».");
    await expect(cards.nth(2).locator(".lm-scene-lock")).toBeVisible();

    // an open card opens what its trail node opens
    await cards.nth(1).click();
    const sheet = page.getByRole("dialog", { name: "Detalle del paso" });
    await expect(sheet).toContainText("Escribe y opera conjuntos como intervalos");
  });

  test("el mapa abre con la portada del curso y la escena con la imagen de su unidad (spec 008 FR-121, FR-122)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/map/*", {
      course_id: "precalculo_calculo",
      course_name: "Precálculo y cálculo",
      diagnostic_done: true,
      nodes: [],
      route: ROUTE,
    });
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/map");

    // the course's cover: KatIA in the 11.° world, above the route
    await expect(page.locator(".lm-cover img")).toHaveAttribute("src", "/leccion/09-pc11/c11-00-portada-katia.webp");

    // each unit's scene opens with that unit's picture
    await page.locator("button.lm-unit").first().click();
    const first = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(first.locator(".lm-scene-hero img")).toHaveAttribute("src", "/leccion/09-pc11/c11-n1-maquina-katia.webp");
    await first.getByRole("button", { name: "Cerrar" }).click();
    await page.locator("button.lm-unit").nth(1).click();
    const second = page.getByRole("dialog", { name: "Escena de la unidad 2" });
    await expect(second.locator(".lm-scene-hero img")).toHaveAttribute("src", "/leccion/09-pc11/c11-n2-polares-katia.webp");
  });

  test("la escena de la unidad 1 de Trigonometría trae su historia y sus preguntas de «Antes de entrar» (spec 008 FR-123, FR-124)", async ({ page }) => {
    const trig = (over: Record<string, unknown>) =>
      step({ unit: "N1", unit_title: "Ángulos y resolución de triángulos", topic: "Ángulos", ...over });
    const route = [
      trig({
        step_id: "T10.A0",
        kind: "lesson",
        title: "Medir la Tierra con un ángulo",
        state: "completed",
        item_count: 0,
        lesson: { id: "T10.A0", title: "Medir la Tierra con un ángulo", subtopic: "", kind: "lesson" },
      }),
      trig({ step_id: "T10.A1", title: "Grados y radianes", subtopic: "grados y radianes", state: "current" }),
    ];
    let done = false;
    await mockStudentApi(page);
    await page.route("**/api/student/map/*", (r) =>
      r.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          course_id: "trigonometria",
          course_name: "Trigonometría y Geometría Analítica",
          diagnostic_done: true,
          nodes: [],
          route: done ? route.map((s) => ({ ...s, state: "completed" })) : route,
        }),
      }),
    );
    await injectAuth(page);
    await page.goto("/student/course/trigonometria/map");

    // the portal: the unit's story above its cards, with KatIA's question
    await page.locator("button.lm-unit").first().click();
    const scene = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(scene.locator(".lm-portal-title")).toHaveText("La carta que no cierra");
    await expect(scene).toContainText("Rodrigo");
    await expect(scene.locator(".lm-portal-question")).toContainText("una distancia que no se puede recorrer");

    // «Antes de entrar»: checked on the spot, a wrong answer gets the hint, nothing is sent
    const before = scene.getByRole("region", { name: "Antes de entrar en la unidad" });
    const items = before.locator(".lm-portal-ice");
    await expect(items).toHaveCount(3);
    await items.nth(0).getByLabel("Tu respuesta").fill("8");
    await items.nth(0).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(0).locator(".lm-portal-ice-fb")).toContainText("el doble de 6");
    await items.nth(0).getByLabel("Tu respuesta").fill("12");
    await items.nth(0).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(0).locator(".lm-portal-ice-fb")).toHaveText("¡Correcto!");
    await items.nth(2).getByLabel("Sí, queda un solo triángulo").check();
    await items.nth(2).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(2).locator(".lm-portal-ice-fb")).toHaveText("¡Correcto!");

    // the closing waits until every step of the unit is done
    await expect(scene.locator(".lm-portal-closing")).toHaveCount(0);
    await scene.getByRole("button", { name: "Cerrar" }).click();
    done = true;
    await page.reload();
    await page.locator("button.lm-unit").first().click();
    const finished = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(finished.locator(".lm-portal-closing")).toContainText("Inés llega con las bitácoras");
    await expect(finished.locator(".lm-portal-next")).toHaveText("Sigue: Las bitácoras del piloto, con Inés");
  });

  test("la escena de la unidad de límites de Precálculo trae la granja de Martha y acepta la coma decimal (spec 008 FR-123, FR-124, FR-126)", async ({ page }) => {
    const limits = (over: Record<string, unknown>) =>
      step({ unit: "N3", unit_title: "Sucesiones, límites y continuidad", topic: "Límites", ...over });
    const route = [
      limits({
        step_id: "C11.L0",
        kind: "lesson",
        title: "Exploración de lo infinitesimal",
        state: "completed",
        item_count: 0,
        lesson: { id: "C11.L0", title: "Exploración de lo infinitesimal", subtopic: "", kind: "lesson" },
      }),
      limits({ step_id: "C11.L1", title: "Sucesiones", subtopic: "sucesiones", state: "current" }),
    ];
    let done = false;
    await mockStudentApi(page);
    await page.route("**/api/student/map/*", (r) =>
      r.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          course_id: "precalculo_calculo",
          course_name: "Precálculo y cálculo",
          diagnostic_done: true,
          nodes: [],
          route: done ? route.map((s) => ({ ...s, state: "completed" })) : route,
        }),
      }),
    );
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/map");

    await page.locator("button.lm-unit").first().click();
    const scene = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(scene.locator(".lm-portal-title")).toHaveText("Partir sin terminar nunca");
    await expect(scene).toContainText("Martha");
    await expect(scene.locator(".lm-portal-question")).toContainText("a la mitad sin terminar nunca");

    // a decimal answer is accepted with the comma the student writes
    const items = scene.getByRole("region", { name: "Antes de entrar en la unidad" }).locator(".lm-portal-ice");
    await expect(items).toHaveCount(3);
    await items.nth(0).getByLabel("Tu respuesta").fill("0,5");
    await items.nth(0).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(0).locator(".lm-portal-ice-fb")).toContainText("la mitad de 0,5");
    await items.nth(0).getByLabel("Tu respuesta").fill("0,25");
    await items.nth(0).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(0).locator(".lm-portal-ice-fb")).toHaveText("¡Correcto!");

    await expect(scene.locator(".lm-portal-closing")).toHaveCount(0);
    await scene.getByRole("button", { name: "Cerrar" }).click();
    done = true;
    await page.reload();
    await page.locator("button.lm-unit").first().click();
    const finished = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(finished.locator(".lm-portal-closing")).toContainText("Lo que es muy pequeño no es cero");
    await expect(finished.locator(".lm-portal-next")).toHaveText("Sigue: El estudio al amanecer, con Lotte");
  });

  test("la escena de la unidad de conteo de Estadística 11.° abre con la imprenta de Pip y su imagen (spec 008 FR-121, FR-127)", async ({ page }) => {
    const counting = (over: Record<string, unknown>) =>
      step({ unit: "N2", unit_title: "Técnicas de conteo", topic: "Conteo", ...over });
    const route = [
      counting({
        step_id: "E11.T0",
        kind: "lesson",
        title: "Contar sin hacer la lista",
        state: "completed",
        item_count: 0,
        lesson: { id: "E11.T0", title: "Contar sin hacer la lista", subtopic: "", kind: "lesson" },
      }),
      counting({ step_id: "E11.T1", title: "Principio de multiplicación", subtopic: "multiplicación", state: "current" }),
    ];
    let done = false;
    await mockStudentApi(page);
    await page.route("**/api/student/map/*", (r) =>
      r.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          course_id: "estadistica_11",
          course_name: "Estadística 11.°",
          diagnostic_done: true,
          nodes: [],
          route: done ? route.map((s) => ({ ...s, state: "completed" })) : route,
        }),
      }),
    );
    await injectAuth(page);
    await page.goto("/student/course/estadistica_11/map");

    await page.locator("button.lm-unit").first().click();
    const scene = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(scene.locator(".lm-scene-hero img")).toHaveAttribute("src", "/leccion/10-estadistica/e11-n2-imprenta-katia.webp");
    await expect(scene.locator(".lm-portal-title")).toHaveText("Contar sin hacer la lista");
    await expect(scene).toContainText("Pip");

    const items = scene.getByRole("region", { name: "Antes de entrar en la unidad" }).locator(".lm-portal-ice");
    await expect(items).toHaveCount(3);
    await items.nth(0).getByLabel("Tu respuesta").fill("6");
    await items.nth(0).getByRole("button", { name: "Comprobar" }).click();
    await expect(items.nth(0).locator(".lm-portal-ice-fb")).toHaveText("¡Correcto!");

    await scene.getByRole("button", { name: "Cerrar" }).click();
    done = true;
    await page.reload();
    await page.locator("button.lm-unit").first().click();
    const finished = page.getByRole("dialog", { name: "Escena de la unidad 1" });
    await expect(finished.locator(".lm-portal-closing")).toContainText("120 órdenes");
    await expect(finished.locator(".lm-portal-next")).toHaveText("Sigue: El tablero de clavos, con Otto");
  });

  test("«Terminé la lección» marca la lección leída y vuelve al mapa (spec 008 FR-097)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/lecciones/precalculo_calculo/C11.R0", {
      id: "C11.R0",
      course_id: "precalculo_calculo",
      title: "Repaso de expresiones algebraicas",
      topic: "Números reales y desigualdades",
      purpose: "Vas a repasar.",
      prerequisites: "Álgebra básica.",
      intro: [],
      sections: [{ title: "Semejantes", blocks: [{ kind: "p", text: "Se suman los semejantes." }] }],
    });
    let marked = 0;
    await page.route("**/api/student/lecciones/precalculo_calculo/C11.R0/leida", async (route) => {
      marked += 1;
      await route.fulfill({ status: 204, body: "" });
    });
    await injectAuth(page);
    await page.goto("/student/course/precalculo_calculo/leccion/C11.R0");
    await page.getByRole("button", { name: "Terminé la lección" }).click();
    await expect(page).toHaveURL(/\/student\/course\/precalculo_calculo\/map$/);
    expect(marked).toBe(1);
  });
});
