import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * The screens review before class (the team's teacher, 2026-12-23: Oulad in class from
 * 2027-01-18): what works but gets in the way in use. Spec 008 UC (FR-135 … FR-138): practising a
 * route step says which step it is and leads back to the route, a reload keeps the practice, the
 * phone's bottom bar carries «Mapa», a route course opens on its route. Spec 001 UC (FR-028y,
 * FR-028z): the courses screen opens on the student's enrolments and leaving a course asks first,
 * never for the course of their group. Spec 004 UC (FR-098, FR-099): the sign-in screen says what
 * goes in the user field, ignores spaces around it, and shows no button that does nothing. Spec 006
 * UC (FR-136): the console lists first who needs attention. The API is mocked.
 */

const json = (page: Page, url: string, body: unknown) =>
  page.route(url, (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) }),
  );

const step = (over: Record<string, unknown>) => ({
  kind: "subtopic",
  unit: "N1",
  unit_title: "Ángulos",
  topic: "Ángulos",
  subtopic: "",
  objective: "",
  prerequisites: [],
  item_count: 8,
  answers: 0,
  correct: 0,
  state: "available",
  ficha: null,
  lesson: null,
  ...over,
});

const routeWith = (firstState: string, answers: number, correct: number) => [
  step({
    step_id: "T10.A1",
    title: "Grados y radianes",
    subtopic: "grados y radianes",
    objective: "Pasa ángulos de grados a radianes",
    state: firstState,
    answers,
    correct,
  }),
  step({ step_id: "T10.A2", title: "Arco y sector", subtopic: "arco y sector", state: "available" }),
];

const COURSES = [
  { id: "trigonometria", name: "Trigonometría", block: "Colegio", enrolled: true, group_id: 4, diagnostic_done: true },
];

/** A Trigonometría student whose map is the route; `completeAfterAnswer` completes the first step. */
async function mockRouteStudent(page: Page, { completeAfterAnswer = false } = {}) {
  await mockStudentApi(page);
  await json(page, "**/api/student/courses", COURSES);
  let answered = false;
  await page.route("**/api/student/answer", (route) => {
    answered = true;
    return route.fulfill({
      json: { is_correct: true, elo_before: 1000, elo_after: 1016, rd_after: 335, delta_elo: 16, elo_valid: true, cog_data: {} },
    });
  });
  await page.route("**/api/student/map/*", (route) =>
    route.fulfill({
      json: {
        course_id: "trigonometria",
        course_name: "Trigonometría",
        diagnostic_done: true,
        nodes: [],
        route: answered && completeAfterAnswer ? routeWith("completed", 5, 4) : routeWith("current", 4, 3),
      },
    }),
  );
  await injectAuth(page);
}

async function practiseFirstStep(page: Page) {
  await page.goto("/student/course/trigonometria/map");
  await page.locator('.map-nodes button.node[title="Grados y radianes"]').click();
  await page.getByRole("dialog").getByRole("button", { name: "Practicar" }).click();
  await expect(page).toHaveURL("/student");
}

