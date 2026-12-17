import { test, expect } from "./fixtures";
import { injectAuth, MOCK_TEACHER } from "./helpers/auth";

/**
 * Owner's decision of 2026-12-17: teachers and admins keep the «API de IA» panel, but the
 * system's default key stays hidden (it lives on the server and never reaches the browser). They
 * can only enter their own key, and «Ver» shows that key, and only that one.
 */
test("el panel de IA del docente no muestra la key del sistema y deja ver solo la propia", async ({ page }) => {
  await injectAuth(page, MOCK_TEACHER);
  await page.route("**/api/teacher/institutions", (route) =>
    route.fulfill({ status: 200, json: { institutions: [] } }),
  );
  await page.goto("/teacher/export");

  const panel = page.locator(".tc-ai");
  await panel.getByRole("button", { name: /API de IA/ }).click();
  const key = panel.getByLabel("API Key");
  await expect(key).toHaveValue("");
  await expect(panel).toContainText("Del sistema");
  await expect(panel.getByRole("button", { name: "Ver" })).toHaveCount(0);

  await key.fill("gsk_mi-clave-propia");
  await expect(panel).toContainText("Tuya");
  await expect(key).toHaveAttribute("type", "password");
  await panel.getByRole("button", { name: "Ver" }).click();
  await expect(key).toHaveAttribute("type", "text");
  await expect(key).toHaveValue("gsk_mi-clave-propia");
  await panel.getByRole("button", { name: "Ocultar" }).click();
  await expect(key).toHaveAttribute("type", "password");
});
