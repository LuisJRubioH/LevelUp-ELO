import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi } from "./helpers/auth";

/**
 * Spec 008 FC (FR-087): the card's screen draws the math of every part, the typical
 * mistake's title included («Error típico: usar $f(a)$ como pendiente»).
 */
test("el título del error típico dibuja su matemática, sin signos $", async ({ page }) => {
  await mockStudentApi(page);
  await page.route("**/api/student/fichas/*/*", (route) =>
    route.fulfill({
      json: {
        id: "C11.D2",
        course_id: "precalculo_calculo",
        title: "Definición y recta tangente",
        topic: "La derivada",
        subtopic: "definición y recta tangente",
        purpose: "Vas a hallar la pendiente de la tangente.",
        prerequisites: "Tasa media e instantánea.",
        idea: [{ kind: "p", text: "La derivada de $f$ en $a$." }],
        example: [{ kind: "p", text: "Con $f(x)=3x^2-x$." }],
        error: {
          title: "usar $f(a)$ como pendiente",
          quote: "«$y-10=10(x-2)$».",
          body: [{ kind: "p", text: "**Corrección:** la pendiente es $f'(2)$." }],
        },
      },
    }),
  );
  await injectAuth(page);
  await page.goto("/student/course/precalculo_calculo/ficha/C11.D2");
  const heading = page.locator(".fv-error h3");
  await expect(heading).toContainText("Error típico");
  await expect(heading.locator(".katex")).toHaveCount(1);
  await expect(heading).not.toContainText("$");
});
