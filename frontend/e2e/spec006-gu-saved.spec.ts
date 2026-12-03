import { test, expect } from "./fixtures";
import type { Page, Request } from "@playwright/test";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 006 GU (FR-078, FR-080): each mark is saved on the server as the student makes it, and a
 * resume on another device — with nothing kept locally — brings the saved answers back. When the
 * server cannot be reached, the screen says the answers stay on this device.
 */

const ITEMS = ["uno", "dos"].map((n) => ({
  id: `gu-${n}`,
  content: `Pregunta ${n}`,
  difficulty: 900,
  topic: "Límites",
  options: ["A", "B"],
  image_url: null,
  tags: [],
}));

async function mockStart(page: Page, extra: Record<string, unknown> = {}) {
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/student/exam/templates*", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/student/exam/start", (route) =>
    route.fulfill({
      status: 200,
      json: {
        session_id: "s-gu",
        items: ITEMS,
        n_questions: 2,
        time_limit_seconds: 600,
        course_id: "calculo",
        ...extra,
      },
    }),
  );
}

test.describe("Examen — cada respuesta se guarda al marcarla", () => {
  test("marcar una opción la envía al servidor y lo dice", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await mockStart(page);
    const saves: Request[] = [];
    await page.route("**/api/student/exam/saved-answer", (route) => {
      saves.push(route.request());
      return route.fulfill({ status: 204, body: "" });
    });

    await page.goto("/student/exam?course=calculo&n=2&t=10");
    await page.getByRole("button", { name: "B", exact: true }).click();

    await expect.poll(() => saves.length).toBe(1);
    expect(saves[0].method()).toBe("PUT");
    expect(saves[0].postDataJSON()).toEqual({
      session_id: "s-gu",
      item_id: "gu-uno",
      selected_option: "B",
    });
    await expect(page.getByRole("status").filter({ hasText: "Respuestas guardadas" })).toBeVisible();
  });

  test("en otro dispositivo vuelven las respuestas que guardó el servidor", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await mockStart(page, { resumed: true, saved_answers: { "gu-uno": "A", "gu-dos": "B" } });

    await page.goto("/student/exam?course=calculo&n=2&t=10");

    await expect(page.getByText("Pregunta uno")).toBeVisible();
    await expect(page.getByText("2/2 respondidas").first()).toBeVisible();
  });

  test("sin conexión, la respuesta sigue en este dispositivo y lo dice", async ({ page }) => {
    await mockStudentApi(page);
    await injectAuth(page);
    await mockStart(page);
    await page.route("**/api/student/exam/saved-answer", (route) => route.abort("failed"));

    await page.goto("/student/exam?course=calculo&n=2&t=10");
    await page.getByRole("button", { name: "A", exact: true }).click();

    await expect(page.getByRole("status").filter({ hasText: "Sin conexión" })).toBeVisible();
    await expect(page.getByText("1/2 respondidas").first()).toBeVisible();
  });
});
