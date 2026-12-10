/**
 * pages/Student/StudentLayout.tsx
 * ===============================
 * Shell del panel estudiante (rediseño) — unificado con la Consola Docente:
 * reusa el shell `.lue-tc` (TeacherConsole.css). Sidebar (escritorio); en móvil,
 * nav inferior + barra superior cuyo «Menú» abre la misma sidebar como cajón
 * (useSideDrawer). El item "Mapa" aparece al entrar a una
 * materia (cuando hay sesión de práctica activa = post-diagnóstico).
 */

import type { ReactNode } from "react";
import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useQueryClient } from "@tanstack/react-query";
import { authApi } from "../../api/auth";
import { useAuthStore } from "../../stores/authStore";
import { useThemeStore } from "../../stores/themeStore";
import { useSettingsStore } from "../../stores/settingsStore";
import { usePracticeStore } from "../../stores/practiceStore";
import { ReportProblemButton } from "../../components/ReportProblem/ReportProblemButton";
import { CourseRail } from "../../components/Course/CourseRail";
import { resetClientAccountState } from "../../lib/accountCleanup";
import { useSideDrawer } from "../../hooks/useSideDrawer";
import { MobileBar } from "../../components/Layout/MobileBar";
import "../Teacher/TeacherConsole.css";

const NAV = [
  { path: "/student", label: "shell.studentPractice", ic: "🎯" },
  { path: "/student/courses", label: "shell.studentCourses", ic: "📚" },
  { path: "/student/stats", label: "shell.studentProgress", ic: "📈" },
  { path: "/student/league", label: "shell.studentLeague", ic: "⚔️" },
  { path: "/student/exam", label: "shell.studentExams", ic: "📋" },
  { path: "/student/procedure", label: "shell.studentProcedure", ic: "✍️" },
  { path: "/student/feedback", label: "KatIA", ic: "💬", raw: true },
];
const MOB = [NAV[0], NAV[1], NAV[2], NAV[3], NAV[6]];

function initials(n: string) {
  return n.slice(0, 2).toUpperCase();
}

