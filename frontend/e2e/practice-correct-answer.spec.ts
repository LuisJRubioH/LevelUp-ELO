import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * The design critique's fixes (the team's teacher, 2026-12-28: «mostremos la respuesta correcta antes
 * de pasar a la siguiente», then «Pasarlo al código» after approving the sketch). Spec 001 UZ
 * (FR-014): after answering, practice shows the correct option. Spec 008 VA (FR-159 … FR-161): the
 * route step bar is one compact row, a route course in «Materias» has one main button, and the
 * practice card and its feedback are calmer. The API is mocked.
 */

const json = (page: Page, url: string, body: unknown) =>
  page.route(url, (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) }),
  );

/** A wrong answer whose correct option is «4» (B); the student chose «3» (A). */
async function missAnswer(page: Page) {
  await json(page, "**/api/student/answer", {
    is_correct: false,
    elo_before: 1000,
    elo_after: 988,
    rd_after: 335,
    delta_elo: -12,
    elo_valid: true,
    cog_data: {},
    correct_option: "4",
  });
}

async function openFreePractice(page: Page) {
  await page.goto("/student/courses");
  await page
    .getByRole("article")
    .filter({ hasText: "Cálculo Diferencial" })
    .getByRole("button", { name: /Practicar/ })
    .click();
  await page.getByRole("button", { name: /Ir a practicar/ }).click();
  await expect(page).toHaveURL("/student");
  await expect(page.getByText(/¿Cuánto es/)).toBeVisible();
}

test.describe("La respuesta correcta en la práctica (spec 001 UZ)", () => {
  test("tras fallar, la práctica muestra la opción correcta y la del estudiante (FR-014)", async ({ page }) => {
    await mockStudentApi(page);
    await missAnswer(page);
    await injectAuth(page);
    await openFreePractice(page);

    await page.getByRole("button", { name: "Opción A", exact: true }).click();
    await page.getByRole("button", { name: "Enviar respuesta" }).click();

    const correct = page.getByRole("button", { name: "Opción B — Era la correcta", exact: true });
    const chosen = page.getByRole("button", { name: "Opción A — Incorrecto", exact: true });
    await expect(correct).toContainText("Correcta");
    await expect(chosen).toContainText("Tu respuesta");
    await expect(page.getByRole("button", { name: "Opción C", exact: true })).toBeDisabled();
    await expect(page.getByTestId("answer-feedback")).toContainText("Era la B");
  });
});

