import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 004 TR (FR-097): from a student's panel the teacher, after confirming, gets a temporary
 * password shown once.
 */

test("la docente restablece la contraseña de su estudiante (US11-AS1, FR-097)", async ({ page }) => {
  await page.route("**/api/teacher/**", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: "[]" }),
  );
  await page.route("**/api/teacher/metrics*", (route) => route.fulfill({ json: {} }));
  await page.route("**/api/teacher/dashboard*", (route) =>
    route.fulfill({
      json: {
        students: [
          {
            user_id: 7,
            name: "Camila",
            education_level: "colegio",
            group_id: 1,
            group_name: "10-1",
            display_rating: 1000,
            rank_label: "Plata I",
            total_attempts: 3,
            accuracy: 0.6,
            last_activity: "2027-01-18",
          },
        ],
        groups: [{ group_id: 1, name: "10-1", course_id: "trigonometria", student_count: 1 }],
      },
    }),
  );
  await page.route("**/api/teacher/student/7/reset-password", (route) =>
    route.fulfill({ json: { user_id: 7, temporary_password: "Kx7pQ2mN9rTz" } }),
  );
  await page.route("**/api/student/exam/pending", (route) => route.fulfill({ json: [] }));
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher");
  await page.getByTitle("Ver perfil").click();

  page.once("dialog", (dialog) => dialog.accept());
  const section = page.locator(".sd-section").filter({ hasText: "Contraseña" });
  await section.getByRole("button", { name: "Restablecer" }).click();
  await expect(section.getByRole("status")).toContainText("Kx7pQ2mN9rTz");
});