export function StudentLayout({ children }: { children: ReactNode }) {
  const { t, i18n } = useTranslation();
  const navLabel = (n: { label: string; raw?: boolean }) => (n.raw ? n.label : t(n.label));
  const navigate = useNavigate();
  const location = useLocation();
  const user = useAuthStore((s) => s.user);
  // Spec 004 FR-022: the own display name, else the username.
  const ownName = user?.display_name || user?.username;
  const clearAuth = useAuthStore((s) => s.clearAuth);
  const queryClient = useQueryClient();
  const { theme, toggleTheme } = useThemeStore();
  const { apiKey, setApiKey } = useSettingsStore();
  const courseId = usePracticeStore((s) => s.courseId);
  const [aiOpen, setAiOpen] = useState(false);
  const { open: menuOpen, setOpen: setMenuOpen, closeRef, closeOnLink } = useSideDrawer();

  const lang = i18n.language?.startsWith("en") ? "en" : "es";
  const onMap = location.pathname.includes("/course/");
  const fullBleed = location.pathname.endsWith("/map");

  // Cajón derecho del curso: se muestra en el mapa Y dentro de las lecciones.
  // courseId/nodeId salen de la URL (no del store) para cubrir ambas rutas.
  const courseMatch = location.pathname.match(/\/course\/([^/]+)(?:\/lesson\/([^/]+))?/);
  const railCourseId = courseMatch ? decodeURIComponent(courseMatch[1]) : null;
  const railNodeId = courseMatch?.[2] ? decodeURIComponent(courseMatch[2]) : undefined;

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
    <div className="lue-tc">
      <MobileBar home="/student" open={menuOpen} onOpen={() => setMenuOpen(true)} />
      {menuOpen && <div className="tc-scrim" aria-hidden="true" onClick={() => setMenuOpen(false)} />}
      <aside id="tc-side" className={"tc-side" + (menuOpen ? " open" : "")} onClick={closeOnLink}>
        <button
          ref={closeRef}
          type="button"
          className="tc-side-close"
          aria-label={t("shell.closeMenu")}
          onClick={() => setMenuOpen(false)}
        >
          ✕
        </button>
        <div className="tc-brand">
          <Link to="/student" aria-label="Oulad">
            <img className="brand-logo brand-logo-dark" src="/oulad-logo-dark.png" alt="Oulad" />
            <img className="brand-logo brand-logo-light" src="/oulad-logo-light.png" alt="Oulad" />
          </Link>
          <span className="tag">{t("shell.studentTag")}</span>
        </div>

        <nav className="tc-nav">
          {NAV.map((n) => (
            <Link key={n.path} to={n.path} className={"nav-item" + (location.pathname === n.path ? " on" : "")}>
              <span className="ic">{n.ic}</span>
              {navLabel(n)}
            </Link>
          ))}
          {courseId && (
            <Link
              to={`/student/course/${courseId}/map`}
              className={"nav-item" + (onMap ? " on" : "")}
            >
              <span className="ic">🗺️</span>
              {t("shell.studentMap")}
            </Link>
          )}

          <div className={"tc-ai" + (aiOpen ? " open" : "")} style={{ marginTop: "auto" }}>
            <button className="head" onClick={() => setAiOpen((o) => !o)} aria-expanded={aiOpen}>
              <span className={"dot " + (apiKey ? "ok" : "off")} />
              {t("layout.aiConfig")} · KatIA
              <span className="chev">▾</span>
            </button>
            <div className="body">
              <div className="row">
                <span>{t("shell.aiKey")}</span>
                <b>{apiKey ? t("shell.aiKeyOwn") : t("shell.aiKeySystem")}</b>
              </div>
              <input
                className="ai-input"
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder={t("shell.aiKeyPlaceholder")}
              />
            </div>
          </div>
        </nav>

        <div className="tc-foot">
          <div className="tc-user">
            <div className="ava">{initials(ownName ?? "?")}</div>
            <div className="meta">
              <b>{ownName}</b>
              <span>
                <span className="role">{t("shell.roleStudent")}</span>
                {user?.education_level ? ` · ${user.education_level}` : ""}
              </span>
            </div>
          </div>
          <div style={{ display: "flex" }}>
            <ReportProblemButton />
          </div>
          <div className="tc-toggles">
            <button className="tc-tog" onClick={toggleTheme}>
              {theme === "light" ? t("shell.darkMode") : t("shell.lightMode")}
            </button>
            <button className="tc-tog" onClick={() => i18n.changeLanguage(lang === "es" ? "en" : "es")}>
              🌐 {lang.toUpperCase()}
            </button>
          </div>
          {/* Spec 004 FR-025: el estudiante cambia su nombre visible. */}
          <button className="tc-logout" onClick={() => navigate("/mi-nombre")}>
            {t("shell.myName")}
          </button>
          {/* Spec 004 FR-026: el propio usuario cambia su contraseña. */}
          <button className="tc-logout" onClick={() => navigate("/cambiar-contrasena")}>
            {t("shell.changePassword")}
          </button>
          <button className="tc-logout" onClick={handleLogout}>
            {t("layout.logout")}
          </button>
        </div>
      </aside>

      <main className="tc-main">
        <div className={"tc-main-inner" + (fullBleed ? " full" : "")}>{children}</div>
      </main>

      {railCourseId && <CourseRail courseId={railCourseId} currentNodeId={railNodeId} />}

      {/* nav inferior (móvil) */}
      <nav className="tc-mobnav">
        {MOB.map((n) => (
          <Link key={n.path} to={n.path} className={location.pathname === n.path ? "on" : ""}>
            <span className="ic" aria-hidden="true">
              {n.ic}
            </span>
            <span>{navLabel(n)}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
}
