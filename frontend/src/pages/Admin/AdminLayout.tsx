/**
 * pages/Admin/AdminLayout.tsx
 * ===========================
 * Shell de la administración con el diseño de la consola (QA 2026-12-09 #11):
 * el mismo `.lue-tc` que docente y estudiante (TeacherConsole.css), con su
 * barra móvil y su cajón. `.lue-admin` (AdminConsole.css) viste las páginas de
 * admin, escritas con utilidades slate de Tailwind, con los tokens de la consola.
 *
 * No abre el socket de notificaciones: el Layout compartido le abría al admin la
 * sala de un estudiante (QA #18), y ninguna pantalla de admin la usa.
 */

import type { ReactNode } from "react";
import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useQueryClient } from "@tanstack/react-query";
import { authApi } from "../../api/auth";
import { api } from "../../api/client";
import { useAuthStore } from "../../stores/authStore";
import { useThemeStore } from "../../stores/themeStore";
import { useSettingsStore } from "../../stores/settingsStore";
import { resetClientAccountState } from "../../lib/accountCleanup";
import { useSideDrawer } from "../../hooks/useSideDrawer";
import { MobileBar } from "../../components/Layout/MobileBar";
import "../Teacher/TeacherConsole.css";
import "./AdminConsole.css";
import { OwnApiKeyInput } from "../../components/OwnApiKeyInput";

const NAV = [
  { path: "/admin", label: "nav.users", ic: "👤" },
  { path: "/admin/groups", label: "nav.groups", ic: "🏫" },
  { path: "/admin/reports", label: "nav.reports", ic: "🔔" },
  { path: "/admin/audit", label: "nav.audit", ic: "📜" },
  { path: "/admin/import", label: "nav.import", ic: "📥" },
  { path: "/admin/records", label: "nav.records", ic: "🧾" },
  { path: "/admin/items", label: "nav.items", ic: "🗂" },
] as const;

function initials(name: string): string {
  return name.slice(0, 2).toUpperCase();
}

/** The admin's recovery email: the same form the shared Layout had, restyled. */
function EmailBox() {
  const { t } = useTranslation();
  const user = useAuthStore((s) => s.user);
  const updateUser = useAuthStore((s) => s.updateUser);
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const masked = user?.email
    ? user.email.replace(/^(.{2})(.*)(@.*)$/, (_, a, b, c) => a + b.replace(/./g, "*") + c)
    : null;

  const save = async () => {
    setError("");
    if (!value.includes("@") || !value.includes(".")) {
      setError(t("layout.emailError"));
      return;
    }
    setSaving(true);
    try {
      await api.patch("/api/student/profile", { email: value });
      updateUser({ email: value });
      setEditing(false);
      setValue("");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : t("layout.emailError"));
    } finally {
      setSaving(false);
    }
  };

  if (editing) {
    return (
      <div className="adm-email">
        <input
          className="ai-input"
          type="email"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder={t("layout.emailPlaceholder")}
          aria-label={t("layout.emailPlaceholder")}
        />
        {error && <p className="adm-email-err">{error}</p>}
        <div className="adm-email-actions">
          <button className="tc-tog on" onClick={save} disabled={saving}>
            {saving ? "…" : t("layout.saveEmail")}
          </button>
          <button className="tc-tog" onClick={() => setEditing(false)}>
            {t("layout.cancel")}
          </button>
        </div>
      </div>
    );
  }
  if (!user?.email) {
    return (
      <button className="adm-email-warn" onClick={() => setEditing(true)}>
        <b>{t("adminShell.noEmailTitle")}</b>
        <span>{t("adminShell.noEmailBody")}</span>
        <span className="go">{t("adminShell.addEmail")} →</span>
      </button>
    );
  }
  return (
    <div className="adm-email-row">
      <span>{masked}</span>
      <button
        onClick={() => {
          setEditing(true);
          setValue("");
          setError("");
        }}
      >
        {t("layout.changeEmail")}
      </button>
    </div>
  );
}