test.describe("Pantallas para la clase — estudiante (spec 008 UC)", () => {
  test("la práctica de un paso dice qué paso es y vuelve a la ruta sin salir de la materia (FR-135)", async ({ page }) => {
    await mockRouteStudent(page);
    await practiseFirstStep(page);

    const bar = page.getByTestId("route-step-bar");
    await expect(bar).toContainText("Paso de la ruta · Ángulos");
    await expect(bar).toContainText("Grados y radianes");
    await expect(bar).toContainText("Respuestas: 4 · correctas: 3.");
    await expect(bar).toContainText("Se completa con 4 aciertos en 5 respuestas seguidas.");
    await expect(page.getByText("← Cambiar materia")).toHaveCount(0);

    await bar.getByRole("button", { name: "Volver a la ruta", exact: true }).click();
    await expect(page).toHaveURL("/student/course/trigonometria/map");
  });

  test("al completar el paso avisa y ofrece el siguiente (FR-135)", async ({ page }) => {
    await mockRouteStudent(page, { completeAfterAnswer: true });
    const asked: Record<string, unknown>[] = [];
    await page.route("**/api/student/next-question", async (route) => {
      asked.push(route.request().postDataJSON());
      await route.fulfill({
        json: {
          item: { id: `it-${asked.length}`, content: "¿Cuánto es $2 + 2$?", difficulty: 1000, topic: "Ángulos", options: ["3", "4", "5", "6"], tags: [] },
          status: "ok",
        },
      });
    });
    await practiseFirstStep(page);
    await expect(page.getByTestId("route-step-done")).toHaveCount(0);

    await page.getByRole("button", { name: "Opción B", exact: true }).click();
    await page.getByRole("button", { name: "Enviar respuesta" }).click();

    const bar = page.getByTestId("route-step-bar");
    await expect(bar).toContainText("¡Paso completado!");
    await bar.getByRole("button", { name: "Siguiente paso: Arco y sector" }).click();
    await expect(bar).toContainText("Arco y sector");
    await expect.poll(() => asked.at(-1)).toMatchObject({ course_id: "trigonometria", subtopic: "arco y sector" });
  });

  test("una recarga sigue en la misma práctica y conserva «Mapa» (FR-136)", async ({ page }) => {
    await mockRouteStudent(page);
    await practiseFirstStep(page);

    await page.reload();

    await expect(page).toHaveURL("/student");
    await expect(page.getByTestId("route-step-bar")).toContainText("Grados y radianes");
    await expect(page.locator(".tc-nav").getByRole("link", { name: /Mapa/ })).toHaveAttribute(
      "href",
      "/student/course/trigonometria/map",
    );
  });

  test("en el celular, con una materia abierta, «Mapa» va en la barra de abajo (FR-137)", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockRouteStudent(page);
    await page.goto("/student/courses");
    const bottom = page.locator(".tc-mobnav");
    await expect(bottom.getByRole("link", { name: /Liga/ })).toBeVisible();
    await expect(bottom.getByRole("link", { name: /Mapa/ })).toHaveCount(0);

    await practiseFirstStep(page);

    await expect(bottom.getByRole("link", { name: /Mapa/ })).toBeVisible();
    await expect(bottom.getByRole("link", { name: /Liga/ })).toHaveCount(0);
    await bottom.getByRole("link", { name: /Mapa/ }).click();
    await expect(page).toHaveURL("/student/course/trigonometria/map");
  });

  test("con el diagnóstico hecho, entrar a una materia con ruta abre la ruta (FR-138)", async ({ page }) => {
    await mockRouteStudent(page);
    await page.goto("/student/courses");

    await page.locator("article").filter({ hasText: "Trigonometría" }).getByRole("button", { name: "Continuar mi ruta" }).click();

    await expect(page).toHaveURL("/student/course/trigonometria/map");
    await expect(page.getByText(/Diagnóstico de .* completado/)).toHaveCount(0);
  });
});

test.describe("Materias para la clase (spec 001 UC)", () => {
  test("con matrículas abre en «Mis matrículas»; sin ninguna, en «Explorar» (FR-028y)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/courses", [
      ...COURSES,
      { id: "geometria", name: "Geometría", block: "Colegio", enrolled: false, in_catalogue: true, enrollable: true },
    ]);
    await injectAuth(page);
    await page.goto("/student/courses");

    await expect(page.getByRole("button", { name: /Mis materias/ })).toHaveClass(/on/);
    await expect(page.locator("article").filter({ hasText: "Geometría" })).toHaveCount(0);

    await json(page, "**/api/student/courses", [
      { id: "geometria", name: "Geometría", block: "Colegio", enrolled: false, in_catalogue: true, enrollable: true },
    ]);
    await page.reload();
    await expect(page.getByRole("button", { name: "Explorar" })).toHaveClass(/on/);
    await expect(page.locator("article").filter({ hasText: "Geometría" })).toBeVisible();
  });

  test("la materia del grupo no tiene «Salir»; otra lo pregunta antes (FR-028z)", async ({ page }) => {
    await mockStudentApi(page);
    await json(page, "**/api/student/courses", [
      ...COURSES,
      { id: "geometria", name: "Geometría", block: "Colegio", enrolled: true, in_catalogue: true },
    ]);
    const left: string[] = [];
    await page.route("**/api/student/enroll/*", (route) => {
      if (route.request().method() === "DELETE") left.push(route.request().url());
      return route.fulfill({ status: 204, body: "" });
    });
    await injectAuth(page);
    await page.goto("/student/courses");

    const group = page.locator("article").filter({ hasText: "Trigonometría" });
    const other = page.locator("article").filter({ hasText: "Geometría" });
    await expect(group.getByRole("button", { name: "Salir" })).toHaveCount(0);

    await other.getByRole("button", { name: "Salir" }).click();
    await expect(other).toContainText("¿Salir de Geometría? Dejarás de verla en tus materias.");
    await other.getByRole("button", { name: "Cancelar" }).click();
    expect(left).toHaveLength(0);
    await expect(other.getByRole("button", { name: "Salir" })).toBeVisible();

    await other.getByRole("button", { name: "Salir" }).click();
    await other.getByRole("button", { name: "Sí, salir" }).click();
    await expect.poll(() => left.length).toBe(1);
  });
});

