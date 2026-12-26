import { test, expect } from "./fixtures";
import { injectAuth, mockStudentApi, MOCK_TEACHER } from "./helpers/auth";

/**
 * Spec 007 EX (FR-080, FR-082, FR-083): the teacher opens the League's exhibition of a subject; its
 * students see it beside the usual search, enter its queue, and are told the match does not count.
 */

test("el estudiante ve la exhibición abierta, entra a su cola y sabe que no cuenta para el ELO", async ({ page }) => {
  const frames: Record<string, unknown>[] = [];
  await mockStudentApi(page);
  await page.route("**/api/student/pvp/history**", (route) =>
    route.fulfill({ json: { matches: [], has_more: false } }),
  );
  await page.route("**/api/student/league/exhibition?*", (route) =>
    route.fulfill({ json: { open: true, title: "Final · exhibición", ends_at: "2027-09-20 18:00:00" } }),
  );
  await page.routeWebSocket("**/api/ws/pvp/**", (ws) => {
    ws.onMessage((raw) => {
      const msg = JSON.parse(String(raw));
      frames.push(msg);
      if ("token" in msg) {
        ws.send(
          JSON.stringify({
            type: "game_start",
            match_id: 9,
            items: [{ id: "i1", content: "¿Cuánto es $2+2$?", options: ["4", "5"], topic: "Suma" }],
            opponent: { name: "rival de otra institución", elo: null },
            duration_seconds: 180,
            rated: false,
            unrated_reason: "exhibition",
          }),
        );
      }
    });
  });
  await injectAuth(page);
  await page.goto("/student/league");

  await page.locator("select.pv-select").selectOption("calculo");
  const panel = page.getByRole("region", { name: "Exhibición" });
  await expect(panel).toContainText("Final · exhibición");
  await panel.getByRole("button", { name: "Jugar la exhibición" }).click();

  await expect(page.getByText("Partida de exhibición: no cuenta para tu ELO")).toBeVisible();
  expect(frames[0]).toMatchObject({ exhibition: true });
});

test("la docente abre una exhibición de una de sus materias y la termina", async ({ page }) => {
  const opened: Record<string, unknown>[] = [];
  let exhibitions: object[] = [];
  await page.route("**/api/teacher/**", (route) => route.fulfill({ status: 200, json: [] }));
  await page.route("**/api/teacher/groups", (route) =>
    route.fulfill({ json: [{ group_id: 1, name: "Olimpiada 8.°", course_id: "olimpiada_8", student_count: 12 }] }),
  );
  await page.route("**/api/teacher/courses", (route) =>
    route.fulfill({ json: [{ id: "olimpiada_8", name: "Olimpiada 8.°", block: "Semillero" }] }),
  );
  await page.route("**/api/teacher/dashboard*", (route) => route.fulfill({ json: { students: [], summary: null } }));
  await page.route("**/api/teacher/league/exhibitions", (route) => {
    if (route.request().method() === "POST") {
      opened.push(route.request().postDataJSON());
      exhibitions = [
        { id: 5, course_id: "olimpiada_8", teacher_id: 2, title: "Final", starts_at: "2027-09-20 16:00:00", ends_at: "2027-09-20 18:00:00", open: true },
      ];
      return route.fulfill({ status: 201, json: exhibitions[0] });
    }
    return route.fulfill({ json: { exhibitions } });
  });
  await page.route("**/api/teacher/league/exhibitions/5", (route) => {
    exhibitions = [{ ...(exhibitions[0] as object), open: false }];
    return route.fulfill({ status: 204, body: "" });
  });
  await injectAuth(page, MOCK_TEACHER);
  await page.goto("/teacher/groups");

  await page.getByRole("button", { name: /Exhibición de la Liga/ }).click();
  const dialog = page.getByRole("dialog", { name: "Exhibición de la Liga" });
  await dialog.getByLabel("Nombre en la pantalla").fill("Final");
  await dialog.getByLabel(/Minutos abierta/).fill("120");
  await dialog.getByRole("button", { name: "Abrir exhibición" }).click();
  await expect(dialog.getByRole("list", { name: "Exhibiciones" })).toContainText("Final");
  expect(opened[0]).toEqual({ course_id: "olimpiada_8", minutes: 120, title: "Final" });

  page.once("dialog", (d) => d.accept()); // «Terminar» asks first (spec 006 FR-140)
  await dialog.getByRole("button", { name: "Terminar" }).click();
  await expect(dialog.getByText("cerrada")).toBeVisible();
});