test.describe("Práctica y Materias del boceto (spec 008 VA)", () => {
  test("la pregunta lleva solo el enunciado y, tras fallar, «Siguiente pregunta» va antes de «¿Por qué? Pregúntale a KatIA» (FR-161)", async ({ page }) => {
    await mockStudentApi(page);
    await missAnswer(page);
    await injectAuth(page);
    await openFreePractice(page);

    // Ni cronómetro, ni estrellas, ni chip del tema, ni etiquetas en la tarjeta de la pregunta.
    const card = page.getByRole("region", { name: "Pregunta 1" });
    await expect(card).toContainText("¿Cuánto es");
    await expect(card).not.toContainText("Aritmética");
    await expect(card).not.toContainText(/\d+:\d\d/);
    await expect(card).not.toContainText("#1");
    await expect(page.getByLabel(/Dificultad/)).toHaveCount(0);
    await expect(page.getByText("operaciones")).toHaveCount(0);

    await page.getByRole("button", { name: "Opción A", exact: true }).click();
    await page.getByRole("button", { name: "Enviar respuesta" }).click();

    const feedback = page.getByTestId("answer-feedback");
    await expect(feedback).toContainText("Era la B");
    await expect(feedback).toContainText("Tu respuesta fue la A.");
    await expect(feedback).not.toContainText("Incorrecto");
    // El ELO del tema se sigue viendo como antes.
    await expect(feedback).toContainText("ELO en este tema (Aritmética): 1000 → 988 (-12,0)");

    const buttons = feedback.getByRole("button");
    await expect(buttons.nth(0)).toHaveText("Siguiente pregunta");
    await expect(buttons.nth(1)).toHaveText("¿Por qué? Pregúntale a KatIA");
  });

  test("la barra del paso es una fila: volver, el paso y cinco puntos con «N de 4 aciertos» (FR-159)", async ({ page }) => {
    const route = [
      {
        step_id: "T10.A1",
        kind: "subtopic",
        unit: "N1",
        unit_title: "Ángulos",
        title: "Grados y radianes",
        topic: "Ángulos",
        subtopic: "grados y radianes",
        objective: "",
        prerequisites: [],
        item_count: 8,
        answers: 4,
        correct: 3,
        state: "current",
        ficha: null,
        lesson: null,
      },
    ];
    await mockStudentApi(page);
    await json(page, "**/api/student/courses", [
      { id: "trigonometria", name: "Trigonometría", block: "Colegio", enrolled: true, group_id: 4, diagnostic_done: true },
    ]);
    await json(page, "**/api/student/map/*", {
      course_id: "trigonometria",
      course_name: "Trigonometría",
      diagnostic_done: true,
      nodes: [],
      route,
    });
    await missAnswer(page);
    await injectAuth(page);
    await page.goto("/student/course/trigonometria/map");
    await page.locator('.map-nodes button.node[title="Grados y radianes"]').click();
    await page.getByRole("dialog").getByRole("button", { name: "Practicar" }).click();
    await expect(page).toHaveURL("/student");

    const bar = page.getByTestId("route-step-bar");
    await expect(bar.getByRole("heading", { name: "Grados y radianes" })).toBeVisible();
    await expect(bar).toContainText("0 de 4 aciertos");
    await expect(bar.locator('[data-result="none"]')).toHaveCount(5);

    await page.getByRole("button", { name: "Opción A", exact: true }).click();
    await page.getByRole("button", { name: "Enviar respuesta" }).click();
    await expect(bar.locator('[data-result="wrong"]')).toHaveCount(1);
    await expect(bar.locator('[data-result="none"]')).toHaveCount(4);
    // La unidad, las respuestas del paso y la regla siguen ahí para lectores de pantalla.
    await expect(bar).toContainText("Paso de la ruta · Ángulos");
    await expect(bar).toContainText("Respuestas: 4 · correctas: 3.");
    await expect(bar).toContainText("Se completa con 4 aciertos en 5 respuestas seguidas.");

    await bar.getByRole("button", { name: "Volver a la ruta", exact: true }).click();
    await expect(page).toHaveURL("/student/course/trigonometria/map");
  });

  test("en Materias, una materia con ruta tiene «Continuar mi ruta» y «Practicar libre» (FR-160)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/courses", [
      { id: "trigonometria", name: "Trigonometría", block: "Colegio", enrolled: true, group_id: 4, diagnostic_done: true },
      { id: "estadistica_10", name: "Estadística 10.°", block: "Colegio", enrolled: true, group_id: 4, diagnostic_done: false },
      { id: "calculo", name: "Cálculo Diferencial", block: "Universidad", enrolled: true },
    ]);
    await injectAuth(page);
    await page.goto("/student/courses");

    await expect(page.getByText("Toca «Continuar mi ruta» para seguir donde ibas.")).toBeVisible();
    await expect(page.getByRole("button", { name: "Mis materias" })).toHaveClass(/on/);

    const trig = page.locator("article").filter({ hasText: "Trigonometría" });
    const stats = page.locator("article").filter({ hasText: "Estadística 10.°" });
    const calc = page.locator("article").filter({ hasText: "Cálculo Diferencial" });
    await expect(trig.getByRole("button", { name: "Continuar mi ruta" })).toBeVisible();
    await expect(stats.getByRole("button", { name: "Empezar mi ruta" })).toBeVisible();
    // Sin diagnóstico no hay práctica libre: la entrada de la materia lo pide primero.
    await expect(stats.getByRole("button", { name: "Practicar libre" })).toHaveCount(0);
    await expect(calc.getByRole("button", { name: "Practicar", exact: true })).toBeVisible();

    await trig.getByRole("button", { name: "Practicar libre" }).click();
    await expect(page).toHaveURL("/student");
    await expect(page.getByText(/¿Cuánto es/)).toBeVisible();
  });
});
