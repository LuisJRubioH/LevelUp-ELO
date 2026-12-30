import type { Page, Request } from "@playwright/test";
import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * The teacher's screens work better before class (the team's teacher, 2026-12-26: «ataquemos el
 * funcionamiento»), without touching their look. Spec 001 UD (FR-051, FR-052): every unused
 * code is copied at once and a code is revoked only after asking; groups show the course's name
 * and a new group opens. Spec 006 UD (FR-138 … FR-140): assigning with no start asks first and says
 * what it did, the exam list opens on a course of her groups; the dashboard's figures follow the
 * chosen group, weakest topics come first and a row opens the profile; the queue hides the AI's
 * score and a photo opens at full size. Spec 007 UD (FR-085): an exhibition ends in the teacher's
 * clock and only after asking. The API is mocked.
 */

const GROUP = { group_id: 7, name: "10-1", course_id: "trigonometria", student_count: 2 };
const COURSES = [
  { id: "algebra", name: "Álgebra", block: "Colegio" },
  { id: "trigonometria", name: "Trigonometría", block: "Colegio" },
];

async function teacherBase(page: Page) {
  await page.route("**/api/teacher/**", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
  );
  await page.route("**/api/teacher/dashboard*", (route) =>
    route.fulfill({ status: 200, json: { students: [], groups: [] } }),
  );
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await page.route("**/api/teacher/courses", (route) => route.fulfill({ json: COURSES }));
  await page.route("**/api/teacher/groups", (route) => route.fulfill({ json: [GROUP] }));
}

test.describe("Grupos e invitaciones (spec 001 UD)", () => {
  test("copia todos los códigos sin usar de una vez (FR-051)", async ({ page, context }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await teacherBase(page);
    await page.route("**/api/teacher/groups/7/invitations", (route) =>
      route.fulfill({
        json: {
          ttl_days: 30,
          invitations: [
            { id: 1, token: "AAAAA-11111", status: "unused", created_at: "2026-12-26 10:00:00", expires_at: "2027-01-25 10:00:00", used_at: null, used_by_name: null },
            { id: 2, token: "BBBBB-22222", status: "unused", created_at: "2026-12-26 10:00:00", expires_at: "2027-01-25 10:00:00", used_at: null, used_by_name: null },
            { id: 3, token: "CCCCC-33333", status: "used", created_at: "2026-12-26 10:00:00", expires_at: "2027-01-25 10:00:00", used_at: "2026-12-26 11:00:00", used_by_name: "Ana" },
          ],
        },
      }),
    );
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/groups");
    await page.getByRole("heading", { name: "10-1" }).click();

    const panel = page.getByRole("region", { name: "Invitaciones" });
    await panel.getByRole("button", { name: "Copiar los 2 sin usar" }).click();
    await expect(panel.getByRole("button", { name: "✓ Copiados" })).toBeVisible();
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe("AAAAA-11111\nBBBBB-22222");
  });

  test("el grupo muestra el nombre del curso y uno nuevo se abre al crearlo (FR-052)", async ({ page }) => {
    await teacherBase(page);
    const created = { group_id: 8, name: "10-2", course_id: "trigonometria", student_count: 0 };
    let groups = [GROUP];
    await page.route("**/api/teacher/groups", (route) => {
      if (route.request().method() === "POST") {
        groups = [GROUP, created];
        return route.fulfill({ status: 201, json: created });
      }
      return route.fulfill({ json: groups });
    });
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/groups");

    const card = page.locator(".grp-card").filter({ hasText: "10-1" });
    await expect(card.getByText("Trigonometría")).toBeVisible();
    await expect(card.getByText("trigonometria", { exact: true })).toHaveCount(0);

    await page.getByRole("button", { name: "Crear grupo", exact: true }).click();
    const modal = page.getByRole("dialog", { name: "Crear grupo" });
    await modal.getByLabel("Nombre del grupo").fill("10-2");
    await modal.getByLabel("Curso").selectOption("trigonometria");
    await modal.getByRole("button", { name: "Crear grupo", exact: true }).click();
    await expect(page.getByRole("dialog", { name: "Grupo 10-2" })).toBeVisible();
  });
});

