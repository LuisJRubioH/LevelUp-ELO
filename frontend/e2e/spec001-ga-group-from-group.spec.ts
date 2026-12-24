import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 001 GA (FR-028x): in a group's panel the teacher adds the students of another of their
 * groups — the same class in a second subject — and reads how many joined.
 */

const GROUPS = [
  { group_id: 1, name: "10-1 Trigonometría", course_id: "trigonometria", student_count: 35 },
  { group_id: 2, name: "10-1 Cálculo", course_id: "precalculo_calculo", student_count: 0 },
];

test("la docente agrega los estudiantes de otro de sus grupos (US12-AS1, FR-028x)", async ({ page }) => {
  const asked: string[] = [];
  await page.route("**/api/teacher/**", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
  );
  await page.route("**/api/teacher/groups", (route) => route.fulfill({ json: GROUPS }));
  await page.route("**/api/teacher/dashboard*", (route) =>
    route.fulfill({
      json: {
        students: [],
        groups: GROUPS,
        summary: {
          n: 0,
          mean: null,
          accuracy: null,
          attempts: 0,
          attention: [],
          ranking: [],
          histogram: [],
          basis: { kind: "linked_courses" },
          groups: {},
        },
      },
    }),
  );
  await page.route("**/api/teacher/groups/2/invitations", (route) =>
    route.fulfill({ json: { ttl_days: 30, invitations: [] } }),
  );
  await page.route("**/api/teacher/groups/2/members/from/1", (route) => {
    asked.push(route.request().method());
    return route.fulfill({ json: { added: 33, already: 2, skipped: 0 } });
  });
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/groups");
  await page.locator(".grp-card").filter({ hasText: "10-1 Cálculo" }).click();

  const panel = page.getByRole("region", { name: "Agregar estudiantes de otro grupo" });
  await panel.getByLabel("Grupo de origen").selectOption({ label: "10-1 Trigonometría" });
  await panel.getByRole("button", { name: "Agregar" }).click();
  await expect(panel.getByRole("status")).toHaveText("Se agregaron 33 estudiantes, 2 ya estaban.");
  expect(asked).toEqual(["POST"]);
});