test.describe("Ingreso para la clase (spec 004 UC)", () => {
  test("dice qué va en el usuario, no lo corrige el teclado y quita los espacios (FR-098)", async ({ page }) => {
    let sent: Record<string, unknown> | null = null;
    await mockStudentApi(page);
    await page.route("**/api/auth/login", (route) => {
      sent = route.request().postDataJSON();
      return route.fulfill({ status: 401, json: { detail: "Credenciales inválidas o usuario inactivo." } });
    });
    await page.goto("/login");

    const user = page.getByLabel("Usuario o correo");
    // Spec 004 FR-103: the line sits under the title and still describes the field.
    await expect(user).toHaveAccessibleDescription("Tu usuario y tu primera contraseña son tu número de documento.");
    await expect(user).toHaveAttribute("autocapitalize", "none");
    await expect(user).toHaveAttribute("autocorrect", "off");

    await user.fill(" 1023456789 ");
    await page.getByLabel("Contraseña", { exact: true }).fill(" clave ");
    await page.getByRole("button", { name: "Entrar", exact: true }).click();
    await expect.poll(() => sent).toMatchObject({ username: "1023456789", password: " clave " });
  });

  test("no muestra botones de Google ni Microsoft, que aún no existen (FR-099)", async ({ page }) => {
    await mockStudentApi(page);
    await page.goto("/login");
    await expect(page.getByRole("button", { name: "Entrar", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Google" })).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Microsoft" })).toHaveCount(0);
  });
});

test.describe("Consola docente para la clase (spec 006 UC)", () => {
  test("la lista abre con quien necesita atención primero (FR-136)", async ({ page }) => {
    const row = (user_id: number, name: string, display_rating: number) => ({
      user_id,
      name,
      education_level: "colegio",
      group_id: 1,
      group_name: "10-1",
      display_rating,
      rank_label: "Plata I",
      total_attempts: 20,
      accuracy: 0.7,
      last_activity: "2027-01-18",
      last_answer_at: "2027-01-18T14:00:00Z",
    });
    const figures = {
      n: 3,
      mean: 1000,
      accuracy: 70,
      attempts: 60,
      attention: [7],
      attention_reasons: { "7": { reason: "stuck", step: "Grados y radianes" } },
      ranking: [],
      histogram: [],
      basis: { kind: "linked_courses" },
    };
    await page.route("**/api/teacher/**", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
    );
    await page.route("**/api/teacher/metrics*", (route) => route.fulfill({ json: {} }));
    await json(page, "**/api/teacher/groups", [{ group_id: 1, name: "10-1", course_id: "trigonometria", student_count: 3 }]);
    await json(page, "**/api/teacher/dashboard*", {
      students: [row(5, "Ana", 1300), row(6, "Bea", 1100), row(7, "Caro", 900)],
      groups: [{ group_id: 1, name: "10-1", course_id: "trigonometria", student_count: 3 }],
      summary: { ...figures, groups: { "1": figures } },
    });
    await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher");

    await expect(page.getByRole("combobox", { name: "Ordenar estudiantes" })).toHaveValue("attn");
    const rows = page.locator(".stu-row:not(.head)");
    await expect(rows).toHaveCount(3);
    await expect(rows.nth(0)).toContainText("Caro");
    await expect(rows.nth(1)).toContainText("Ana");
    await expect(rows.nth(2)).toContainText("Bea");
  });
});
