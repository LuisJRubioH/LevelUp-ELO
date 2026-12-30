import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 delivery VF (FR-178 … FR-180): an entry lesson opens with three questions, one at a time,
 * with the options in another order on each attempt; who gets all three right may skip the reading;
 * the reading goes in parts, one stop at a time (the team's teacher, 2026-12-29, «Pasarlo al código»
 * on the sketch of the 11.° route and «Quedan así» on the questions). The API is mocked.
 */
const Q = (stem: string, options: string[], answer: number, why: string) => ({ stem, options, answer, why });
const LESSON = {
  id: "C11.R0",
  course_id: "precalculo_calculo",
  title: "Repaso corto",
  topic: "Números reales y desigualdades",
  purpose: "Vas a repasar.",
  prerequisites: "La distributiva.",
  intro: [{ kind: "p", text: "Una escena." }],
  sections: [
    { title: "Semejantes", blocks: [{ kind: "p", text: "Se suman los semejantes." }] },
    { title: "Paréntesis", blocks: [{ kind: "p", text: "El menos entra a todo." }] },
    { title: "Soluciones", blocks: [{ kind: "p", text: "Las respuestas." }] },
  ],
  warmup: [
    Q("Primera", ["Uno", "Dos", "Tres", "Cuatro"], 1, "Porque dos."),
    Q("Segunda", ["Sí", "No"], 0, "Porque sí."),
    Q("Tercera", ["Rojo", "Azul", "Verde"], 2, "Porque verde."),
  ],
};

async function openLesson(page: Page, random?: number) {
  if (random !== undefined) await page.addInitScript((r) => (Math.random = () => r), random);
  await page.setViewportSize({ width: 390, height: 844 });
  await mockStudentApi(page);
  await page.route("**/api/student/lecciones/precalculo_calculo/C11.R0", (r) => r.fulfill({ json: LESSON }));
  await injectAuth(page);
  await page.goto("/student/course/precalculo_calculo/leccion/C11.R0");
}

/** Answers the current question with the option whose text is `text`, then moves on. */
async function answer(page: Page, text: string, next: string) {
  await page.locator(".lw-option", { hasText: text }).click();
  await page.getByRole("button", { name: next }).click();
}

test.describe("Lección de entrada: preguntas al empezar y lectura por partes (spec 008 VF)", () => {
  test("empieza con tres preguntas, una a la vez, con las opciones en otro orden (FR-178)", async ({ page }) => {
    // Math.random() = 0 turns «Uno, Dos, Tres, Cuatro» into «Dos, Tres, Cuatro, Uno».
    await openLesson(page, 0);
    const warmup = page.getByRole("region", { name: "Preguntas para empezar" });
    await expect(page.getByText("Antes de leer, 3 preguntas cortas. Si aciertas las 3, puedes saltarte la lectura.")).toBeVisible();
    await expect(warmup).toContainText("Pregunta 1 de 3");
    await expect(warmup).toContainText("Primera");
    await expect(warmup.locator(".lw-option")).toHaveText(["Dos", "Tres", "Cuatro", "Uno"]);
    // The reading waits: none of its parts shows yet.
    await expect(page.getByText("Se suman los semejantes.")).toHaveCount(0);
    // A wrong choice shows the right one and its reason, and the options lock.
    await warmup.locator(".lw-option", { hasText: "Tres" }).click();
    await expect(warmup.locator(".lw-option.wrong")).toHaveText("Tres");
    await expect(warmup.locator(".lw-option.right")).toHaveText("Dos");
    await expect(warmup.locator(".lw-why")).toHaveText("La correcta es Dos. Porque dos.");
    await expect(warmup.locator(".lw-option").first()).toBeDisabled();
    await page.getByRole("button", { name: "Siguiente pregunta" }).click();
    await expect(warmup).toContainText("Pregunta 2 de 3");
    await expect(warmup).toContainText("Segunda");
  });

  test("con las tres bien puede saltarse la lectura y el paso queda hecho (FR-179)", async ({ page }) => {
    let marked = false;
    await page.route("**/api/student/lecciones/precalculo_calculo/C11.R0/leida", (r) => {
      marked = true;
      return r.fulfill({ status: 204 });
    });
    await openLesson(page);
    await answer(page, "Dos", "Siguiente pregunta");
    await answer(page, "Sí", "Siguiente pregunta");
    await answer(page, "Verde", "Ver cómo te fue");
    await expect(page.getByRole("status")).toHaveText("¡3 de 3! Ya sabes lo que trae esta lección.");
    await expect(page.getByRole("button", { name: "Leer la lección de todos modos" })).toBeVisible();
    await page.getByRole("button", { name: "Saltar la lectura" }).click();
    await expect(page).toHaveURL("/student/course/precalculo_calculo/map");
    expect(marked).toBe(true);
  });

  test("si falla alguna, la lección sigue por partes hasta «Terminé la lección» (FR-179, FR-180)", async ({ page }) => {
    await openLesson(page);
    await answer(page, "Uno", "Siguiente pregunta");
    await answer(page, "Sí", "Siguiente pregunta");
    await answer(page, "Verde", "Ver cómo te fue");
    await expect(page.getByRole("status")).toHaveText("Acertaste 2 de 3. La lección te explica lo que falta.");
    await expect(page.getByRole("button", { name: "Saltar la lectura" })).toHaveCount(0);
    await page.getByRole("button", { name: "Leer la lección" }).click();

    await expect(page.getByText("Parte 1 de 3")).toBeVisible();
    await expect(page.getByText("Se suman los semejantes.")).toBeVisible();
    await expect(page.getByText("El menos entra a todo.")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Terminé la lección" })).toHaveCount(0);
    await page.getByRole("button", { name: "Siguiente parte" }).click();
    await expect(page.getByText("Parte 2 de 3")).toBeVisible();
    await expect(page.getByRole("heading", { name: "Paréntesis" })).toBeVisible();
    await page.getByRole("button", { name: "Siguiente parte" }).click();
    await expect(page.getByText("Parte 3 de 3")).toBeVisible();
    await expect(page.getByRole("button", { name: "Siguiente parte" })).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Terminé la lección" })).toBeVisible();
    await page.getByRole("button", { name: "Parte anterior" }).click();
    await expect(page.getByText("Parte 2 de 3")).toBeVisible();
  });

  test("«Ir directo a la lección» salta las preguntas sin marcar el paso (FR-178)", async ({ page }) => {
    await openLesson(page);
    await page.getByRole("button", { name: "Ir directo a la lección" }).click();
    await expect(page.getByText("Parte 1 de 3")).toBeVisible();
    await expect(page.getByRole("region", { name: "Preguntas para empezar" })).toHaveCount(0);
  });
});
