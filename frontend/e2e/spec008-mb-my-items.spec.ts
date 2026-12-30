import { test, expect } from "./fixtures";
import type { Page } from "@playwright/test";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 008 deliveries MB, MC and MD (US33; FR-170 … FR-177): the teacher writes their own questions one by one
 * — LaTeX with buttons, an image cut in the browser, the correct option marked — sees each as the
 * student will, and draws an exam from them.
 */

const TRIG = { id: "trigonometria", name: "Trigonometría", topics: ["Identidades", "Razones trigonométricas"] };
const CALC = { id: "precalculo_calculo", name: "Precálculo y cálculo", topics: ["Límites"] };

const ITEM = {
  id: "DOC-1",
  course_id: TRIG.id,
  topic: "Razones trigonométricas",
  content: "Si $\\cos\\theta = \\frac{3}{5}$, ¿cuánto vale $\\sen\\theta$?",
  options: ["$\\frac{4}{5}$", "$\\frac{3}{4}$", "$\\frac{5}{3}$"],
  correct_index: 0,
  difficulty: 800,
  image_url: null,
  image_alt: null,
  image_size: "medium",
  draft: false,
  missing: [],
  exams: [],
  held_by: [],
  used: false,
};
const DRAFT = { ...ITEM, id: "DOC-2", content: "Halla el límite.", correct_index: null, draft: true, missing: ["falta marcar la respuesta correcta"] };
const USED = { ...ITEM, id: "DOC-3", content: "Una pregunta que ya salió.", exams: ["Quiz 1"], used: true };

// 1200 × 600, black lines on transparent: what a teacher exports from GeoGebra.
async function figure(page: Page, width = 1200, height = 600): Promise<Buffer> {
  const base64 = await page.evaluate(
    ([w, h]) => {
      const canvas = document.createElement("canvas");
      canvas.width = w;
      canvas.height = h;
      const pen = canvas.getContext("2d")!;
      pen.lineWidth = 8;
      pen.strokeRect(w * 0.2, h * 0.2, w * 0.6, h * 0.6);
      return canvas.toDataURL("image/png").split(",")[1];
    },
    [width, height],
  );
  return Buffer.from(base64, "base64");
}

/** What the browser sends: the question and, if it goes, the image's size in pixels. */
interface Sent {
  method: string;
  question: Record<string, unknown>;
  image: { width: number; height: number } | null;
}

