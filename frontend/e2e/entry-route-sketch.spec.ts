import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * The entry and route fixes of the design critique, as in the sketch the team's teacher approved
 * (2026-12-28, «Pasarlo al código»), with her course's rule of not repeating a text. Spec 004 VB
 * (FR-103): the sign-in greets someone who may be new and says up front what goes in the user
 * field. Spec 008 VB (FR-162): on the phone the route keeps the course and its progress in view and
 * «Continuar mi ruta» is its main button. The API is mocked.
 */

const step = (step_id: string, title: string, state: string, unit = "N1") => ({
  kind: "subtopic",
  unit,
  unit_title: unit === "N1" ? "Ángulos" : "Funciones",
  topic: unit === "N1" ? "Ángulos" : "Funciones",
  subtopic: title.toLowerCase(),
  objective: "",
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

const ROUTE = [
  ...Array.from({ length: 6 }, (_, i) => step(`T10.A${i}`, `Paso ${i + 1}`, i < 3 ? "completed" : i === 3 ? "current" : "blocked")),
  ...Array.from({ length: 6 }, (_, i) => step(`T10.B${i}`, `Paso ${i + 7}`, i === 0 ? "available" : "blocked", "N2")),
];

async function openRoute(page: Page) {
  await page.setViewportSize({ width: 390, height: 844 });
  await mockStudentApi(page);
  await page.route("**/api/student/map/*", (route) =>
    route.fulfill({
      json: { course_id: "trigonometria", course_name: "Trigonometría", diagnostic_done: true, nodes: [], route: ROUTE },
    }),
  );
  await injectAuth(page);
  await page.goto("/student/course/trigonometria/map");
  await expect(page.locator(".map-nodes button.node")).toHaveCount(ROUTE.length);
}

test.describe("Entrada del boceto (spec 004 VB)", () => {
  test("la entrada saluda a quien llega por primera vez y dice arriba qué va en el usuario, sin pestañas sueltas (FR-103)", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.route("**/api/auth/registration", (route) => route.fulfill({ json: { enabled: false } }));
    await page.goto("/login");

    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Hola, qué bueno verte");
    await expect(page.getByText(/Bienvenido|Continúa tu/)).toHaveCount(0);
    const help = "Tu usuario y tu primera contraseña son tu número de documento.";
    await expect(page.getByText(help)).toBeVisible();
    // Said once: under the title, and the field points to it.
    await expect(page.getByText(/número de documento/)).toHaveCount(1);
    await expect(page.getByLabel("Usuario o correo")).toHaveAccessibleDescription(help);
    await expect(page.locator(".auth-tabs")).toHaveCount(0);
    await expect(page.getByRole("link", { name: "Oulad" }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: "Entrar", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Olvidé mi contraseña" })).toBeVisible();
  });
});

test.describe("Ruta del boceto en el celular (spec 008 VB)", () => {
  test("la barra del curso queda arriba con su avance y «Continuar mi ruta» es el botón principal (FR-162)", async ({ page }) => {
    await openRoute(page);

    const bar = page.locator(".lm-bar");
    await expect(bar).toContainText("Trigonometría");
    await expect(bar).toContainText("3 de 12 pasos");
    await expect(bar.locator(".lm-kicker")).toBeHidden();

    // Scrolled far down, the bar is still at the top of the screen.
    await page.locator('button.node[title="Paso 12"]').scrollIntoViewIfNeeded();
    await expect.poll(async () => (await bar.boundingBox())?.y).toBe(0);
    await expect(bar).toBeInViewport();

    const go = page.getByRole("button", { name: "Continuar mi ruta" });
    await expect(go).toHaveCSS("background-color", "rgb(91, 82, 230)");
    await expect(go).toHaveCSS("color", "rgb(255, 255, 255)");
    // The map leaves room at its end, so the last step can be scrolled clear of the button.
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    const last = await page.locator('button.node[title="Paso 12"]').boundingBox();
    const btn = await go.boundingBox();
    expect(last!.y + last!.height).toBeLessThan(btn!.y);
    // The lock says nothing under the label: the lock icon already says it.
    await expect(page.locator(".map-nodes").getByText("Se abre al completar")).toHaveCount(0);
  });
});