export function AdminLayout({ children }: { children: ReactNode }) {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const user = useAuthStore((s) => s.user);
  const clearAuth = useAuthStore((s) => s.clearAuth);
  const queryClient = useQueryClient();
  const { theme, toggleTheme } = useThemeStore();
  const { apiKey, setApiKey } = useSettingsStore();
  const [aiOpen, setAiOpen] = useState(false);
  const { open: menuOpen, setOpen: setMenuOpen, closeRef, closeOnLink } = useSideDrawer();
  const lang = i18n.language?.startsWith("en") ? "en" : "es";

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch {
      /* ignorar */
    }
    await resetClientAccountState(queryClient);
    clearAuth();
    navigate("/login");
  };

  return (
    <div className="lue-tc lue-admin" lang={lang === "es" ? "es-CO" : "en"}>
      <MobileBar home="/admin" open={menuOpen} onOpen={() => setMenuOpen(true)} />
      {menuOpen && <div className="tc-scrim" aria-hidden="true" onClick={() => setMenuOpen(false)} />}
      <aside id="tc-side" className={"tc-side" + (menuOpen ? " open" : "")} onClick={closeOnLink}>
        <button
          ref={closeRef}
          type="button"
          className="tc-side-close"
          aria-label={t("adminShell.closeMenu")}
          onClick={() => setMenuOpen(false)}
        >
          ✕
        </button>
        <div className="tc-brand">
          <Link to="/admin" aria-label="Oulad">
            <img className="brand-logo brand-logo-dark" src="/oulad-logo-dark.png" alt="Oulad" />
            <img className="brand-logo brand-logo-light" src="/oulad-logo-light.png" alt="Oulad" />
          </Link>
          <span className="tag">{t("adminShell.tag")}</span>
        </div>

        <nav className="tc-nav">
          {NAV.map((n) => {
            const active = location.pathname === n.path;
            return (
              <Link
                key={n.path}
                to={n.path}
                className={"nav-item" + (active ? " on" : "")}
                aria-current={active ? "page" : undefined}
              >
                <span className="ic" aria-hidden="true">{n.ic}</span>
                {t(n.label)}
              </Link>
            );
          })}

          <div className={"tc-ai" + (aiOpen ? " open" : "")} style={{ marginTop: "auto" }}>
            <button className="head" onClick={() => setAiOpen((o) => !o)} aria-expanded={aiOpen}>
              <span className={"dot " + (apiKey ? "ok" : "off")} />
              {t("layout.aiConfig")}
              <span className="chev">▾</span>
            </button>
            <div className="body">
              <div className="row">
                <span>{t("adminShell.aiKey")}</span>
                <b>{apiKey ? t("adminShell.aiKeyOwn") : t("adminShell.aiKeySystem")}</b>
              </div>
              <OwnApiKeyInput
                inputClassName="ai-input"
                buttonClassName="ai-show"
                value={apiKey}
                onChange={setApiKey}
                placeholder={t("adminShell.aiKeyPlaceholder")}
              />
            </div>
          </div>
        </nav>

        <div className="tc-foot">
          <div className="tc-user">
            <div className="ava">{initials(user?.display_name || user?.username || "?")}</div>
            <div className="meta">
              <b>{user?.display_name || user?.username}</b>
              <span>
                <span className="role">{t("adminShell.role")}</span>
              </span>
            </div>
          </div>
          <EmailBox />
          <div className="tc-toggles">
            <button className="tc-tog" onClick={toggleTheme}>
              {theme === "light" ? t("adminShell.darkMode") : t("adminShell.lightMode")}
            </button>
            <button className="tc-tog" onClick={() => i18n.changeLanguage(lang === "es" ? "en" : "es")}>
              🌐 {lang.toUpperCase()}
            </button>
          </div>
          {/* Spec 004 FR-026: el propio usuario cambia su contraseña. */}
          <button className="tc-logout" onClick={() => navigate("/cambiar-contrasena")}>
            {t("adminShell.changePassword")}
          </button>
          <button className="tc-logout" onClick={handleLogout}>
            {t("layout.logout")}
          </button>
        </div>
      </aside>

      <main className="tc-main">
        <div className="tc-main-inner adm-main">{children}</div>
      </main>
    </div>
  );
}