async function open(page: Page, items = [ITEM, DRAFT, USED], url = "/teacher/my-items") {
  const sent: Sent[] = [];
  await page.route("**/api/teacher/my-items**", async (route) => {
    const request = route.request();
    if (request.method() === "GET") return route.fulfill({ json: { courses: [CALC, TRIG], items } });
    if (request.method() === "DELETE") return route.fulfill({ status: 204 });
    const body = request.postDataBuffer()!;
    const text = body.toString("latin1");
    const json = Buffer.from(/name="question"\r\n\r\n([\s\S]*?)\r\n--/.exec(text)![1], "latin1").toString("utf8");
    const question = JSON.parse(json);
    const at = body.indexOf(Buffer.from("89504e470d0a1a0a", "hex"));
    sent.push({
      method: request.method(),
      question,
      image: at < 0 ? null : { width: body.readUInt32BE(at + 16), height: body.readUInt32BE(at + 20) },
    });
    const missing = question.correct_index === null ? ["falta marcar la respuesta correcta"] : [];
    return route.fulfill({
      status: request.method() === "POST" ? 201 : 200,
      json: { ...ITEM, ...question, id: "DOC-9", draft: missing.length > 0, missing, exams: [], used: false },
    });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto(url);
  return sent;
}

test("el banco va por materia, con sus borradores y la búsqueda (spec 008 FR-170)", async ({ page }) => {
  await open(page);
  await expect(page.getByRole("heading", { name: "Mis preguntas" })).toBeVisible();
  await expect(page.locator(".nav-item.on")).toHaveText("Mis preguntas");
  await page.getByRole("button", { name: "Trigonometría · 3" }).click();

  const rows = page.locator(".mi-row");
  await expect(rows).toHaveCount(3);
  await expect(rows.nth(0).locator(".katex").first()).toBeVisible();
  await expect(page.locator("[data-math-error]")).toHaveCount(0);
  await expect(rows.nth(1)).toContainText("Borrador: falta marcar la respuesta correcta");
  // FR-174: una pregunta que un estudiante ya vio no se edita, se copia.
  await expect(rows.nth(2).getByRole("button", { name: /^Copiar/ })).toBeVisible();

  await page.getByRole("searchbox").fill("limite");
  await expect(rows).toHaveCount(1);
});

test("se escribe con los botones de fórmula y se ve como el estudiante (spec 008 FR-175)", async ({ page }) => {
  const sent = await open(page);
  await page.getByRole("button", { name: "Trigonometría · 3" }).click();
  await page.getByRole("button", { name: "Crear pregunta" }).click();
  await page.getByLabel("Tema").selectOption("Razones trigonométricas");

  const statement = page.getByRole("textbox", { name: "Enunciado" });
  await statement.fill("¿Cuánto vale ");
  await page.getByRole("button", { name: "Fracción" }).click();
  await page.keyboard.type("1");
  await expect(statement).toHaveValue("¿Cuánto vale $\\frac{1}{}$");
  await statement.fill("¿Cuánto vale $\\sen 30°$?");

  await page.getByRole("textbox", { name: "Opción A" }).click();
  await page.getByRole("button", { name: "Raíz" }).click();
  await page.keyboard.type("3");
  await expect(page.getByRole("textbox", { name: "Opción A" })).toHaveValue("$\\sqrt{3}$");
  await page.getByRole("textbox", { name: "Opción B" }).fill("$\\frac{1}{2}$");
  await page.getByRole("button", { name: "Quitar la opción D" }).click();
  await page.getByRole("button", { name: "Quitar la opción C" }).click();
  await page.getByRole("button", { name: "Marcar B como la correcta" }).click();
  await page.getByRole("button", { name: "Fácil" }).click();

  const preview = page.getByRole("region", { name: "Así la ve el estudiante" });
  await expect(preview.locator(".katex")).toHaveCount(3);
  await expect(preview.locator("[data-math-error]")).toHaveCount(0);
  await expect(preview).toContainText("sen");

  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Mis preguntas" })).toBeVisible();
  expect(sent).toHaveLength(1);
  expect(sent[0].method).toBe("POST");
  expect(sent[0].question).toMatchObject({
    course_id: "trigonometria",
    topic: "Razones trigonométricas",
    options: ["$\\sqrt{3}$", "$\\frac{1}{2}$"],
    correct_index: 1,
    difficulty: 800,
    undrawn: false,
  });
});

test("la fórmula sin cerrar avisa y se cierra; incompleta queda en borrador (spec 008 FR-171, FR-175)", async ({ page }) => {
  const sent = await open(page, []);
  await page.getByRole("button", { name: "Crear pregunta" }).click();
  const statement = page.getByRole("textbox", { name: "Enunciado" });
  await statement.fill("La hipotenusa mide $\\sqrt{5^2 + 12^2$");
  await expect(page.getByText("Falta cerrar una llave.")).toBeVisible();
  await page.getByRole("button", { name: "Cerrarla" }).click();
  await expect(statement).toHaveValue("La hipotenusa mide $\\sqrt{5^2 + 12^2}$");
  await expect(page.getByText("Falta cerrar una llave.")).toHaveCount(0);

  await page.getByRole("textbox", { name: "Opción A" }).fill("$\\raiz{3}$");
  await expect(page.getByText("No conocemos el comando \\raiz.")).toBeVisible();

  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(page.getByText(/Es un borrador: falta marcar la respuesta correcta/)).toBeVisible();
  await expect(page.getByRole("heading", { name: "Editar pregunta" })).toBeVisible();
  expect(sent[0].question.undrawn).toBe(true);

  // Completarla cambia esa misma, no crea otra.
  await page.getByRole("button", { name: "Marcar A como la correcta" }).click();
  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Mis preguntas" })).toBeVisible();
  expect(sent.map((s) => s.method)).toEqual(["POST", "PUT"]);
});

test("la imagen se recorta en el navegador, con su tamaño y su descripción (spec 008 FR-173)", async ({ page }) => {
  const sent = await open(page);
  await page.getByRole("button", { name: "Trigonometría · 3" }).click();
  await page.getByRole("button", { name: /^Editar/ }).first().click();
  await page
    .getByLabel("Imagen de la pregunta")
    .setInputFiles({ name: "figura.png", mimeType: "image/png", buffer: await figure(page) });

  const dialog = page.getByRole("dialog", { name: "Ajustar la imagen" });
  await expect(dialog.getByText("La imagen se verá borrosa.")).toHaveCount(0);
  const corner = dialog.getByRole("button", { name: /Esquina superior izquierda/ });
  await corner.focus();
  for (let i = 0; i < 5; i += 1) await page.keyboard.press("ArrowRight");
  // Con el ratón, la esquina de abajo a la derecha sube un cuarto de la altura.
  const frame = (await dialog.locator(".ia-frame").boundingBox())!;
  await page.mouse.move(frame.x + frame.width - 8, frame.y + frame.height - 8);
  await page.mouse.down();
  await page.mouse.move(frame.x + frame.width - 8, frame.y + frame.height * 0.75 - 8, { steps: 4 });
  await page.mouse.up();
  await dialog.getByRole("button", { name: "Pequeña" }).click();
  await dialog.getByLabel("Descríbela para quien no puede verla").fill("Un rectángulo");
  await dialog.getByRole("button", { name: "Usar esta imagen" }).click();

  const shown = page.getByRole("region", { name: "Así la ve el estudiante" }).getByRole("img", { name: "Un rectángulo" });
  await expect(shown).toHaveClass(/qi-small/);
  expect((await shown.boundingBox())!.width).toBe(220);
  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Mis preguntas" })).toBeVisible();
  expect(sent[0].question).toMatchObject({ image_size: "small", image_alt: "Un rectángulo" });
  expect(sent[0].image!.width).toBe(1080); // 1200 menos cinco pasos del 2 %
  expect(Math.abs(sent[0].image!.height - 450)).toBeLessThanOrEqual(4);
});

test("una imagen muy pequeña avisa que se verá borrosa (spec 008 FR-173)", async ({ page }) => {
  await open(page);
  await page.getByRole("button", { name: "Crear pregunta" }).click();
  await page
    .getByLabel("Imagen de la pregunta")
    .setInputFiles({ name: "mini.png", mimeType: "image/png", buffer: await figure(page, 120, 60) });
  await expect(page.getByText("La imagen se verá borrosa.")).toBeVisible();
  await page.getByRole("button", { name: "Cancelar" }).click();
  await page
    .getByLabel("Imagen de la pregunta")
    .setInputFiles({ name: "rota.png", mimeType: "image/png", buffer: Buffer.from("no es una imagen") });
  await expect(page.getByText(/No pudimos leer esa imagen/)).toBeVisible();
});

test("una opción puede ser una imagen, y se ve como en el examen (spec 008 FR-176)", async ({ page }) => {
  const kept = `api/item-images/${"a".repeat(32)}`;
  await page.route("**/api/item-images/**", async (route) =>
    route.fulfill({ contentType: "image/png", body: await figure(page, 600, 400) }),
  );
  const drawn = { ...ITEM, options: [`![Una recta](${kept})`, "$2x$", "![x](https://example.com/a.png)"], correct_index: 0 };
  const sent = await open(page, [drawn]);
  await page.getByRole("button", { name: "Trigonometría · 1" }).click();
  await page.getByRole("button", { name: /^Editar/ }).click();
  const preview = page.getByRole("region", { name: "Así la ve el estudiante" });
  await expect(preview.getByRole("img", { name: "Una recta" })).toBeVisible();
  // Una dirección de otro sitio es texto: no carga nada.
  await expect(preview).toContainText("![x](https://example.com/a.png)");
  await page.getByRole("button", { name: "Quitar la opción C" }).click();

  // La imagen de una opción no elige ancho; la del enunciado sigue aparte.
  const choosing = page.waitForEvent("filechooser");
  await page.getByRole("button", { name: "Poner una imagen en la opción B" }).click();
  await (await choosing).setFiles({ name: "b.png", mimeType: "image/png", buffer: await figure(page) });
  const dialog = page.getByRole("dialog", { name: "Ajustar la imagen" });
  await expect(dialog.getByRole("button", { name: "Pequeña" })).toHaveCount(0);
  await dialog.getByLabel("Descríbela para quien no puede verla").fill("Un [rectángulo]");
  await dialog.getByRole("button", { name: "Usar esta imagen" }).click();
  await expect(preview.getByRole("img", { name: "Un rectángulo" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Poner una imagen", exact: false }).filter({ hasText: "arrastrarla" })).toBeVisible();

  await page.getByRole("button", { name: "Guardar", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Mis preguntas" })).toBeVisible();
  expect(sent[0].question).toMatchObject({
    options: [`![Una recta](${kept})`, "![Un rectángulo](nueva:0)"],
    correct_index: 0,
    undrawn: false,
  });
  expect(sent[0].image).toEqual({ width: 1200, height: 600 });
});

test("la imagen pegada en una opción es de esa opción, y se quita sola (spec 008 FR-176)", async ({ page }) => {
  await open(page, []);
  await page.getByRole("button", { name: "Crear pregunta" }).click();
  const field = page.getByRole("textbox", { name: "Opción C" });
  await field.evaluate(async (node) => {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 400;
    const blob = await new Promise<Blob>((done) => canvas.toBlob((b) => done(b!)));
    const data = new DataTransfer();
    data.items.add(new File([blob], "c.png", { type: "image/png" }));
    node.dispatchEvent(new ClipboardEvent("paste", { clipboardData: data, bubbles: true, cancelable: true }));
  });
  await page.getByRole("button", { name: "Usar esta imagen" }).click();
  await expect(field).toHaveCount(0);
  await page.getByRole("button", { name: "Ajustar la imagen de la opción C" }).click();
  await page.getByRole("button", { name: "Cancelar" }).click();
  await page.getByRole("button", { name: "Quitar la imagen de la opción C" }).click();
  await expect(field).toHaveValue("");
});

test("en el celular se escribe y se ve en dos pestañas, sin salirse del ancho (spec 008 FR-175)", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await open(page);
  await page.getByRole("button", { name: "Trigonometría · 3" }).click();
  await page.getByRole("button", { name: /^Editar/ }).first().click();
  const preview = page.getByRole("region", { name: "Así la ve el estudiante" });
  await expect(preview).toBeHidden();
  const wide = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  expect(await wide()).toBeLessThanOrEqual(0);
  await page.getByRole("button", { name: "Ver", exact: true }).click();
  await expect(preview).toBeVisible();
  await expect(page.getByRole("textbox", { name: "Enunciado" })).toBeHidden();
  expect(await wide()).toBeLessThanOrEqual(0);
});

test("descartar cambios se confirma, y borrar una pregunta la saca de la lista (spec 008 FR-174)", async ({ page }) => {
  await open(page, [ITEM]);
  await page.getByRole("button", { name: "Trigonometría · 1" }).click();
  await page.getByRole("button", { name: /^Editar/ }).click();
  await page.getByRole("textbox", { name: "Enunciado" }).fill("Otro texto");
  page.once("dialog", (dialog) => dialog.dismiss());
  await page.getByRole("button", { name: "Mis preguntas" }).click();
  await expect(page.getByRole("heading", { name: "Editar pregunta" })).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Borrar pregunta" }).click();
  await expect(page.locator(".mi-row")).toHaveCount(0);
});

test("una pregunta ya presentada se borra desde la lista (spec 008 FR-177)", async ({ page }) => {
  await open(page);
  await page.getByRole("button", { name: "Trigonometría · 3" }).click();
  const used = page.locator(".mi-row").filter({ hasText: "Ya presentada" });
  // Las demás se borran al abrirlas.
  await expect(page.getByRole("button", { name: /^Borrar la pregunta/ })).toHaveCount(1);
  const messages: string[] = [];
  const answers = [false, true, true];
  page.on("dialog", (dialog) => {
    messages.push(dialog.message());
    return answers.shift() ? dialog.accept() : dialog.dismiss();
  });
  const remove = used.getByRole("button", { name: /^Borrar/ });
  await remove.click();
  await expect(used).toHaveCount(1);
  expect(messages[0]).toContain("Los resultados de los exámenes no cambian");

  // Si un examen sin empezar la lleva, el servidor dice cuál y la pregunta se queda.
  const refused = "Está en el examen «Quiz 2»: quítala de ahí o archiva el examen.";
  await page.route("**/api/teacher/my-items/DOC-3", (route) =>
    route.fulfill({ status: 409, json: { detail: refused } }),
  );
  await remove.click();
  await expect(page.getByRole("alert")).toHaveText(refused);
  await page.unroute("**/api/teacher/my-items/DOC-3");
  await remove.click();
  await expect(used).toHaveCount(0);
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("el examen toma preguntas de Oulad y propias (spec 008 FR-172)", async ({ page }) => {
  const catalogue = [
    { id: "b1", content: "Pregunta del banco", difficulty: 900, topic: "Identidades", tags: [], own: false },
    { id: "DOC-1", content: ITEM.content, difficulty: 800, topic: ITEM.topic, tags: [], own: true },
  ];
  await page.route("**/api/teacher/**", (route) => route.fulfill({ json: [] }));
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ json: [{ id: TRIG.id, name: TRIG.name, block: "Colegio" }] }),
  );
  await page.route("**/api/teacher/items?*", (route) => route.fulfill({ json: catalogue }));
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/exams");
  await page.locator(".view-tabs").getByRole("button", { name: "Crear examen" }).click();

  await expect(page.locator(".ex-item")).toHaveCount(1);
  await page.locator(".ex-item").click();
  await page.locator(".ex-catalog").getByRole("button", { name: "Mis preguntas" }).click();
  await expect(page.locator(".ex-item")).toHaveCount(1);
  await expect(page.locator(".ex-item .katex").first()).toBeVisible();
  await page.locator(".ex-item").click();
  await expect(page.locator(".ex-selected")).toContainText("Preguntas seleccionadas: 2 · 1 de Oulad y 1 tuya");
});