const TEMPLATE = {
  id: 1,
  teacher_id: 1,
  course_id: "trigonometria",
  title: "Diagnóstico 10-1",
  time_limit_min: 15,
  item_ids: ["a"],
  archived: false,
  created_at: "2026-12-26",
  assigned: false,
  locked: false,
  open_questions: [],
  max_attempts: 1,
  practice: true,
  open_weight: 0,
};

test.describe("Asignar exámenes (spec 006 FR-138)", () => {
  test("la lista abre en el curso de sus grupos; sin inicio, asignar pregunta antes y dice lo que hizo (FR-138)", async ({ page }) => {
    await teacherBase(page);
    const listed: string[] = [];
    const posted: Request[] = [];
    await page.route("**/api/teacher/exam-templates?*", (route) => {
      listed.push(new URL(route.request().url()).searchParams.get("course_id") ?? "");
      return route.fulfill({ json: [TEMPLATE] });
    });
    await page.route("**/api/teacher/exam-templates/1/assignments", (route) => {
      if (route.request().method() === "POST") {
        posted.push(route.request());
        return route.fulfill({
          status: 201,
          json: [{ id: 3, template_id: 1, group_id: 7, group_name: "10-1", starts_at: null, ends_at: null, created_at: "2026-12-26" }],
        });
      }
      return route.fulfill({ json: [] });
    });
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/exams");

    await expect(page.getByRole("combobox").first()).toHaveValue("trigonometria");
    // The list is fetched after the course is chosen: wait for that request, not just the select.
    await expect.poll(() => listed[0]).toBe("trigonometria");

    await page.locator(".ex-card").filter({ hasText: "Diagnóstico 10-1" }).getByRole("button", { name: "Asignar" }).click();
    const dialog = page.getByRole("dialog", { name: "Asignar examen" });
    await dialog.getByRole("checkbox").check();

    page.once("dialog", (d) => {
      expect(d.message()).toContain("queda abierto ya para 10-1");
      return d.dismiss();
    });
    await dialog.getByRole("button", { name: "Guardar asignación" }).click();
    expect(posted).toHaveLength(0);

    page.once("dialog", (d) => d.accept());
    await dialog.getByRole("button", { name: "Guardar asignación" }).click();
    await expect(dialog.getByRole("status")).toHaveText("Listo: asignado a 10-1.");
    expect(posted).toHaveLength(1);
  });
});

const FIG_ALL = {
  n: 3,
  mean: 1100,
  accuracy: 70,
  attempts: 30,
  attention: [],
  ranking: [
    { user_id: 5, rank: 1, display_rating: 1200, rank_label: "Oro I" },
    { user_id: 6, rank: 2, display_rating: 1100, rank_label: "Oro II" },
  ],
  histogram: [],
  basis: { kind: "linked_courses" },
};
const FIG_GROUP = { ...FIG_ALL, n: 2, mean: 1150, accuracy: 55, ranking: FIG_ALL.ranking };

const stu = (user_id: number, name: string) => ({
  user_id,
  name,
  education_level: "colegio",
  group_id: 7,
  group_name: "10-1",
  display_rating: 1200,
  rank_label: "Oro I",
  total_attempts: 10,
  accuracy: 0.7,
  last_activity: "2026-12-26",
});

