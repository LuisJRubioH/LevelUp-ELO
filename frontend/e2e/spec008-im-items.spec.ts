import { test, expect } from "./fixtures";
import { injectAuth } from "./helpers/auth";

/**
 * Spec 008 IM (FR-050 … FR-055): the admin reviews the committee's file — the errors stop the
 * import — imports a file with none, and retires an imported question.
 */

const ADMIN = { user_id: 3, username: "admin", role: "admin" as const, education_level: null, grade: null, email: null };

const WITH_ERROR = {
  rows: [
    { index: 1, id: "OLI8-IN-aaaa", grade: "8", topic: "Ecuaciones", course: "Olimpiada 8.°", result: "create", message: null },
    { index: 2, course: null, result: "error", message: "La respuesta correcta (correct_option) debe ser una de las opciones, igual." },
  ],
  counts: { create: 1, exists: 0, error: 1 },
  unused_images: [],
  stored: null,
};

const CLEAN = {
  rows: [
    { index: 1, id: "OLI8-IN-aaaa", grade: "8", topic: "Ecuaciones", course: "Olimpiada 8.°", result: "create", message: null },
    { index: 2, id: "OLI9-IN-bbbb", grade: "9", topic: "Funciones", course: "Olimpiada 9.°", result: "create", message: null },
  ],
  counts: { create: 2, exists: 0, error: 0 },
  unused_images: ["sobra.png"],
  stored: null,
};

const IMPORTED = {
  id: "OLI8-IN-aaaa",
  course_id: "olimpiada_8",
  course: "Olimpiada 8.°",
  topic: "Ecuaciones",
  content: "Si $2x + 3 = 11$, ¿cuánto vale $x$?",
  difficulty: 1250,
  image_url: null,
  imported_at: "2026-12-03 10:00:00",
  retired: false,
};

test("el administrador revisa el archivo, corrige el error, importa y retira una pregunta", async ({ page }) => {
  const sent: string[] = [];
  let review = WITH_ERROR;
  let imported = [] as (typeof IMPORTED)[];
  const retired: unknown[] = [];
  await page.route("**/api/admin/items/import", async (route) => {
    const apply = (route.request().postData() ?? "").includes('name="apply"\r\n\r\ntrue');
    sent.push(apply ? "apply" : "review");
    if (apply) {
      imported = [IMPORTED];
      return route.fulfill({ json: { ...review, stored: 2 } });
    }
    return route.fulfill({ json: review });
  });
  await page.route("**/api/admin/items/imported", (route) => route.fulfill({ json: { items: imported } }));
  await page.route("**/api/admin/items/imported/*/retired", (route) => {
    retired.push(route.request().postDataJSON());
    imported = [{ ...IMPORTED, retired: true }];
    return route.fulfill({ status: 204 });
  });
  await injectAuth(page, ADMIN);
  await page.goto("/admin/items");

  await expect(page.getByText("Todavía no hay preguntas importadas.")).toBeVisible();
  await page.getByLabel("Archivo de preguntas (.json)").setInputFiles({
    name: "preguntas.json",
    mimeType: "application/json",
    buffer: Buffer.from("[]"),
  });
  await page.getByRole("button", { name: "Revisar" }).click();

  const reviewed = page.getByRole("region", { name: "Revisión" });
  await expect(reviewed.getByText("1 con error")).toBeVisible();
  await expect(reviewed.getByText(/correct_option/)).toBeVisible();
  await expect(page.getByRole("button", { name: "Importar 1 pregunta" })).toBeDisabled();

  review = CLEAN;
  await page.getByRole("button", { name: "Revisar" }).click();
  await expect(reviewed.getByText("0 con error")).toBeVisible();
  await expect(reviewed.getByText("Imágenes que ninguna pregunta nombra: sobra.png")).toBeVisible();
  await page.getByRole("button", { name: "Importar 2 preguntas" }).click();

  await expect(page.getByText("Se importaron 2 preguntas.")).toBeVisible();
  const list = page.getByRole("region", { name: "Preguntas importadas" });
  await expect(list.getByText("OLI8-IN-aaaa")).toBeVisible();
  await list.getByRole("button", { name: "Retirar" }).click();
  await expect(list.getByRole("button", { name: "Volver a servir" })).toBeVisible();
  expect(sent).toEqual(["review", "review", "apply"]);
  expect(retired).toEqual([{ retired: true }]);
});