test.describe("Panel (spec 006 FR-139)", () => {
  test.beforeEach(async ({ page }) => {
    await teacherBase(page);
    await page.route("**/api/teacher/dashboard*", (route) =>
      route.fulfill({
        json: {
          students: [stu(5, "Ana"), stu(6, "Bea")],
          groups: [{ ...GROUP, course_name: "Trigonometría" }],
          summary: { ...FIG_ALL, groups: { "7": FIG_GROUP } },
        },
      }),
    );
    await page.route("**/api/teacher/metrics*", (route) =>
      route.fulfill({
        json: {
          total_attempts: 30,
          avg_time_seconds: 40,
          abandonment_rate: 0,
          topic_stats: [
            { topic: "Ángulos", attempts: 10, accuracy: 0.9, avg_time: 30 },
            { topic: "Identidades", attempts: 10, accuracy: 0.3, avg_time: 50 },
          ],
          daily_attempts: [],
          hourly_distribution: [],
        },
      }),
    );
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher");
  });

  test("con un grupo elegido, las cifras son las de ese grupo (FR-139)", async ({ page }) => {
    const card = (label: string) => page.locator(".stat-card").filter({ hasText: label });
    await expect(card("ELO promedio")).toContainText("1100");
    await page.locator(".topic-chip").filter({ hasText: "10-1" }).click();
    await expect(card("ELO promedio")).toContainText("1150");
    await expect(card("Acierto promedio")).toContainText("55%");
    await expect(card("Estudiantes")).toContainText("2");
  });

  test("los temas más flojos van primero y la fila abre el perfil (FR-139)", async ({ page }) => {
    await page.locator(".stu-row").filter({ hasText: "Bea" }).locator(".stu-id").click();
    await expect(page.getByRole("dialog", { name: "Perfil de Bea" })).toBeVisible();
    await page.goto("/teacher");
    await page.getByRole("button", { name: /Métricas/ }).click();
    const card = page.locator(".metric-card").filter({ hasText: "Dominio por tópico" });
    await expect(card).toContainText("Identidades");
    const text = await card.innerText();
    expect(text.indexOf("Identidades")).toBeLessThan(text.indexOf("Ángulos"));
  });
});

const PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=",
  "base64",
);

test.describe("Procedimientos (spec 006 FR-140)", () => {
  test("la cola no muestra el puntaje de la IA y la foto se abre en tamaño completo (FR-140)", async ({ page }) => {
    await teacherBase(page);
    await page.route("**/api/teacher/procedures", (route) =>
      route.fulfill({
        json: [
          {
            submission_id: 7,
            student_id: 11,
            student_name: "ana_g",
            item_id: "trig_q1",
            item_content: "Halla el seno de 30°",
            ai_score: 83,
            status: "PENDING_TEACHER_VALIDATION",
            created_at: "2026-12-26 12:00:00",
            has_image: true,
          },
        ],
      }),
    );
    await page.route("**/api/teacher/procedures/7/image", (route) =>
      route.fulfill({ status: 200, contentType: "image/png", body: PNG }),
    );
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/procedures");

    await expect(page.locator(".pq-ai")).toHaveCount(0);
    await expect(page.locator("img.pd-image")).toBeVisible();
    await expect(page.getByRole("link", { name: "Abrir la foto en tamaño completo" })).toBeVisible();
  });
});

test.describe("Exhibición de la Liga (spec 007 FR-085)", () => {
  test("dice la hora de cierre en el reloj de la docente y pregunta antes de terminar (FR-085)", async ({ page }) => {
    await teacherBase(page);
    const closed: string[] = [];
    await page.route("**/api/teacher/league/exhibitions", (route) =>
      route.fulfill({
        json: {
          exhibitions: [
            { id: 5, course_id: "trigonometria", teacher_id: 1, title: "Final", starts_at: "2027-01-20 16:00:00", ends_at: "2027-01-20 18:00:00", open: true },
          ],
        },
      }),
    );
    await page.route("**/api/teacher/league/exhibitions/5", (route) => {
      closed.push(route.request().method());
      return route.fulfill({ status: 204, body: "" });
    });
    await injectAuth(page, MOCK_TEACHER);
    await page.goto("/teacher/groups");
    await page.getByRole("button", { name: /Exhibición de la Liga/ }).click();
    const list = page.getByRole("list", { name: "Exhibiciones" });
    // 18:00 UTC is 1:00 p. m. in Bogotá (the test browser's zone), never «UTC».
    await expect(list).not.toContainText("UTC");
    await expect(list).toContainText(/1:00|13:00/);

    page.once("dialog", (d) => d.dismiss());
    await list.getByRole("button", { name: "Terminar" }).click();
    expect(closed).toHaveLength(0);
  });
});
